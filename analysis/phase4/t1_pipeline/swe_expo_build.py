"""Variant "SWE-expo": extrapolated Logics-SWE task vector plus a partial abliteration (Phase 4, 2026-11-26).

    W' = P_a ( W_SWE + (s - 1) (W_SWE - W_Q36) ),   P_a = I - a r r^T on residual writers, identity elsewhere

- s: scale of the SWE task vector (s = 1: the donor; s > 1: extrapolation, as in ExPO / task arithmetic);
- a: strength of huihui's abliteration direction r (a = 1: full; see swe_abl_build.py and abliteration_probe.py).

Built from the donor's i1-Q4_K_M GGUF (same layout, same types, sizes and offsets). Recomputed from BF16 by HTTP
byte ranges (Logics-SWE @8a8ae508 and Qwen3.6 @345d467b, nothing stored), quantised with the donor's imatrix:
  routed experts gate/up/down (ffn_{gate,up,down}_exps), shared expert gate/up/down (ffn_*_shexp), router
  (ffn_gate_inp, F32), shared-expert gate (ffn_gate_inp_shexp, F32), residual writers ssm_out (value-head column
  order, see swe_abl_build.PERM) / attn_output.
Not recomputed (donor bytes kept, i.e. s = 1 there): attention / DeltaNet input projections (attn_qkv, attn_q/k/v,
attn_gate, ssm_alpha/beta, conv), norms, embeddings, output. Their GGUF layouts are converter-specific.

Every recomputed tensor is checked against the donor GGUF before it is written: cos(W_SWE in GGUF layout,
deq(donor tensor)) >= 0.99 (F32: >= 0.99999), else the build stops.

  python swe_expo_build.py OUT_DIR --scale 1.5 --abl 0.5 [--layers 0-39]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import donor_delta_probe as dp  # noqa: E402
import swe_abl_build as sab  # noqa: E402
import swe_layout_check as sl  # noqa: E402

gp = sl.gp
from gguf import GGUFReader  # noqa: E402

P = "model.language_model.layers.{L}."
DENSE = {  # gguf suffix -> (HF name, is residual writer, column permutation)
    "ssm_out": ("linear_attn.out_proj.weight", True, True),
    "attn_output": ("self_attn.o_proj.weight", True, False),
    "ffn_down_shexp": ("mlp.shared_expert.down_proj.weight", True, False),
    "ffn_gate_shexp": ("mlp.shared_expert.gate_proj.weight", False, False),
    "ffn_up_shexp": ("mlp.shared_expert.up_proj.weight", False, False),
    "ffn_gate_inp": ("mlp.gate.weight", False, False),
    "ffn_gate_inp_shexp": ("mlp.shared_expert_gate.weight", False, False),
}
EXPERTS = {"ffn_gate_exps": ("gate", False), "ffn_up_exps": ("up", False), "ffn_down_exps": ("down", True)}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("--scale", type=float, required=True)
    ap.add_argument("--abl", type=float, required=True)
    ap.add_argument("--layers", default="0-39")
    a = ap.parse_args(argv)
    lo, hi = map(int, a.layers.split("-"))
    layers = list(range(lo, hi + 1))
    out_dir = Path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "model.gguf"
    if out.exists():
        raise SystemExit(f"{out} exists")
    if gp.sha256_file(sl.GGUF) != sab.DONOR_SHA_PATCHED:
        raise SystemExit("donor GGUF sha256 differs")
    r = sab.direction().astype(np.float64)
    lay = gp.parse(sl.GGUF)
    gt = {t.name: t for t in lay.tensors}
    ir = {t.name: t for t in GGUFReader(str(sl.IMAT)).tensors}

    def wanted(wm):
        return [n for n in wm if any(n.startswith(P.format(L=L)) for L in layers) and "visual" not in n
                and (n.endswith(tuple(v[0] for v in DENSE.values())) or ".mlp.experts." in n)]
    srev, _, swe = dp.hub(sl.SWE, sab.SWE_REV, wanted)
    qrev, _, q36 = dp.hub(dp.Q36, dp.Q36_REV, wanted)
    q = sl.IQuantiser()
    pool = ThreadPoolExecutor(16)
    t0 = time.time()
    part = Path(str(out) + ".partial")
    shutil.copyfile(sl.GGUF, part)
    fd = os.open(part, os.O_RDWR)
    src = np.memmap(sl.GGUF, dtype=np.uint8, mode="r")
    recs = []

    def merged(ws, wq, writer):
        w = ws + (a.scale - 1.0) * (ws - wq)
        if writer and a.abl:
            w = w - a.abl * np.outer(r, r @ w)
        return w

    def write(t, off, w, imat):
        if t.type == int(gp.GGMLQuantizationType.F32):
            body = np.ascontiguousarray(w, dtype=np.float32).tobytes()
        else:
            body = q.encode_i(w.astype(np.float32), t.type, imat)
        if os.pwrite(fd, body, lay.data_start + t.offset + off) != len(body):
            raise SystemExit("short write")
        return body

    def deq(t, off, nbytes, rows, cols):
        raw = np.asarray(src[lay.data_start + t.offset + off: lay.data_start + t.offset + off + nbytes])
        return gp.decode(raw, t.type, rows, cols).astype(np.float64)

    def pair(name_s, name_q):
        return dp.read_tensor(swe, name_s), dp.read_tensor(q36, name_q)

    try:
        for L in layers:
            for g, (h, writer, perm) in DENSE.items():
                n = f"blk.{L}.{g}.weight"
                if n not in gt:
                    continue
                t = gt[n]
                ws, wq = pair(P.format(L=L) + h, P.format(L=L) + h)
                if perm:
                    ws, wq = ws[:, sab.PERM], wq[:, sab.PERM]
                rows = t.dims[1] if len(t.dims) > 1 else 1
                ws, wq = ws.reshape(rows, t.dims[0]), wq.reshape(rows, t.dims[0])
                wd = deq(t, 0, t.nbytes, rows, t.dims[0])
                c0 = dp.cos(ws, wd)
                if c0 < (0.99999 if t.type == int(gp.GGMLQuantizationType.F32) else 0.99):
                    raise SystemExit(f"{n}: cos(SWE, donor GGUF) {c0:.5f}: layout mismatch")
                w = merged(ws, wq, writer)
                body = write(t, 0, w, sl.imatrix(ir, n))
                wn = gp.decode(np.frombuffer(body, np.uint8), t.type, rows, t.dims[0]).astype(np.float64)
                d = w - ws
                recs.append({"tensor": n, "type": gp.GGMLQuantizationType(t.type).name, "cos_swe_vs_donor": c0,
                             "rel_change": float(np.linalg.norm(d) / np.linalg.norm(ws)),
                             "retention": float((wn - wd).ravel() @ d.ravel() / max(d.ravel() @ d.ravel(), 1e-30)),
                             "sha256": hashlib.sha256(body).hexdigest()})
            # experts: one fetch per expert of all three matrices from both sources, no shared cache (thread-safe)
            def fetch(e, L=L):
                sw = {m: dp.read_tensor(swe, P.format(L=L) + f"mlp.experts.{e}.{m}_proj.weight") for m in ("gate", "up", "down")}
                gu = q36._read_row(q36._ref(L, "gate_up_proj"), e).astype(np.float64)
                f = gu.shape[0] // 2
                qw = {"gate": gu[:f], "up": gu[f:], "down": q36._read_row(q36._ref(L, "down_proj"), e).astype(np.float64)}
                return sw, qw
            ts = {g: gt[f"blk.{L}.{g}.weight"] for g in EXPERTS}
            E = ts["ffn_down_exps"].dims[2]
            st = {g: {"h": hashlib.sha256(), "cmin": 1.0, "rets": []} for g in EXPERTS}
            fut = {e: pool.submit(fetch, e) for e in range(min(16, E))}
            for e in range(E):
                if e + 16 < E:
                    fut[e + 16] = pool.submit(fetch, e + 16)
                sw, qw = fut.pop(e).result()
                for g, (m, writer) in EXPERTS.items():
                    t = ts[g]
                    per = t.nbytes // E
                    n = f"blk.{L}.{g}.weight"
                    ws, wq = sw[m], qw[m]
                    wd = deq(t, e * per, per, t.dims[1], t.dims[0])
                    c = dp.cos(ws, wd)
                    st[g]["cmin"] = min(st[g]["cmin"], c)
                    if c < 0.99:
                        raise SystemExit(f"{n} expert {e}: cos(SWE, donor GGUF) {c:.4f}: layout mismatch")
                    w = merged(ws, wq, writer)
                    body = write(t, e * per, w, sl.imatrix(ir, n, e))
                    st[g]["h"].update(body)
                    if e % 32 == 0:
                        wn = gp.decode(np.frombuffer(body, np.uint8), t.type, t.dims[1], t.dims[0]).astype(np.float64)
                        d = w - ws
                        st[g]["rets"].append(float((wn - wd).ravel() @ d.ravel() / max(d.ravel() @ d.ravel(), 1e-30)))
            for g in EXPERTS:
                recs.append({"tensor": f"blk.{L}.{g}.weight", "type": gp.GGMLQuantizationType(ts[g].type).name,
                             "min_cos_swe_vs_donor": st[g]["cmin"], "retention_sampled": [min(st[g]["rets"]), max(st[g]["rets"])],
                             "sha256": st[g]["h"].hexdigest()})
            print(json.dumps({"layer": L, "elapsed_s": round(time.time() - t0)}), flush=True)
    finally:
        os.fsync(fd)
        os.close(fd)
    os.rename(part, out)
    lo_ = gp.parse(out)
    mo = np.memmap(out, dtype=np.uint8, mode="r")
    changed = {x["tensor"] for x in recs}
    unchanged_ok = all(
        hashlib.sha256(bytes(mo[lay.data_start + t.offset: lay.data_start + t.offset + t.nbytes])).digest() ==
        hashlib.sha256(bytes(src[lay.data_start + t.offset: lay.data_start + t.offset + t.nbytes])).digest()
        for t in lo_.tensors if t.name not in changed)
    man = {"variant": "SWE-expo", "scale": a.scale, "abl": a.abl, "layers": layers,
           "donor_gguf_sha256": sab.DONOR_SHA_PATCHED, "swe_revision": srev, "q36_revision": qrev,
           "imatrix_sha256": gp.sha256_file(sl.IMAT),
           "direction_sha256": hashlib.sha256(sab.direction().astype(np.float64).tobytes()).hexdigest(),
           "quantiser_lib_sha256": gp.sha256_file(q.path), "tensors_rewritten": len(changed),
           "unchanged_tensors_byte_identical": unchanged_ok, "output_bytes": out.stat().st_size,
           "output_sha256": gp.sha256_file(out),
           "bytes_read": {"swe": sum(x["bytes"] for x in swe.backend.http_log),
                          "q36": sum(x["bytes"] for x in q36.backend.http_log)},
           "seconds": round(time.time() - t0), "tensors": recs}
    (out_dir / "model.gguf.build.json").write_text(json.dumps(man, indent=1))
    print(json.dumps({k: v for k, v in man.items() if k != "tensors"}, indent=1))
    return 0 if unchanged_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
