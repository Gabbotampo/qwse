"""Expert pruning directly on a (quantised) GGUF: lossless byte slicing, no BF16 needed.

In llama.cpp GGUFs the expert tensors are [n_embd, ffn, n_expert] (ggml order, expert outermost) and the router
ffn_gate_inp is [n_embd, n_expert]: every expert is one contiguous block of bytes, whatever the quantisation.
Keeping a subset of experts is therefore an exact copy of those blocks; the expert count in the metadata is updated.
Used for the DEV pruning curve (20-50 %) without any download; the final model is rebuilt from BF16 by
qwse_p4.stream with the chosen keep-list.

  python -m qwse_p4.gguf_prune in.gguf keep.json out.gguf     (keep.json: {"<layer>": [expert ids]} or a REAP selection)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/llama.cpp-p3/gguf-py"))

EXPERT_T = re.compile(r"^blk\.(\d+)\.(ffn_(gate|up|down|gate_up)_exps\.(weight|bias|scale)|ffn_gate_inp\.weight|exp_probs_b\.bias)$")


def _sha256(path: Path, block: int = 2**24) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while b := fh.read(block):
            h.update(b)
    return h.hexdigest()


def _check_keep(r, keep: dict) -> tuple[str, int, int, dict]:
    arch = r.fields["general.architecture"].contents()
    n_exp = int(r.fields[f"{arch}.expert_count"].contents())
    k_used = int(r.fields[f"{arch}.expert_used_count"].contents())
    keep = {int(L): sorted(set(int(e) for e in v)) for L, v in keep.items()}
    counts = {len(v) for v in keep.values()}
    if len(counts) != 1:
        raise ValueError(f"non-uniform expert counts {sorted(counts)}")
    n_new = counts.pop()
    if n_new < k_used:
        raise ValueError(f"{n_new} experts kept < {k_used} used per token")
    layers = {int(m.group(1)) for t in r.tensors if (m := EXPERT_T.match(t.name))}
    if set(keep) != layers:
        raise ValueError(f"keep-list layers {sorted(set(keep) ^ layers)} do not match the model's MoE layers")
    for L, v in keep.items():
        if v[0] < 0 or v[-1] >= n_exp:
            raise ValueError(f"layer {L}: expert index outside 0..{n_exp - 1}")
    return arch, n_exp, n_new, keep


def check_source(src: Path, deep: bool = False, expected_sha256: str | None = None) -> dict:
    """Read-only integrity check of a source GGUF before any pruning; writes nothing.
    Structural (reads headers and tensor table only): every MoE layer has gate/up/down expert tensors and a router,
    all with the expert axis last and equal to expert_count; byte sizes divisible by the expert count; data offsets
    aligned; tensors inside the file and not overlapping; metadata consistent (expert_used_count <= expert_count,
    block_count = MoE layers). Deep (reads every byte once): sha256 of the file against the expected value, and every
    f16 block scale of Q4_K/Q5_K/Q6_K expert blocks finite."""
    from gguf import GGUFReader
    src = Path(src)
    r = GGUFReader(src, "r")
    arch = r.fields["general.architecture"].contents()
    kv = {k: r.fields[k].contents() for k in r.fields if k.startswith(arch + ".")}
    n_exp, k_used = int(kv[f"{arch}.expert_count"]), int(kv[f"{arch}.expert_used_count"])
    align = int(r.fields["general.alignment"].contents()) if "general.alignment" in r.fields else 32
    size = src.stat().st_size
    problems, per_layer, spans = [], {}, []
    for t in r.tensors:
        spans.append((int(t.data_offset), int(t.data_offset) + int(t.n_bytes), t.name))
        if t.data_offset % align:
            problems.append(f"{t.name}: offset not aligned to {align}")
        m = EXPERT_T.match(t.name)
        if m:
            L = int(m.group(1))
            per_layer.setdefault(L, {})[m.group(2).split(".")[0]] = t.tensor_type.name
            if int(t.shape[-1]) != n_exp:
                problems.append(f"{t.name}: expert axis {int(t.shape[-1])} != {n_exp}")
            if t.n_bytes % n_exp:
                problems.append(f"{t.name}: {t.n_bytes} bytes not divisible by {n_exp} experts")
    spans.sort()
    for (a0, a1, an), (b0, b1, bn) in zip(spans, spans[1:]):
        if b0 < a1:
            problems.append(f"{an} overlaps {bn}")
    if spans and spans[-1][1] > size:
        problems.append("tensor data beyond the end of the file")
    need = {"ffn_gate_exps", "ffn_up_exps", "ffn_down_exps", "ffn_gate_inp"}
    for L, d in per_layer.items():
        if not need <= set(d):
            problems.append(f"layer {L}: missing {sorted(need - set(d))}")
    if k_used > n_exp:
        problems.append("expert_used_count > expert_count")
    if int(kv.get(f"{arch}.block_count", len(per_layer))) != len(per_layer):
        problems.append(f"block_count {kv.get(f'{arch}.block_count')} != MoE layers {len(per_layer)}")
    out = {"file": str(src), "bytes": size, "architecture": arch, "experts": n_exp, "experts_used": k_used,
           "moe_layers": len(per_layer), "alignment": align, "tensors": len(r.tensors),
           "expert_types": sorted({x for d in per_layer.values() for x in d.values()}), "deep": deep}
    if deep:
        out["sha256"] = _sha256(src)
        if expected_sha256 and out["sha256"] != expected_sha256:
            problems.append("sha256 differs from the expected value")
        nonfinite = 0
        for t in r.tensors:
            if EXPERT_T.match(t.name) and t.tensor_type.name in ("Q4_K", "Q5_K", "Q6_K"):
                b = np.asarray(t.data).reshape(-1)
                bs = {"Q4_K": 144, "Q5_K": 176, "Q6_K": 210}[t.tensor_type.name]
                blocks = b.view(np.uint8).reshape(-1, bs)
                # d (and dmin) f16 scales: first 4 bytes for Q4_K/Q5_K, last 2 bytes for Q6_K
                sc = blocks[:, :4].copy().view(np.float16) if t.tensor_type.name != "Q6_K" else blocks[:, -2:].copy().view(np.float16)
                nonfinite += int((~np.isfinite(sc.astype(np.float32))).sum())
        out["nonfinite_block_scales"] = nonfinite
        if nonfinite:
            problems.append(f"{nonfinite} non-finite block scales in expert tensors")
    out["problems"] = problems
    out["ok"] = not problems
    return out


def prune(src: Path, keep: dict, out: Path, hash_source: bool = True, scores: dict | None = None) -> dict:
    """Write a new GGUF with the kept experts. Streaming: one tensor in memory at a time. The file is written as
    <out>.partial and renamed only when complete; <out>.prune.json records indices, removed experts, hashes."""
    from gguf import GGUFReader, GGUFValueType, GGUFWriter
    out = Path(out)
    tmp = out.with_name(out.name + ".partial")
    if out.exists() or tmp.exists():
        raise FileExistsError(f"{out} or {tmp} exists")
    r = GGUFReader(src, "r")
    arch, n_exp, n_new, keep = _check_keep(r, keep)
    w = GGUFWriter(str(tmp), arch)
    for key, f in r.fields.items():
        if key.startswith("GGUF.") or key == "general.architecture":
            continue
        vt = GGUFValueType(f.types[0])
        sub = GGUFValueType(f.types[-1]) if vt == GGUFValueType.ARRAY else None
        w.add_key_value(key, n_new if key == f"{arch}.expert_count" else f.contents(), vt, sub_type=sub)
    keep_json = json.dumps({str(k): v for k, v in sorted(keep.items())})
    w.add_string("qwse.pruned_from", Path(src).name)
    w.add_string("qwse.keep_sha256", hashlib.sha256(keep_json.encode()).hexdigest())
    plan = []
    for t in r.tensors:
        data = np.asarray(t.data)   # numpy order: expert axis FIRST (ggml's last); quantised types as byte rows
        m = EXPERT_T.match(t.name)
        if m:
            if int(t.shape[-1]) != n_exp or data.shape[0] != n_exp:
                raise ValueError(f"{t.name}: expert axis {int(t.shape[-1])}/{data.shape[0]} != {n_exp}")
            shape = (n_new, *data.shape[1:])
            nbytes = data.nbytes // n_exp * n_new
        else:
            shape, nbytes = data.shape, data.nbytes
        w.add_tensor_info(t.name, shape, data.dtype, nbytes, raw_dtype=t.tensor_type)
        plan.append((t, int(m.group(1)) if m else None))
    try:
        w.write_header_to_file()
        w.write_kv_data_to_file()
        w.write_ti_data_to_file()
        for t, L in plan:
            data = np.asarray(t.data)
            w.write_tensor_data(np.ascontiguousarray(data[keep[L]]) if L is not None else data)
        w.close()
    except BaseException:
        w.close()
        tmp.rename(tmp.with_name(tmp.name + ".failed"))
        raise
    tmp.rename(out)
    info = {"source": str(src), "source_sha256": _sha256(Path(src)) if hash_source else None,
            "output": str(out), "output_sha256": _sha256(out), "architecture": arch,
            "experts_before": n_exp, "experts_after": n_new, "removed_fraction": 1 - n_new / n_exp,
            "keep": {str(k): v for k, v in sorted(keep.items())},
            "removed": {str(k): sorted(set(range(n_exp)) - set(v)) for k, v in sorted(keep.items())},
            "tensors_sliced": sum(1 for _, L in plan if L is not None), "scores": scores}
    Path(str(out) + ".prune.json").write_text(json.dumps(info, indent=1))
    return info


def verify(src: Path, out: Path, keep: dict) -> dict:
    """Full check of a pruned GGUF against its source: every tensor and every expert block, types, shapes,
    alignment of the data, metadata (only expert_count and qwse.* may differ), keep-list provenance."""
    from gguf import GGUFReader
    rs, ro = GGUFReader(src, "r"), GGUFReader(out, "r")
    arch, n_exp, n_new, keep = _check_keep(rs, keep)
    problems = []
    align = int(ro.fields["general.alignment"].contents()) if "general.alignment" in ro.fields else 32
    ks = {k: f.contents() for k, f in rs.fields.items() if not k.startswith("GGUF.")}
    ko = {k: f.contents() for k, f in ro.fields.items() if not k.startswith("GGUF.")}
    for k in set(ks) | set(ko):
        if k.startswith("qwse."):
            continue
        if k == f"{arch}.expert_count":
            if ko.get(k) != n_new:
                problems.append(f"{k} = {ko.get(k)}, expected {n_new}")
        elif ks.get(k) != ko.get(k):
            problems.append(f"metadata {k} differs")
    want_sha = hashlib.sha256(json.dumps({str(k): v for k, v in sorted(keep.items())}).encode()).hexdigest()
    if ko.get("qwse.keep_sha256") != want_sha:
        problems.append("qwse.keep_sha256 does not match the keep-list")
    ts, to = list(rs.tensors), list(ro.tensors)
    if [t.name for t in ts] != [t.name for t in to]:
        problems.append("tensor list or order differs")
    sliced = {}
    for a, b in zip(ts, to):
        if a.tensor_type != b.tensor_type:
            problems.append(f"{a.name}: type {a.tensor_type.name} -> {b.tensor_type.name}")
        if b.data_offset % align:
            problems.append(f"{b.name}: data offset {b.data_offset} not aligned to {align}")
        da, db = np.asarray(a.data), np.asarray(b.data)
        m = EXPERT_T.match(a.name)
        if not m:
            if a.n_bytes != b.n_bytes or not np.array_equal(da.view(np.uint8), db.view(np.uint8)):
                problems.append(f"{a.name}: non-expert tensor changed")
            continue
        L = int(m.group(1))
        per = a.n_bytes // n_exp
        if b.n_bytes != per * n_new or db.shape[0] != n_new or tuple(db.shape[1:]) != tuple(da.shape[1:]):
            problems.append(f"{a.name}: size/shape {db.shape} != ({n_new}, {da.shape[1:]})")
            continue
        for j, e in enumerate(keep[L]):        # block by block: expert e of the source = row j of the output
            if not np.array_equal(da[e].view(np.uint8), db[j].view(np.uint8)):
                problems.append(f"{a.name}: kept row {j} != source expert {e}")
                break
        sliced[a.tensor_type.name] = sliced.get(a.tensor_type.name, 0) + 1
    return {"ok": not problems, "problems": problems, "expert_tensor_types": sliced, "alignment": align,
            "tensors": len(to)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="qwse-gguf-prune")
    ap.add_argument("src", type=Path)
    ap.add_argument("keep", type=Path)
    ap.add_argument("out", type=Path)
    a = ap.parse_args(argv)
    k = json.loads(a.keep.read_text())
    info = prune(a.src, k.get("keep", k), a.out, scores=k.get("scores"))
    v = verify(a.src, a.out, info["keep"])
    print(json.dumps({**{x: info[x] for x in ("output", "experts_before", "experts_after", "output_sha256")},
                      "verify": v}, indent=1))
    return 0 if v["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
