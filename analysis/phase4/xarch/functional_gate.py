"""Functional cross-architecture gate (Phase 4, 2026-11-28). The R^2 of align_gate.py scores all 2048 dimensions; a
transplanted expert only needs what its router row and its own matrices read. For a target layer L and source layer
j, a ridge map A (target FFN input -> source FFN input) is fitted on the first 80 % of the paired tokens; on the last
20 % it measures:
  - routing: the source router (ffn_gate_inp, F32) applied to A·x_T, top-k overlap with the experts the source
    model really chose (captured ids); the same router on the true x_S gives the ceiling, k/n_expert the chance;
  - expert inputs: for the experts most used on this text, R^2 of W_up·(A·x_T) and W_gate·(A·x_T) against the
    same projections of the true x_S (dequantized from the GGUF).
Closed-form least squares only; no gradient step.

  python analysis/phase4/xarch/functional_gate.py --target-gguf T.gguf --target T*.moe --source-gguf S.gguf \
      --source S*.moe --pairs 20:24 28:34 36:43 --out functional.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "phase4"))
sys.path.insert(0, str(ROOT / "tools/llama.cpp-p3/gguf-py"))
from align_gate import pair, token_bytes  # noqa: E402
from gguf import GGUFReader, quants  # noqa: E402
from qwse_p4.moe_capture import read_capture  # noqa: E402


def ridge(X, Y, alpha_rel=1.0):
    mx, my = X.mean(0), Y.mean(0)
    A = X - mx
    G = A.T @ A
    G[np.diag_indices_from(G)] += alpha_rel * np.trace(G) / G.shape[0]
    W = np.linalg.solve(G, A.T @ (Y - my))
    return lambda Z: (Z - mx) @ W + my


def r2(P, Y):
    return float(1 - np.sum((Y - P) ** 2) / np.sum((Y - Y.mean(0)) ** 2))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--target-gguf", type=Path, required=True)
    ap.add_argument("--target", nargs="+", type=Path, required=True)
    ap.add_argument("--source-gguf", type=Path, required=True)
    ap.add_argument("--source", nargs="+", type=Path, required=True)
    ap.add_argument("--pairs", nargs="+", required=True, help="target:source layer pairs")
    ap.add_argument("--experts", type=int, default=16)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    pairs = [tuple(map(int, p.split(":"))) for p in a.pairs]
    tv, sv = token_bytes(a.target_gguf), token_bytes(a.source_gguf)
    XT = {L: [] for L, _ in pairs}
    XS = {j: [] for _, j in pairs}
    IDS = {j: [] for _, j in pairs}
    for tc, sc in zip(a.target, a.source):
        t, s = read_capture(tc), read_capture(sc)
        ti, si = pair(t["tokens"], tv, s["tokens"], sv)
        for L, j in pairs:
            XT[L].append(t["layers"][L]["states"][ti])
            XS[j].append(s["layers"][j]["states"][si])
            IDS[j].append(s["layers"][j]["ids"][si])
        del t, s
    k = None
    rs = GGUFReader(str(a.source_gguf))
    tens = {t.name: t for t in rs.tensors}
    out = {"pairs": []}
    for L, j in pairs:
        X, Y, ids = np.concatenate(XT[L]), np.concatenate(XS[j]), np.concatenate(IDS[j])
        k = ids.shape[1]
        n = len(X)
        sp = int(n * 0.8)
        f = ridge(X[:sp], Y[:sp])
        Yh, Yt, idt = f(X[sp:]), Y[sp:], ids[sp:]
        Wr = np.asarray(tens[f"blk.{j}.ffn_gate_inp.weight"].data, dtype=np.float32)  # (n_expert, 2048)
        ne = Wr.shape[0]

        def overlap(Z):
            top = np.argsort(-(Z @ Wr.T), axis=1)[:, :k]
            return float(np.mean([len(set(a_) & set(b_)) / k for a_, b_ in zip(top, idt)]))
        rec = {"target_layer": L, "source_layer": j, "tokens_test": int(n - sp), "r2_state": r2(Yh, Yt),
               "route_overlap_mapped": overlap(Yh), "route_overlap_true_states": overlap(Yt),
               "route_overlap_chance": k / ne}
        used = np.bincount(ids[:sp].ravel(), minlength=ne)
        top_e = np.argsort(-used)[: a.experts]
        r_up, r_gate = [], []
        for e in top_e:
            for name, acc in (("ffn_up_exps", r_up), ("ffn_gate_exps", r_gate)):
                t = tens[f"blk.{j}.{name}.weight"]
                W = quants.dequantize(np.asarray(t.data[e]), t.tensor_type).astype(np.float32)  # (512, 2048)
                acc.append(r2(Yh @ W.T, Yt @ W.T))
        rec.update({"experts": [int(e) for e in top_e], "r2_up_proj_median": float(np.median(r_up)),
                    "r2_gate_proj_median": float(np.median(r_gate)), "r2_up_proj_max": float(np.max(r_up))})
        out["pairs"].append(rec)
        print(json.dumps({kk: (round(v, 3) if isinstance(v, float) else v) for kk, v in rec.items() if kk != "experts"}),
              flush=True)
    a.out.write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
