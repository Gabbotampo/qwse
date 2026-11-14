"""Summarise abliteration_probe outputs: per-role gap statistics and cross-layer agreement of null directions.

  python analysis/tensors/abliteration_report.py
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent


def main() -> None:
    probe = json.loads((OUT / "abliteration_probe.json").read_text())
    z = np.load(OUT / "abliteration_null_dirs.npz")
    names = list(z["names"])
    U = z["U"]
    rep = {"roles": {}, "pairs": {}}
    roles = {"attn_output": [], "ffn_down": [], "attn_q": [], "ffn_gate": []}
    for i, n in enumerate(names):
        for r in roles:
            if f".{r}." in n:
                roles[r].append(i)
    for r, idx in roles.items():
        t = [probe["tensors"][names[i]] for i in idx]
        sub = np.abs(U[idx] @ U[idx].T)
        off = sub[~np.eye(len(idx), dtype=bool)]
        adj = [float(sub[k, k + 1]) for k in range(len(idx) - 1)]
        rep["roles"][r] = {
            "gap_median": float(np.median([x["gap_1_2"] for x in t])),
            "gap_min": float(min(x["gap_1_2"] for x in t)),
            "sigma_min_rel_median": float(np.median([x["sigma_min_rel"] for x in t])),
            "cross_layer_abs_cos_mean": float(off.mean()),
            "adjacent_layer_abs_cos_mean": float(np.mean(adj)),
            "adjacent_layer_abs_cos": [round(a, 3) for a in adj],
        }
    # do ffn_down and attn_output of the same layer share the null direction?
    same = [float(abs(U[a] @ U[b])) for a, b in zip(roles["ffn_down"], roles["attn_output"])]
    rep["pairs"]["ffn_down_vs_attn_output_same_layer"] = [round(s, 3) for s in same]
    # first principal direction of all ffn_down null vectors (sign-invariant): how much of each it explains
    D = U[roles["ffn_down"]]
    _, s, vt = np.linalg.svd(D, full_matrices=False)
    r1 = vt[0]
    rep["pairs"]["ffn_down_share_on_common_direction"] = [round(float(abs(d @ r1)), 3) for d in D]
    rep["pairs"]["ffn_down_common_direction_explained"] = float(s[0] ** 2 / (s ** 2).sum())
    rep["random_abs_cos_4096"] = float(np.sqrt(2 / np.pi / 4096))
    np.save(OUT / "ffn_down_common_null_direction.npy", r1.astype(np.float32))
    (OUT / "abliteration_report.json").write_text(json.dumps(rep, indent=1))
    for r, v in rep["roles"].items():
        print(f"{r:12s} gap med {v['gap_median']:6.2f} min {v['gap_min']:5.2f} | cos cross {v['cross_layer_abs_cos_mean']:.3f} adjacent {v['adjacent_layer_abs_cos_mean']:.3f}")
    print("ffn_down vs attn_output same layer:", rep["pairs"]["ffn_down_vs_attn_output_same_layer"])
    print("ffn_down share on common direction:", rep["pairs"]["ffn_down_share_on_common_direction"])
    print("explained:", rep["pairs"]["ffn_down_common_direction_explained"], "random cos:", rep["random_abs_cos_4096"])


if __name__ == "__main__":
    main()
