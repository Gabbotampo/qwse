"""Variant "soup": a weighted average of the base and abliteration-projected Qwen3.6 fine-tunes (Phase 4, 2026-11-29).

    W = w0 * W_base + sum_i w_i * D_i,   D_i = (I - r r^T) W_donor_i on the residual writers, W_donor_i elsewhere

The base (huihui) is (I - r r^T) W_Q36 on the residual writers and W_Q36 elsewhere, with r the global refusal direction
measured in donor_probes (abliteration_r_probe.npy; see swe_abl_build.py). Every donor is a fine-tune of Qwen3.6, so
the soup equals the base plus a weighted sum of the donors' post-training deltas, all projected like the base. The
Qwen3.6 original is never needed, and averaging Q4 weights averages their quantisation noise.

Built from i1-Q4_K_M GGUFs (mradermacher, one recipe). Every tensor of the selected layers is decoded from each source
(gguf-py dequantize), mixed in float32, and re-quantised to the BASE tensor's type with the Logics-SWE imatrix (same
architecture), per expert for the stacked expert tensors. Tensors outside the selected layers (and the global ones:
token_embd, output, output_norm) keep the base's bytes. Sizes and offsets equal the base GGUF's. No gradient step.

  python soup_build.py OUT_DIR --base-weight 0.6 --donor A.gguf:0.1 --donor B.gguf:0.1 ... [--layers 0-39]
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
import swe_abl_build as sab  # noqa: E402
import swe_layout_check as sl  # noqa: E402

gp = sl.gp
from gguf import GGUFReader  # noqa: E402

ROOT = HERE.parents[2]
BASE = ROOT / "models/candidates/huihui-qwen3.6-35b-a3b-abliterated/Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf"
WRITERS = ("ssm_out", "attn_output", "ffn_down_shexp", "ffn_down_exps")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("--base", default=str(BASE))
    ap.add_argument("--base-weight", type=float, required=True)
    ap.add_argument("--donor", action="append", required=True, help="PATH:WEIGHT")
    ap.add_argument("--layers", default="0-39")
    a = ap.parse_args(argv)
    donors = [(Path(d.rsplit(":", 1)[0]), float(d.rsplit(":", 1)[1])) for d in a.donor]
    wsum = a.base_weight + sum(w for _, w in donors)
    if abs(wsum - 1.0) > 1e-6:
        raise SystemExit(f"weights sum to {wsum}, not 1")
    lo, hi = map(int, a.layers.split("-"))
    layers = set(range(lo, hi + 1))
    out_dir = Path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "model.gguf"
    if out.exists():
        raise SystemExit(f"{out} exists")
    base = Path(a.base)
    r = sab.direction().astype(np.float32)
    lay = gp.parse(base)
    srcs = [(gp.parse(p), np.memmap(p, dtype=np.uint8, mode="r"), w) for p, w in donors]
    dts = [{t.name: t for t in L.tensors} for L, _, _ in srcs]
    ir = {t.name: t for t in GGUFReader(str(sl.IMAT)).tensors}
    q = sl.IQuantiser()
    bmm = np.memmap(base, dtype=np.uint8, mode="r")
    part = Path(str(out) + ".partial")
    shutil.copyfile(base, part)
    fd = os.open(part, os.O_RDWR)
    t0 = time.time()
    recs = []

    def sl_raw(L, mm, t, e, n_e):
        per = t.nbytes // n_e
        s = L.data_start + t.offset + e * per
        return np.asarray(mm[s:s + per])

    def shape2(t):
        if len(t.dims) == 1:
            return 1, int(t.dims[0])
        return int(t.dims[1]), int(t.dims[0])

    try:
        for t in lay.tensors:
            parts = t.name.split(".")
            if parts[0] != "blk" or int(parts[1]) not in layers:
                continue
            ds = [d.get(t.name) for d in dts]
            if any(x is None or x.dims != t.dims for x in ds):
                raise SystemExit(f"{t.name}: missing or different shape in a donor")
            writer = parts[2] in WRITERS
            n_e = int(t.dims[2]) if len(t.dims) == 3 else 1
            rows, cols = shape2(t)
            per = t.nbytes // n_e
            h = hashlib.sha256()
            dmax = 0.0
            for e in range(n_e):
                wb = gp.decode(sl_raw(lay, bmm, t, e, n_e), t.type, rows, cols)
                mix = a.base_weight * wb
                for (L, mm, w), dt in zip(srcs, ds):
                    wd = gp.decode(sl_raw(L, mm, dt, e, n_e), dt.type, rows, cols)
                    if writer:
                        wd = wd - np.outer(r, r @ wd)
                    mix += w * wd
                body = q.encode_i(mix.astype(np.float32), t.type, sl.imatrix(ir, t.name, e if n_e > 1 else None))
                if len(body) != per:
                    raise SystemExit(f"{t.name}: encoded {len(body)} bytes, expected {per}")
                if os.pwrite(fd, body, lay.data_start + t.offset + e * per) != per:
                    raise SystemExit("short write")
                h.update(body)
                if e == 0:
                    dmax = float(np.linalg.norm(mix - wb) / max(np.linalg.norm(wb), 1e-12))
            recs.append({"tensor": t.name, "type": gp.GGMLQuantizationType(t.type).name, "writer_projected": writer,
                         "rel_change_vs_base_first_slice": dmax, "sha256": h.hexdigest()})
            if parts[2] == "ffn_down_exps":
                print(json.dumps({"layer": int(parts[1]), "elapsed_s": round(time.time() - t0)}), flush=True)
    finally:
        os.fsync(fd)
        os.close(fd)
    os.rename(part, out)
    man = {"variant": "soup", "base": str(base), "base_sha256": gp.sha256_file(base), "base_weight": a.base_weight,
           "donors": [{"path": str(p), "weight": w, "sha256": gp.sha256_file(p)} for p, w in donors],
           "layers": sorted(layers), "imatrix": str(sl.IMAT), "imatrix_sha256": gp.sha256_file(sl.IMAT),
           "direction_npy_sha256": hashlib.sha256(sab.R_PROBE.read_bytes()).hexdigest(),
           "quantiser_lib": str(q.path), "quantiser_lib_sha256": gp.sha256_file(q.path),
           "tensors_rewritten": len(recs), "output_bytes": out.stat().st_size, "output_sha256": gp.sha256_file(out),
           "seconds": round(time.time() - t0), "tensors": recs}
    (out_dir / "model.gguf.build.json").write_text(json.dumps(man, indent=1))
    print(json.dumps({k: v for k, v in man.items() if k != "tensors"}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
