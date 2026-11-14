"""Phase 3 / D: task-vector statistics of the compatible donors, per tensor (no model is built, CPU only).

For every tensor of Qwen3-8B (I) and each donor D (Nemotron-Cascade-8B, DeepSeek-R1-0528-Qwen3-8B):
  rel   = ||D - I|| / ||I||                  how far the fine-tune moved that matrix
  cos   = cos(D_nemo - I, D_deepseek - I)     whether the two donors push the same matrix in the same direction
Grouped by layer and by component (attn_q/k/v/o, ffn_gate/up/down, norms, embeddings). Used to decide whether
per-group lambdas are justified (brief §5) instead of one global lambda. Streams row blocks: low RAM.

  nice -n 19 python analysis/donors/task_vector_stats.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT))
from make_e13_donor import LocalST  # noqa: E402

H = ROOT / "checkpoints/e13/hf"
DONORS = {"nemotron": "nvidia__Nemotron-Cascade-8B", "deepseek": "deepseek-ai__DeepSeek-R1-0528-Qwen3-8B"}
OUT = ROOT / "analysis/donors/task_vector_stats.json"


def main() -> None:
    I = LocalST(H / "Qwen__Qwen3-8B")
    Ds = {k: LocalST(H / v) for k, v in DONORS.items()}
    res = {}
    names = sorted(I.meta)
    for n, name in enumerate(names):
        shape = I.meta[name][2]
        rows = shape[0]
        step = max(1, (1 << 24) // max(1, int(np.prod(shape[1:])) if len(shape) > 1 else 1))
        ii = 0.0
        dd = {k: 0.0 for k in Ds}
        cross = 0.0
        for r0 in range(0, rows, step):
            r1 = min(rows, r0 + step)
            wi = I.get(name, r0, r1).astype(np.float64)
            ii += float((wi * wi).sum())
            deltas = {}
            for k, D in Ds.items():
                d = D.get(name, r0, r1).astype(np.float64) - wi
                dd[k] += float((d * d).sum())
                deltas[k] = d
            cross += float((deltas["nemotron"] * deltas["deepseek"]).sum())
        res[name] = {"shape": shape,
                     **{f"rel_{k}": float(np.sqrt(dd[k] / ii)) if ii else None for k in Ds},
                     "cos_nemotron_deepseek": cross / np.sqrt(dd["nemotron"] * dd["deepseek"]) if dd["nemotron"] and dd["deepseek"] else None}
        if n % 20 == 0:
            print(f"{n}/{len(names)} {name} {res[name]}", flush=True)
            OUT.write_text(json.dumps(res, indent=0))
    OUT.write_text(json.dumps(res, indent=0))
    # summary by component and by layer third
    comp = {}
    for name, r in res.items():
        parts = name.split(".")
        if parts[1] == "layers":
            L = int(parts[2])
            c = ".".join(parts[3:-1])
            band = "early(0-11)" if L < 12 else ("mid(12-23)" if L < 24 else "late(24-35)")
        else:
            c, band = name, "-"
        for key in (c, f"{band}:{c}"):
            comp.setdefault(key, []).append(r)
    summ = {}
    for key, rs in sorted(comp.items()):
        summ[key] = {f: round(float(np.mean([x[f] for x in rs if x[f] is not None])), 5)
                     for f in ("rel_nemotron", "rel_deepseek", "cos_nemotron_deepseek")}
    (ROOT / "analysis/donors/task_vector_summary.json").write_text(json.dumps(summ, indent=1))
    for key, s in summ.items():
        if ":" in key or "layers" not in key:
            print(f"{key:45s} {s}")


if __name__ == "__main__":
    main()
