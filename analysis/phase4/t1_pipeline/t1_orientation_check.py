"""Orientation check of a real T1a build (2026-11-24): for a few sampled experts of each band layer, the base GGUF's
expert matrix must match the Qwen3.6 reference at the SAME index and matrix (cos ~0.997, T0 finding) and not the
other matrix (gate vs up) or another expert; the variant must move towards AgentWorld (cos(out, donor) > cos(base,
donor)). This catches a gate/up swap or an index shift, which the acceptance (same sources on both sides) cannot.

  python t1_orientation_check.py VARIANT_GGUF [--layers 30 35 39] [--experts 2]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1_build as tb  # noqa: E402
import t1_pipeline as tp  # noqa: E402


def cos(a, b):
    a, b = a.ravel().astype(np.float64), b.ravel().astype(np.float64)
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("variant")
    ap.add_argument("--config", default="T1a_lam1.0")
    ap.add_argument("--layers", type=int, nargs="+", default=[30, 35, 39])
    ap.add_argument("--experts", type=int, default=2)
    a = ap.parse_args(argv)
    spec = tp.load_spec()
    g = dict(spec["configs"][a.config]["gguf_patch_spec"])
    base = tp.ROOT / g["base"]
    donor, ref, _ = tb.sources(g, a.layers)
    lb, mb, tb_ = tp._tensors(base)
    lo, mo, to = tp._tensors(Path(a.variant))
    rows, ok = [], True
    for L in a.layers:
        for e in tp.sampled(L, 256)[:a.experts]:
            for m, other in (("gate", "up"), ("up", "gate"), ("down", None)):
                n = f"blk.{L}.{tp.gp.MATRIX[m]}.weight"
                wb, wo = tp._deq(lb, mb, tb_[n], e), tp._deq(lo, mo, to[n], e)
                r, d = ref.matrix(L, e, m), donor.matrix(L, e, m)
                row = {"layer": L, "expert": e, "m": m, "cos_base_ref": cos(wb, r),
                       "cos_base_ref_other_expert": cos(wb, ref.matrix(L, (e + 1) % 256, m)),
                       "cos_base_donor": cos(wb, d), "cos_out_donor": cos(wo, d)}
                if other:
                    row["cos_base_ref_other_matrix"] = cos(wb, ref.matrix(L, e, other))
                row["ok"] = (row["cos_base_ref"] > 0.98 and row["cos_base_ref_other_expert"] < 0.5
                             and row.get("cos_base_ref_other_matrix", 0) < 0.5
                             and row["cos_out_donor"] > row["cos_base_donor"])
                ok &= row["ok"]
                rows.append(row)
    rep = {"variant": a.variant, "ok": ok, "rows": rows, "reference_bytes_read": ref.bytes_read}
    Path(a.variant + ".orientation.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps({"ok": ok, "min_cos_base_ref": min(r["cos_base_ref"] for r in rows),
                      "max_cos_other": max(max(r["cos_base_ref_other_expert"], r.get("cos_base_ref_other_matrix", 0))
                                           for r in rows)}, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
