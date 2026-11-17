"""Phase 4 lineage verification L1-L3 (authorised 2026-11-17): Qwen/Qwen3.5-35B-A3B-Base against official Qwen3.6
and AgentWorld. READ ONLY, partial reads only.

Every network read goes through `fetch()`: HTTP Range on the pinned revision, streamed, and refused unless the
server answers 206 with exactly the requested length (so a server that ignored Range could never make this script
download a whole shard). Every request is appended to analysis/phase4/agentworld_base_l1l3/requests.jsonl (url,
range, bytes, sha256 of the bytes). Budgets are checked BEFORE each request.

  l1  shard identity (HEAD at the pinned revision: X-Linked-Etag / X-Linked-Size against the tree's LFS oids, no
      body), the safetensors index (a small JSON) and every shard header (8 bytes + header JSON) -> an inspector-format
      JSON analysis/phase4/architectures/Qwen__Qwen3.5-35B-A3B-Base.arch.json (new file) and a structural comparison
      with Qwen3.6 and AgentWorld.
  l2  small tensors (dt_bias, A_log, norms, conv1d) of all layers from the Base and from Qwen3.6 (budget < 10 MB for
      the Base); AgentWorld locally. Bit identity, numerical equality, differences, hashes.
  l3  the 40 experts fixed in analysis/phase4/agentworld_base_l1l3/SAMPLING.md (written before any L3 read) from the
      Base and from Qwen3.6 (about 0.25 GB each); AgentWorld locally. Distances, cosines, task vectors.

  python analysis/phase4/agentworld_base_l1l3.py l1|l2|l3
"""
from __future__ import annotations

import hashlib
import json
import statistics as st
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "phase4"))
from qwse_p4.tensorio import DTYPE, TensorRef, decode, header_local  # noqa: E402

HF = "https://huggingface.co"
BASE_REPO, BASE_REV = "Qwen/Qwen3.5-35B-A3B-Base", "0f0813072d2358973511097385626f21fcb6d422"
Q36_REPO, Q36_REV = "Qwen/Qwen3.6-35B-A3B", "345d467b117d1fd5eda9b879a5988de9ae5f47a7"
AW = Path("$QWSE_DATA/QWSE/hf/Qwen__Qwen-AgentWorld-35B-A3B/60d2b0434a53d2e62a7c00a489586815d94ebffb")
ARCH = ROOT / "analysis/phase4/architectures"
OUT = ROOT / "analysis/phase4/agentworld_base_l1l3"
LOG = OUT / "requests.jsonl"
TREE = ROOT / "analysis/phase4/agentworld_lineage/hub_metadata/base_tree_main.json"
SMALL = ("linear_attn.dt_bias", "linear_attn.A_log", "input_layernorm.weight", "post_attention_layernorm.weight",
         "linear_attn.norm.weight", "self_attn.q_norm.weight", "self_attn.k_norm.weight", "linear_attn.conv1d.weight")
L2_BASE_BUDGET = 10_000_000
L3_BUDGET_PER_MODEL = 270_000_000
spent: dict[str, int] = {}


def fetch(repo: str, rev: str, file: str, a: int, b: int, tag: str, budget: int) -> bytes:
    import requests
    n = b - a
    if spent.get(tag, 0) + n > budget:
        raise SystemExit(f"STOP: {tag} would exceed its budget ({spent.get(tag, 0) + n} > {budget} bytes)")
    url = f"{HF}/{repo}/resolve/{rev}/{file}"
    with requests.get(url, headers={"Range": f"bytes={a}-{b - 1}"}, stream=True, timeout=300) as r:
        if r.status_code != 206 or int(r.headers.get("Content-Length", -1)) != n:
            raise SystemExit(f"STOP: {url} answered {r.status_code} with length {r.headers.get('Content-Length')} "
                             f"instead of 206/{n}; no body read")
        body = r.raw.read(n, decode_content=False)
    if len(body) != n:
        raise SystemExit(f"STOP: short read {len(body)}/{n}")
    spent[tag] = spent.get(tag, 0) + n
    with open(LOG, "a") as fh:
        fh.write(json.dumps({"t": time.strftime("%F %T"), "tag": tag, "repo": repo, "rev": rev, "file": file,
                             "range": [a, b], "bytes": n, "sha256": hashlib.sha256(body).hexdigest()}) + "\n")
    return body


def small_json(repo: str, rev: str, file: str, tag: str, limit: int = 2_000_000) -> dict:
    import requests
    url = f"{HF}/{repo}/resolve/{rev}/{file}"
    with requests.get(url, stream=True, timeout=120) as r:
        r.raise_for_status()
        body = r.raw.read(limit + 1, decode_content=True)     # never more than limit + 1 bytes
    if not 0 < len(body) <= limit:
        raise SystemExit(f"STOP: {file} is {len(body)} bytes, outside 1..{limit}")
    spent[tag] = spent.get(tag, 0) + len(body)
    with open(LOG, "a") as fh:
        fh.write(json.dumps({"t": time.strftime("%F %T"), "tag": tag, "repo": repo, "rev": rev, "file": file,
                             "range": None, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}) + "\n")
    return json.loads(body)


def refs_from_arch(path: Path) -> dict[str, TensorRef]:
    d = json.loads(path.read_text())
    return {k: TensorRef(k, v["dtype"], v["shape"], v["offsets"][0], v["offsets"][1], v["file"])
            for k, v in d["tensors"].items()}


def local_aw() -> dict[str, TensorRef]:
    refs = {}
    for f in sorted(AW.glob("*.safetensors")):
        refs.update(header_local(f))
    return refs


def read_local(r: TensorRef, a: int | None = None, b: int | None = None) -> bytes:
    a, b = (r.start, r.end) if a is None else (a, b)
    with open(r.file, "rb") as fh:
        fh.seek(a)
        return fh.read(b - a)


# ------------------------------------------------------------------------------------------------ L1
def l1() -> int:
    import requests
    OUT.mkdir(parents=True, exist_ok=True)
    tree = {x["path"]: x for x in json.loads(TREE.read_text())}
    shards = sorted(p for p in tree if p.endswith(".safetensors"))
    ident = []
    for f in shards:                                     # HEAD without redirect: identity of the LFS object, no body
        r = requests.head(f"{HF}/{BASE_REPO}/resolve/{BASE_REV}/{f}", allow_redirects=False, timeout=60)
        etag = (r.headers.get("X-Linked-Etag") or "").strip('"')
        size = int(r.headers.get("X-Linked-Size", -1))
        ident.append({"file": f, "status": r.status_code, "x_linked_etag": etag, "x_linked_size": size,
                      "tree_lfs_oid": tree[f]["lfs"]["oid"], "tree_size": tree[f]["lfs"]["size"],
                      "match": etag == tree[f]["lfs"]["oid"] and size == tree[f]["lfs"]["size"]})
    idx = small_json(BASE_REPO, BASE_REV, "model.safetensors.index.json", "l1")
    cfg = small_json(BASE_REPO, BASE_REV, "config.json", "l1")
    tensors = {}
    for f in shards:
        head = fetch(BASE_REPO, BASE_REV, f, 0, 8, "l1", 50_000_000)
        n = int.from_bytes(head, "little")
        if n > 100_000_000:
            raise SystemExit(f"STOP: implausible header length {n}")
        raw = fetch(BASE_REPO, BASE_REV, f, 8, 8 + n, "l1", 50_000_000)
        h = json.loads(raw)
        h.pop("__metadata__", None)
        for k, v in h.items():
            tensors[k] = {"dtype": v["dtype"], "shape": v["shape"],
                          "offsets": [8 + n + v["data_offsets"][0], 8 + n + v["data_offsets"][1]], "file": f}
    arch_path = ARCH / "Qwen__Qwen3.5-35B-A3B-Base.arch.json"
    if arch_path.exists():
        raise SystemExit(f"STOP: {arch_path} exists (no overwrite)")
    arch = {"source": "hf", "repo": BASE_REPO, "revision": BASE_REV, "config": cfg, "tensors": tensors,
            "files": sorted(tree), "index_weight_map_size": len(idx.get("weight_map", {})),
            "note": "written by agentworld_base_l1l3.py l1 (headers only)"}
    arch_path.write_text(json.dumps(arch, indent=1))
    # structural comparison of the text model
    q36 = json.loads((ARCH / "Qwen__Qwen3.6-35B-A3B.arch.json").read_text())["tensors"]
    aw = json.loads((ARCH / "Qwen__Qwen-AgentWorld-35B-A3B.arch.json").read_text())["tensors"]
    text = lambda d: {k: v for k, v in d.items() if k.startswith("model.language_model.")}  # noqa: E731
    tb, tq, ta = text(tensors), text(q36), text(aw)
    cmp = {}
    for name, other in (("qwen3.6", tq), ("agentworld", ta)):
        common = set(tb) & set(other)
        cmp[name] = {"base_text_tensors": len(tb), "other_text_tensors": len(other), "common": len(common),
                     "only_base": sorted(set(tb) - set(other))[:20], "only_other": sorted(set(other) - set(tb))[:20],
                     "shape_mismatch": sorted(k for k in common if tb[k]["shape"] != other[k]["shape"])[:20],
                     "dtype_mismatch": sorted(f"{k}: {tb[k]['dtype']} vs {other[k]['dtype']}" for k in common
                                              if tb[k]["dtype"] != other[k]["dtype"])[:40]}
    dtypes = {}
    for v in tb.values():
        dtypes[v["dtype"]] = dtypes.get(v["dtype"], 0) + 1
    rep = {"date": time.strftime("%F %T"), "repo": BASE_REPO, "revision": BASE_REV, "shard_identity": ident,
           "all_shards_match_tree": all(x["match"] for x in ident), "tensors_total": len(tensors),
           "text_tensors": len(tb), "text_dtypes": dtypes, "non_text_prefixes": sorted({k.split(".")[0] + "." +
           k.split(".")[1] for k in tensors if not k.startswith("model.language_model.")}),
           "config_text": {k: cfg.get("text_config", cfg).get(k) for k in ("num_hidden_layers", "hidden_size",
                           "num_experts", "num_experts_per_tok", "moe_intermediate_size", "layer_types")
                           if k in cfg.get("text_config", cfg)},
           "comparison": cmp, "bytes_read": spent.get("l1", 0), "arch_json": str(arch_path.relative_to(ROOT)),
           "arch_json_sha256": hashlib.sha256(arch_path.read_bytes()).hexdigest()}
    (OUT / "l1_report.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps({k: rep[k] for k in ("all_shards_match_tree", "tensors_total", "text_tensors", "text_dtypes",
                                          "bytes_read")} | {"cmp": {k: {x: v[x] for x in ("common", "shape_mismatch",
                                          "dtype_mismatch", "only_base", "only_other")} for k, v in cmp.items()}}, indent=1))
    return 0


# ------------------------------------------------------------------------------------------------ L2
def compare(a: tuple[str, bytes], b: tuple[str, bytes], shape) -> dict:
    (da, ra), (db, rb) = a, b
    fa, fb = decode(ra, da, shape).astype(np.float64).ravel(), decode(rb, db, shape).astype(np.float64).ravel()
    diff = fa - fb
    nb = np.linalg.norm(fb)
    out_bf16 = None
    if {da, db} == {"F32", "BF16"}:              # F32 rounded to BF16 (round to nearest even) against the BF16 bytes
        f32, b16 = (ra, rb) if da == "F32" else (rb, ra)
        u = np.frombuffer(f32, dtype=np.uint32).astype(np.uint64)
        r16 = ((u + 0x7FFF + ((u >> 16) & 1)) >> 16).astype(np.uint16)
        out_bf16 = bool(np.array_equal(r16, np.frombuffer(b16, dtype=np.uint16)))
    return {"bit_identical": da == db and ra == rb, "numerically_equal": bool(np.array_equal(fa, fb)),
            "equal_after_f32_to_bf16_rounding": out_bf16,
            "equal_elements_share": float(np.mean(fa == fb)), "max_abs_diff": float(np.max(np.abs(diff))),
            "rel_diff": float(np.linalg.norm(diff) / nb) if nb else None,
            "cos": float(fa @ fb / (np.linalg.norm(fa) * nb)) if nb and np.linalg.norm(fa) else None}


def l2() -> int:
    base = refs_from_arch(ARCH / "Qwen__Qwen3.5-35B-A3B-Base.arch.json")
    q36 = refs_from_arch(ARCH / "Qwen__Qwen3.6-35B-A3B.arch.json")
    aw = local_aw()
    names = sorted(k for k in base if k.startswith("model.language_model.layers.") and any(k.endswith(s) for s in SMALL))
    names = [k for k in names if k in q36 and k in aw]
    plan = sum(base[k].end - base[k].start for k in names)
    print(f"L2 plan: {len(names)} tensors, {plan} bytes from the Base (budget {L2_BASE_BUDGET})")
    if plan >= L2_BASE_BUDGET:
        raise SystemExit("STOP: the L2 plan exceeds the 10 MB budget")
    rows = []
    for k in names:
        rb_, rq_, ra_ = base[k], q36[k], aw[k]
        bb = fetch(BASE_REPO, BASE_REV, rb_.file, rb_.start, rb_.end, "l2_base", L2_BASE_BUDGET)
        qb = fetch(Q36_REPO, Q36_REV, rq_.file, rq_.start, rq_.end, "l2_q36", L2_BASE_BUDGET)
        ab = read_local(ra_)
        x = {"name": k, "shape": rb_.shape, "dtype": {"base": rb_.dtype, "q36": rq_.dtype, "aw": ra_.dtype},
             "sha256": {"base": hashlib.sha256(bb).hexdigest(), "q36": hashlib.sha256(qb).hexdigest(),
                        "aw": hashlib.sha256(ab).hexdigest()},
             "aw_vs_q36": compare((ra_.dtype, ab), (rq_.dtype, qb), rb_.shape),
             "base_vs_q36": compare((rb_.dtype, bb), (rq_.dtype, qb), rb_.shape),
             "base_vs_aw": compare((rb_.dtype, bb), (ra_.dtype, ab), rb_.shape)}
        rows.append(x)
    summ = {}
    for s in SMALL:
        rs = [r for r in rows if r["name"].endswith(s)]
        if not rs:
            continue
        summ[s] = {"tensors": len(rs)}
        for p in ("aw_vs_q36", "base_vs_q36", "base_vs_aw"):
            summ[s][p] = {"bit_identical": sum(r[p]["bit_identical"] for r in rs),
                          "equal_after_f32_to_bf16_rounding": sum(bool(r[p]["equal_after_f32_to_bf16_rounding"]) for r in rs),
                          "numerically_equal": sum(r[p]["numerically_equal"] for r in rs),
                          "rel_diff_median": st.median(r[p]["rel_diff"] for r in rs if r[p]["rel_diff"] is not None)}
        aw_eq_q36 = [r for r in rs if r["aw_vs_q36"]["bit_identical"]]
        summ[s]["of_aw_q36_identical_also_identical_to_base"] = f"{sum(r['base_vs_q36']['bit_identical'] or bool(r['base_vs_q36']['equal_after_f32_to_bf16_rounding']) for r in aw_eq_q36)}/{len(aw_eq_q36)} (bit identical, or equal after F32->BF16 rounding)"
    rep = {"date": time.strftime("%F %T"), "base": [BASE_REPO, BASE_REV], "q36": [Q36_REPO, Q36_REV],
           "agentworld": str(AW), "bytes_read": dict(spent), "summary": summ, "rows": rows,
           "method": "bit identity = same dtype and identical raw bytes; numerical equality = identical values after "
                     "exact decoding to float64; rel_diff = ||a-b||/||b||; cos on the flattened values"}
    (OUT / "l2_report.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps({"bytes_read": rep["bytes_read"], "summary": summ}, indent=1))
    return 0


# ------------------------------------------------------------------------------------------------ L3
def sample() -> list[tuple[int, int]]:
    return [(L, (37 * L + d) % 256) for L in range(30, 40) for d in (0, 64, 128, 192)]


def l3() -> int:
    samp = OUT / "SAMPLING.md"
    if not samp.exists():
        raise SystemExit("STOP: SAMPLING.md must be written before any L3 read")
    base = refs_from_arch(ARCH / "Qwen__Qwen3.5-35B-A3B-Base.arch.json")
    q36 = refs_from_arch(ARCH / "Qwen__Qwen3.6-35B-A3B.arch.json")
    aw = local_aw()
    p = "model.language_model.layers.{}.mlp.experts.{}"
    plan = sum(base[p.format(L, k)].row_span(e)[1] - base[p.format(L, k)].row_span(e)[0]
               for L, e in sample() for k in ("gate_up_proj", "down_proj"))
    print(f"L3 plan: {len(sample())} experts, {plan} bytes from each of Base and Qwen3.6 (budget {L3_BUDGET_PER_MODEL} each)")
    if plan > L3_BUDGET_PER_MODEL:
        raise SystemExit("STOP: the L3 plan exceeds its budget")

    def get(refs, repo, rev, tag, L, e, k):
        r = refs[p.format(L, k)]
        a, b, shape = r.row_span(e)
        raw = fetch(repo, rev, r.file, a, b, tag, L3_BUDGET_PER_MODEL) if repo else read_local(r, a, b)
        return decode(raw, r.dtype, shape)[0], hashlib.sha256(raw).hexdigest(), raw

    def stats(x, y):
        x, y = x.astype(np.float64).ravel(), y.astype(np.float64).ravel()
        return {"rel": float(np.linalg.norm(x - y) / np.linalg.norm(y)),
                "cos": float(x @ y / (np.linalg.norm(x) * np.linalg.norm(y)))}

    rows = []
    for L, e in sample():
        rec = {"layer": L, "expert": e, "sha256": {}, "matrices": {}}
        mats = {}
        for k in ("gate_up_proj", "down_proj"):
            wb, hb, rawb = get(base, BASE_REPO, BASE_REV, "l3_base", L, e, k)
            wq, hq, rawq = get(q36, Q36_REPO, Q36_REV, "l3_q36", L, e, k)
            wa, ha, rawa = get(aw, None, None, "aw", L, e, k)
            rec["sha256"][k] = {"base": hb, "q36": hq, "aw": ha, "base_eq_q36": rawb == rawq, "base_eq_aw": rawb == rawa}
            if k == "gate_up_proj":
                f = wb.shape[0] // 2
                mats["gate"], mats["up"] = (wb[:f], wq[:f], wa[:f]), (wb[f:], wq[f:], wa[f:])
            else:
                mats["down"] = (wb, wq, wa)
        for m, (B, Q, A) in mats.items():
            tA, tQ = (A - B).astype(np.float64), (Q - B).astype(np.float64)   # task vectors from the Base
            nB = np.linalg.norm(B.astype(np.float64))
            d = (A - Q).astype(np.float64)
            rec["matrices"][m] = {
                "base_vs_q36": stats(B, Q), "base_vs_aw": stats(B, A), "aw_vs_q36": stats(A, Q),
                "equal_elements_base_q36": float(np.mean(B == Q)), "equal_elements_base_aw": float(np.mean(B == A)),
                "tau_aw_rel": float(np.linalg.norm(tA) / nB), "tau_q36_rel": float(np.linalg.norm(tQ) / nB),
                "cos_tau_aw_tau_q36": float(tA.ravel() @ tQ.ravel() / (np.linalg.norm(tA) * np.linalg.norm(tQ))),
                "delta_current_rel": float(np.linalg.norm(d) / nB),
                "delta_current_over_tau_aw": float(np.linalg.norm(d) / np.linalg.norm(tA)),
                "proj_tau_aw_on_tau_q36": float(tA.ravel() @ tQ.ravel() / (tQ.ravel() @ tQ.ravel())),
                "closer_to": "q36" if np.linalg.norm(B - Q) < np.linalg.norm(B - A) else "aw"}
        rows.append(rec)
        print(f"layer {L} expert {e}: base {spent.get('l3_base', 0) / 1e6:.0f} MB, q36 {spent.get('l3_q36', 0) / 1e6:.0f} MB",
              flush=True)
    keys = ("tau_aw_rel", "tau_q36_rel", "cos_tau_aw_tau_q36", "delta_current_rel", "delta_current_over_tau_aw",
            "proj_tau_aw_on_tau_q36")
    summ = {}
    for m in ("gate", "up", "down"):
        summ[m] = {"closer_to_q36": sum(r["matrices"][m]["closer_to"] == "q36" for r in rows), "of": len(rows)}
        for k in keys:
            xs = [r["matrices"][m][k] for r in rows]
            summ[m][k] = {"median": st.median(xs), "min": min(xs), "max": max(xs)}
        for pair in ("base_vs_q36", "base_vs_aw", "aw_vs_q36"):
            for s in ("rel", "cos"):
                xs = [r["matrices"][m][pair][s] for r in rows]
                summ[m][f"{pair}_{s}"] = {"median": st.median(xs), "min": min(xs), "max": max(xs)}
    per_layer = {}
    for L in range(30, 40):
        rs = [r for r in rows if r["layer"] == L]
        per_layer[L] = {m: {k: st.median(r["matrices"][m][k] for r in rs) for k in ("tau_aw_rel", "tau_q36_rel",
                        "cos_tau_aw_tau_q36", "delta_current_rel")} | {"base_vs_q36_rel": st.median(
                        r["matrices"][m]["base_vs_q36"]["rel"] for r in rs), "base_vs_aw_rel": st.median(
                        r["matrices"][m]["base_vs_aw"]["rel"] for r in rs)} for m in ("gate", "up", "down")}
    rep = {"date": time.strftime("%F %T"), "base": [BASE_REPO, BASE_REV], "q36": [Q36_REPO, Q36_REV],
           "agentworld": str(AW), "sample": sample(), "sampling_md_sha256": hashlib.sha256(samp.read_bytes()).hexdigest(),
           "bytes_read": dict(spent), "summary": summ, "per_layer": per_layer, "rows": rows}
    (OUT / "l3_report.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps({"bytes_read": rep["bytes_read"], "summary": summ}, indent=1))
    return 0


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    raise SystemExit({"l1": l1, "l2": l2, "l3": l3}[sys.argv[1]]())
