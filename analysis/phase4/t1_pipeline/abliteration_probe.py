"""Structure of huihui's abliteration of Qwen3.6-35B-A3B (2026-11-25), by HTTP byte ranges: for each probed layer,
the refusal direction r is taken as the top left singular vector of D = W_abl - W_Q36 on shared_expert.down_proj;
then for every residual writer of the layer (linear_attn.out_proj / self_attn.o_proj, shared_expert.down_proj,
sampled routed-expert down_proj) it checks how well W_Q36 - r r^T W_Q36 reproduces W_abl, and whether the r of
different layers agree. Also embed_tokens / lm_head rows.

  python abliteration_probe.py [--layers 0 5 20 35 39]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import donor_delta_probe as dp  # noqa: E402

ABL = "huihui-ai/Huihui-Qwen3.6-35B-A3B-abliterated"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--layers", type=int, nargs="+", default=[0, 5, 20, 35, 39])
    a = ap.parse_args(argv)
    P = "model.language_model.layers.{L}."
    keep = ("out_proj.weight", "o_proj.weight", "shared_expert.down_proj.weight", "experts.3.down_proj.weight",
            "experts.200.down_proj.weight", "experts.down_proj")

    def wanted(wm):
        return [n for n in wm if (any(n.startswith(P.format(L=L)) for L in a.layers) and n.endswith(keep))
                or n in ("model.language_model.embed_tokens.weight", "lm_head.weight")]
    a_rev, a_wm, abl = dp.hub(ABL, "main", wanted)
    _, q_wm, ref = dp.hub(dp.Q36, dp.Q36_REV, wanted)
    rs, rows = {}, []
    for L in a.layers:
        n = P.format(L=L) + "mlp.shared_expert.down_proj.weight"
        D = dp.read_tensor(abl, n) - dp.read_tensor(ref, n)
        U, S, _ = np.linalg.svd(D, full_matrices=False)
        r = U[:, 0]
        rs[L] = r
        rows.append({"layer": L, "tensor": "shared_expert.down_proj", "sv_ratio_2_1": float(S[1] / S[0])})
        names = [x for x in a_wm if x.startswith(P.format(L=L)) and x.endswith(("out_proj.weight", "o_proj.weight"))]
        names = [x for x in names if "visual" not in x]
        for x in names + [n]:
            wa, wq = dp.read_tensor(abl, x), dp.read_tensor(ref, x)
            pred = wq - np.outer(r, r @ wq)
            rows.append({"layer": L, "tensor": x.split(f"layers.{L}.")[1],
                         "rel_err_of_projection": float(np.linalg.norm(pred - wa) / np.linalg.norm(wa - wq + 1e-30)),
                         "rel_delta": float(np.linalg.norm(wa - wq) / np.linalg.norm(wq))})
        for e in (3, 200):
            wa, wq = dp.Unfused(abl).matrix(L, e, "down").astype(np.float64), dp.Unfused(ref).matrix(L, e, "down").astype(np.float64)
            pred = wq - np.outer(r, r @ wq)
            rows.append({"layer": L, "tensor": f"expert {e} down",
                         "rel_err_of_projection": float(np.linalg.norm(pred - wa) / np.linalg.norm(wa - wq + 1e-30)),
                         "rel_delta": float(np.linalg.norm(wa - wq) / np.linalg.norm(wq))})
    Ls = sorted(rs)
    cross = {f"{x}-{y}": float(abs(rs[x] @ rs[y])) for i, x in enumerate(Ls) for y in Ls[i + 1:]}
    for n in ("model.language_model.embed_tokens.weight", "lm_head.weight"):
        if n in abl.refs and n in ref.refs:
            r0 = abl.refs[n]
            per = (r0.end - r0.start) // r0.shape[0]
            for i in (0, 1000, 100000):
                ra = dp.gs.decode(abl.backend.read(r0.file, r0.start + i * per, r0.start + (i + 1) * per), r0.dtype, [1, r0.shape[1]])
                q0 = ref.refs[n]
                rq = dp.gs.decode(ref.backend.read(q0.file, q0.start + i * per, q0.start + (i + 1) * per), q0.dtype, [1, q0.shape[1]])
                rows.append({"tensor": f"{n} row {i}", "rel_delta": float(np.linalg.norm(ra - rq) / np.linalg.norm(rq))})
    rec = {"abliterated": ABL, "revision": a_rev, "rows": rows, "abs_cos_between_layer_directions": cross}
    (dp.OUT / "abliteration_structure.json").write_text(json.dumps(rec, indent=1))
    np.save(dp.OUT / "abliteration_r_probe.npy", np.stack([rs[L] for L in Ls]))
    for r in rows:
        print(json.dumps({k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()}))
    print(json.dumps({k: round(v, 4) for k, v in cross.items()}))


if __name__ == "__main__":
    raise SystemExit(main())
