"""Variant "SWE-abl": Logics-SWE-Qwen3.6-35B-A3B with huihui's abliteration direction (Phase 4, 2026-11-25).

Findings this rests on (analysis/phase4/t1_pipeline/donor_probes/):
- huihui's abliteration of Qwen3.6 changes ONLY the residual writers (linear_attn.out_proj / self_attn.o_proj,
  shared_expert.down_proj, every routed expert's down_proj), by W_abl = (I - r r^T) W_Q36 with ONE global unit
  direction r in the 2048-d residual space (rank 1, |cos| = 1.000 between layers 0/5/20/35/39);
- Logics-SWE differs from Qwen3.6 by 0.15-0.35 % on every tensor, orthogonal to the abliteration.

So the variant is  W' = (I - r r^T) W_SWE  on the residual writers, and W_SWE everywhere else. Built from the donor's
own i1-Q4_K_M GGUF (mradermacher, same recipe as the base GGUF): every tensor that is not a residual writer is
copied byte for byte; each residual writer is recomputed from the donor's BF16 weights (HTTP byte ranges, never
stored), projected, and quantised to the SAME type with the donor's imatrix (ggml_quantize_chunk of the spec's
quantiser library). Sizes and offsets are unchanged, so the output has the donor GGUF's exact layout.

GGUF layout of the residual writers (checked by swe_layout_check.py): rows = residual dim, as in HF; ssm_out's
columns are the HF columns with value heads reordered [0,2,..,30,1,3,..,31] (128 columns each); verified per layer.

  python swe_abl_build.py OUT_DIR [--layers 0-39] [--lam 1.0]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import donor_delta_probe as dp  # noqa: E402
import swe_layout_check as sl  # noqa: E402

gp = sl.gp
from gguf import GGUFReader  # noqa: E402

DONOR_SHA_PATCHED = "461b9bdd3028d51f62a927634279b0dad00538784ed6e1576f9bb8d1c0cf2db8"
SWE_REV = "8a8ae508b9143423fa4cbf88982d69f01e11111e"
R_PROBE = dp.OUT / "abliteration_r_probe.npy"
PERM = np.concatenate([np.arange(128) + 128 * h for h in list(range(0, 32, 2)) + list(range(1, 32, 2))])


def direction():
    """The global refusal direction: mean of the per-layer probes, sign-aligned, normalised."""
    R = np.load(R_PROBE)
    R = R * np.sign(R @ R[0])[:, None]
    r = R.mean(0)
    return r / np.linalg.norm(r)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("--layers", default="0-39")
    ap.add_argument("--lam", type=float, default=1.0, help="strength of the projection (1.0 = huihui's)")
    a = ap.parse_args(argv)
    lo, hi = map(int, a.layers.split("-"))
    layers = list(range(lo, hi + 1))
    out_dir = Path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "model.gguf"
    if out.exists():
        raise SystemExit(f"{out} exists")
    if gp.sha256_file(sl.GGUF) != DONOR_SHA_PATCHED:
        raise SystemExit("donor GGUF sha256 differs")
    r = direction().astype(np.float64)
    lay = gp.parse(sl.GGUF)
    gt = {t.name: t for t in lay.tensors}
    ir = {t.name: t for t in GGUFReader(str(sl.IMAT)).tensors}
    hf = {"ssm_out": "linear_attn.out_proj.weight", "attn_output": "self_attn.o_proj.weight",
          "ffn_down_shexp": "mlp.shared_expert.down_proj.weight"}

    def wanted(wm):
        return [n for n in wm if any(n.startswith(f"model.language_model.layers.{L}.") for L in layers)
                and (n.endswith(tuple(hf.values())) or ".down_proj.weight" in n) and "visual" not in n]
    rev, _, swe = dp.hub(sl.SWE, SWE_REV, wanted)
    from concurrent.futures import ThreadPoolExecutor
    pool = ThreadPoolExecutor(6)                          # explicit look-ahead over the expert rows (not contiguous)
    q = sl.IQuantiser()
    t0 = time.time()
    part = Path(str(out) + ".partial")
    shutil.copyfile(sl.GGUF, part)
    fd = os.open(part, os.O_RDWR)
    src = np.memmap(sl.GGUF, dtype=np.uint8, mode="r")
    recs, bad = [], []

    def put(t, off, body):
        n = os.pwrite(fd, body, lay.data_start + t.offset + off)
        if n != len(body):
            raise SystemExit("short write")

    def project(w):
        return w - a.lam * np.outer(r, r @ w)

    try:
        for L in layers:
            for g, h in hf.items():
                n = f"blk.{L}.{g}.weight"
                if n not in gt:
                    continue
                t = gt[n]
                w = dp.read_tensor(swe, f"model.language_model.layers.{L}.{h}")
                if g == "ssm_out":
                    w = w[:, PERM]
                raw = np.asarray(src[lay.data_start + t.offset: lay.data_start + t.offset + t.nbytes])
                wd = gp.decode(raw, t.type, t.dims[1], t.dims[0]).astype(np.float64)
                c0 = dp.cos(w, wd)
                wp = project(w)
                body = q.encode_i(wp.astype(np.float32), t.type, sl.imatrix(ir, n))
                put(t, 0, body)
                wn = gp.decode(np.frombuffer(body, np.uint8), t.type, t.dims[1], t.dims[0]).astype(np.float64)
                land = float((wn - wd).ravel() @ (wp - w).ravel() / ((wp - w).ravel() @ (wp - w).ravel()))
                rec = {"tensor": n, "type": gp.GGMLQuantizationType(t.type).name, "cos_swe_vs_donor_gguf": c0,
                       "retention_of_projection": land, "resid_along_r_after": float(np.linalg.norm(r @ wn) / np.linalg.norm(r @ wd)),
                       "sha256": hashlib.sha256(body).hexdigest()}
                recs.append(rec)
                if c0 < 0.99:
                    raise SystemExit(f"{n}: cos(SWE, donor GGUF) {c0:.4f} < 0.99: layout mismatch")
            n = f"blk.{L}.ffn_down_exps.weight"
            t = gt[n]
            per = t.nbytes // t.dims[2]
            h = hashlib.sha256()
            cmin, rets, along = 1.0, [], []
            fut = {e: pool.submit(dp.Unfused(swe).matrix, L, e, "down") for e in range(min(12, t.dims[2]))}
            for e in range(t.dims[2]):
                if e + 12 < t.dims[2]:
                    fut[e + 12] = pool.submit(dp.Unfused(swe).matrix, L, e + 12, "down")
                w = fut.pop(e).result().astype(np.float64)
                raw = np.asarray(src[lay.data_start + t.offset + e * per: lay.data_start + t.offset + (e + 1) * per])
                wd = gp.decode(raw, t.type, t.dims[1], t.dims[0]).astype(np.float64)
                cmin = min(cmin, dp.cos(w, wd))
                wp = project(w)
                body = q.encode_i(wp.astype(np.float32), t.type, sl.imatrix(ir, n, e))
                put(t, e * per, body)
                h.update(body)
                if e % 16 == 0:
                    wn = gp.decode(np.frombuffer(body, np.uint8), t.type, t.dims[1], t.dims[0]).astype(np.float64)
                    rets.append(float((wn - wd).ravel() @ (wp - w).ravel() / ((wp - w).ravel() @ (wp - w).ravel())))
                    along.append(float(np.linalg.norm(r @ wn) / np.linalg.norm(r @ wd)))
            recs.append({"tensor": n, "type": gp.GGMLQuantizationType(t.type).name, "min_cos_swe_vs_donor_gguf": cmin,
                         "retention_of_projection_sampled": [min(rets), max(rets)],
                         "resid_along_r_after_sampled": [min(along), max(along)], "sha256": h.hexdigest()})
            if cmin < 0.99:
                raise SystemExit(f"{n}: min cos(SWE, donor GGUF) {cmin:.4f} < 0.99: layout mismatch")
            print(json.dumps({"layer": L, "elapsed_s": round(time.time() - t0), "bad": bad[-3:]}), flush=True)
    finally:
        os.fsync(fd)
        os.close(fd)
    if bad:
        raise SystemExit(f"layout check failed: {bad[:5]} (output left as {part})")
    os.rename(part, out)
    unchanged_ok = True
    lo_ = gp.parse(out)
    mo = np.memmap(out, dtype=np.uint8, mode="r")
    changed = {x["tensor"] for x in recs}
    for t in lo_.tensors:
        if t.name in changed:
            continue
        a_ = lay.data_start + t.offset
        if hashlib.sha256(bytes(mo[a_:a_ + t.nbytes])).digest() != hashlib.sha256(bytes(src[a_:a_ + t.nbytes])).digest():
            unchanged_ok = False
    man = {"variant": "SWE-abl", "lam": a.lam, "layers": layers, "donor_gguf_sha256": DONOR_SHA_PATCHED,
           "swe_repo": sl.SWE, "swe_revision": rev, "imatrix": str(sl.IMAT), "imatrix_sha256": gp.sha256_file(sl.IMAT),
           "direction_npy_sha256": hashlib.sha256(R_PROBE.read_bytes()).hexdigest(),
           "direction_sha256": hashlib.sha256(direction().astype(np.float64).tobytes()).hexdigest(),
           "quantiser_lib": str(q.path), "quantiser_lib_sha256": gp.sha256_file(q.path),
           "tensors_rewritten": len(changed), "unchanged_tensors_byte_identical": unchanged_ok,
           "output_bytes": out.stat().st_size, "output_sha256": gp.sha256_file(out),
           "swe_bytes_read": sum(x["bytes"] for x in swe.backend.http_log), "seconds": round(time.time() - t0),
           "tensors": recs}
    (out_dir / "model.gguf.build.json").write_text(json.dumps(man, indent=1))
    print(json.dumps({k: v for k, v in man.items() if k != "tensors"}, indent=1))
    return 0 if unchanged_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
