"""Phase 6B, the τ_AW⊥ AgentWorld component on E18 (docs/phase6/PHASE6_PLAN.md).

For every routed expert matrix (gate, up, down) of the chosen layers:
    τ = W_AW − W_Q36,   u = W_Q36 − W_Base,   τ⊥ = τ − (⟨τ,u⟩ / ⟨u,u⟩) u,   W' = W_E18 + λ τ⊥
(per matrix; docs/phase5/research/PHASE5_WEIGHT_MERGING_DESIGN.md). W_E18 is decoded from E18's GGUF (the template:
every other tensor is copied byte for byte), each W' is quantised back to the tensor's type with the Logics-SWE
importance matrix, so the layout and size are E18's.

Sources: AgentWorld BF16 from local shards (copied from the T7 for the needed layers), Qwen3.6-35B-A3B and
Qwen3.5-35B-A3B-Base (the base Qwen3.6 was trained from) by HTTP byte ranges, never stored.

  python analysis/phase6/tauaw_build.py OUT_DIR --aw-dir DIR [--layers 30-39] [--lam 0.5]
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

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "analysis/phase4/t1_pipeline"))
import donor_delta_probe as dp  # noqa: E402
import swe_layout_check as sl  # noqa: E402

gp = sl.gp
from gguf import GGUFReader  # noqa: E402
from qwse_p4 import gguf_patch_sources as gs  # noqa: E402

E18_GGUF = Path("$QWSE_DATA/phase5/e18/model.gguf")
E18_SHA = "c0314ff24f33a8a12f281e7cf54805744bba81fa6617fe0cd2fb25d378534bd6"
BASE, BASE_REV = "Qwen/Qwen3.5-35B-A3B-Base", "main"
KINDS = {"gate": "ffn_gate_exps", "up": "ffn_up_exps", "down": "ffn_down_exps"}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("--aw-dir", type=Path, required=True)
    ap.add_argument("--layers", default="30-39")
    ap.add_argument("--lam", type=float, default=0.5)
    a = ap.parse_args(argv)
    lo, hi = map(int, a.layers.split("-"))
    layers = list(range(lo, hi + 1))
    if gp.sha256_file(E18_GGUF) != E18_SHA:
        raise SystemExit("E18 GGUF sha256 differs")
    out_dir = Path(a.out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "model.gguf"
    if out.exists():
        raise SystemExit(f"{out} exists")
    lay = gp.parse(E18_GGUF)
    gt = {t.name: t for t in lay.tensors}
    ir = {t.name: t for t in GGUFReader(str(sl.IMAT)).tensors}

    def wanted(wm):
        return [n for n in wm if any(f".layers.{L}.mlp.experts" in n for L in layers)]
    q36_rev, _, q36 = dp.hub(dp.Q36, dp.Q36_REV, wanted)
    base_rev, _, base = dp.hub(BASE, BASE_REV, wanted)
    aw = gs.ExpertSafetensors(gs.LocalFiles(a.aw_dir), "AgentWorld")
    pool = ThreadPoolExecutor(6)
    q = sl.IQuantiser()
    part = Path(str(out) + ".partial")
    shutil.copyfile(E18_GGUF, part)
    fd = os.open(part, os.O_RDWR)
    src = np.memmap(E18_GGUF, dtype=np.uint8, mode="r")
    recs, t0 = [], time.time()

    def rows(src, L, e):
        """gate, up, down of one expert, read without the source's shared gate/up cache (threads run in parallel)"""
        gu = src._read_row(src._ref(L, "gate_up_proj"), e).astype(np.float64)
        f = gu.shape[0] // 2
        return {"gate": gu[:f], "up": gu[f:], "down": src._read_row(src._ref(L, "down_proj"), e).astype(np.float64)}

    def fetch(L, e):
        return [rows(s, L, e) for s in (aw, q36, base)]

    try:
        for L in layers:
            ts = {m: gt[f"blk.{L}.{g}.weight"] for m, g in KINDS.items()}
            n_exp = ts["down"].dims[2]
            hs = {m: hashlib.sha256() for m in KINDS}
            stat = {m: ([], []) for m in KINDS}
            fut = {e: pool.submit(fetch, L, e) for e in range(min(8, n_exp))}
            for e in range(n_exp):
                if e + 8 < n_exp:
                    fut[e + 8] = pool.submit(fetch, L, e + 8)
                r_aw, r_q, r_b = fut.pop(e).result()
                for m, t in ts.items():
                    per = t.nbytes // t.dims[2]
                    tau, u = r_aw[m] - r_q[m], r_q[m] - r_b[m]
                    c = float((tau * u).sum() / max(float((u * u).sum()), 1e-30))
                    tperp = tau - c * u
                    raw = np.asarray(src[lay.data_start + t.offset + e * per: lay.data_start + t.offset + (e + 1) * per])
                    wd = gp.decode(raw, t.type, t.dims[1], t.dims[0]).astype(np.float64)
                    if wd.shape != tperp.shape:
                        raise SystemExit(f"{t.name} expert {e}: shape {wd.shape} vs {tperp.shape}")
                    body = q.encode_i((wd + a.lam * tperp).astype(np.float32), t.type, sl.imatrix(ir, t.name, e))
                    if os.pwrite(fd, body, lay.data_start + t.offset + e * per) != len(body):
                        raise SystemExit("short write")
                    hs[m].update(body)
                    stat[m][0].append(c); stat[m][1].append(float(np.linalg.norm(tperp) / (np.linalg.norm(wd) + 1e-30)))
            for m, t in ts.items():
                proj, rel = stat[m]
                recs.append({"tensor": t.name, "type": gp.GGMLQuantizationType(t.type).name, "coef_on_u": [min(proj), max(proj)],
                             "rel_norm_tau_perp": [min(rel), float(np.median(rel)), max(rel)], "sha256": hs[m].hexdigest()})
            print(json.dumps({"layer": L, "elapsed_s": round(time.time() - t0)}), flush=True)
    finally:
        os.fsync(fd); os.close(fd)
    os.rename(part, out)
    changed = {r["tensor"] for r in recs}
    lo_, mo = gp.parse(out), np.memmap(out, dtype=np.uint8, mode="r")
    same = all(hashlib.sha256(bytes(mo[lo_.data_start + t.offset: lo_.data_start + t.offset + t.nbytes])).digest()
               == hashlib.sha256(bytes(src[lay.data_start + t.offset: lay.data_start + t.offset + t.nbytes])).digest()
               for t in lo_.tensors if t.name not in changed)
    man = {"variant": "tau_AW_perp", "lam": a.lam, "layers": layers, "template_sha256": E18_SHA,
           "q36": [dp.Q36, q36_rev], "base": [BASE, base_rev], "aw_dir": str(a.aw_dir),
           "imatrix_sha256": gp.sha256_file(sl.IMAT), "quantiser_lib_sha256": gp.sha256_file(q.path),
           "unchanged_tensors_byte_identical": same, "output_sha256": gp.sha256_file(out),
           "seconds": round(time.time() - t0), "tensors": recs}
    (out_dir / "model.gguf.build.json").write_text(json.dumps(man, indent=1))
    print(json.dumps({k: v for k, v in man.items() if k != "tensors"}, indent=1))
    return 0 if same else 1


if __name__ == "__main__":
    raise SystemExit(main())
