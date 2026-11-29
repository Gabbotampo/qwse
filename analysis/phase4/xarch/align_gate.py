"""Cross-architecture alignment gate (Phase 4, 2026-11-28): can the expert-input space of one model be mapped
linearly onto another model's? This decides whether transplanting experts between incompatible models (same width,
different basis) is worth building.

Both models read the same calibration text (llama-qwse-moe, QWSE_MOE_STATES=1). Their tokenizers differ, so tokens
are paired where both tokenizations end at the same byte offset. For each target layer, a ridge map from the target's
FFN input (attn_post_norm) to the source's FFN input at several depth-matched source layers is fitted on the first
80 % of the paired tokens and scored on the last 20 % (R^2, and the same with an orthogonal map). A control with the
source tokens shuffled gives the chance level. Closed-form least squares only; no gradient step.

  python analysis/phase4/xarch/align_gate.py --target-gguf T.gguf --target T1.moe T2.moe ... \
      --source-gguf S.gguf --source S1.moe S2.moe ... --out gate.json
(one capture per corpus chunk, the same chunks in the same order for both models; pairs are concatenated)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "phase4"))
sys.path.insert(0, str(ROOT / "tools/llama.cpp-p3/gguf-py"))
from gguf import GGUFReader  # noqa: E402
from qwse_p4.moe_capture import read_capture  # noqa: E402


def _byte_decoder() -> dict[str, int]:
    bs = list(range(ord("!"), ord("~") + 1)) + list(range(ord("¡"), ord("¬") + 1)) + list(range(ord("®"), ord("ÿ") + 1))
    cs = bs[:]
    n = 0
    for b in range(256):
        if b not in bs:
            bs.append(b)
            cs.append(256 + n)
            n += 1
    return {chr(c): b for b, c in zip(bs, cs)}


def token_bytes(gguf: Path) -> list[bytes]:
    r = GGUFReader(str(gguf))
    f = r.fields["tokenizer.ggml.tokens"]
    dec = _byte_decoder()
    out = []
    for i in f.data:
        s = bytes(f.parts[i]).decode("utf-8", "replace")
        out.append(bytes(dec.get(ch, 0) for ch in s) if all(ch in dec for ch in s) else s.encode())
    return out


def end_offsets(tokens: np.ndarray, vocab: list[bytes]) -> np.ndarray:
    return np.cumsum([len(vocab[t]) for t in tokens])


def pair(t_tok, t_vocab, s_tok, s_vocab):
    te, se = end_offsets(t_tok, t_vocab), end_offsets(s_tok, s_vocab)
    common, ti, si = np.intersect1d(te, se, return_indices=True)
    return ti, si


def ridge_r2(X, Y, split, alpha_rel=1e-2, ortho=False):
    Xtr, Xte, Ytr, Yte = X[:split], X[split:], Y[:split], Y[split:]
    mx, my = Xtr.mean(0), Ytr.mean(0)
    A, B = Xtr - mx, Ytr - my
    if ortho:
        u, _, vt = np.linalg.svd(A.T @ B, full_matrices=False)
        W = u @ vt
        s = (np.sum((A @ W) * B) / np.sum((A @ W) ** 2))
        W = W * s
    else:
        G = A.T @ A
        G[np.diag_indices_from(G)] += alpha_rel * np.trace(G) / G.shape[0]
        W = np.linalg.solve(G, A.T @ B)
    P = (Xte - mx) @ W + my
    return float(1 - np.sum((Yte - P) ** 2) / np.sum((Yte - Yte.mean(0)) ** 2))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--target-gguf", type=Path, required=True)
    ap.add_argument("--target", nargs="+", type=Path, required=True)
    ap.add_argument("--source-gguf", type=Path, required=True)
    ap.add_argument("--source", nargs="+", type=Path, required=True)
    ap.add_argument("--window", type=int, default=2, help="source layers tried around the depth-matched one")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    assert len(a.target) == len(a.source), "one capture per chunk for each model"
    tv, sv = token_bytes(a.target_gguf), token_bytes(a.source_gguf)
    T, S = {"n_tokens": 0, "layers": {}}, {"n_tokens": 0, "layers": {}}
    for tc, sc in zip(a.target, a.source):
        t, s_ = read_capture(tc), read_capture(sc)
        ti, si = pair(t["tokens"], tv, s_["tokens"], sv)
        for D, c, idx in ((T, t, ti), (S, s_, si)):
            D["n_tokens"] += int(c["n_tokens"])
            for L, r in c["layers"].items():
                D["layers"].setdefault(L, {"states": []})["states"].append(r["states"][idx])
        del t, s_
    for D in (T, S):
        for L in D["layers"]:
            D["layers"][L]["states"] = np.concatenate(D["layers"][L]["states"])
    n = len(next(iter(T["layers"].values()))["states"])
    ti = si = np.arange(n)
    split = int(n * 0.8)
    rng = np.random.default_rng(0)
    tl, sl = sorted(T["layers"]), sorted(S["layers"])
    res = {"paired_tokens": n, "target_tokens": T["n_tokens"], "source_tokens": S["n_tokens"], "layers": []}
    print(f"paired {n} of {T['n_tokens']} target / {S['n_tokens']} source tokens", flush=True)
    nT = int(GGUFReader(str(a.target_gguf)).fields[[k for k in GGUFReader(str(a.target_gguf)).fields if k.endswith(".block_count")][0]].parts[-1][0])
    rs = GGUFReader(str(a.source_gguf))
    nS = int(rs.fields[[k for k in rs.fields if k.endswith(".block_count")][0]].parts[-1][0])
    res["target_blocks"], res["source_blocks"] = nT, nS
    for L in tl:
        X = T["layers"][L]["states"][ti]
        c = round(L * (nS - 1) / (nT - 1))          # depth-matched source layer, by real layer numbers
        cands = [j for j in sl if abs(j - c) <= a.window]
        best = None
        for j in cands:
            Y = S["layers"][j]["states"][si]
            r = {"target_layer": L, "depth_matched": c, "source_layer": j,
                 "r2_ridge_a0.01": ridge_r2(X, Y, split, 1e-2), "r2_ridge_a1": ridge_r2(X, Y, split, 1.0),
                 "r2_ortho": ridge_r2(X, Y, split, ortho=True)}
            r["r2_best"] = max(r["r2_ridge_a0.01"], r["r2_ridge_a1"], r["r2_ortho"])
            if best is None or r["r2_best"] > best["r2_best"]:
                best = r
        Y = S["layers"][best["source_layer"]]["states"][si]
        best["r2_shuffled_control"] = ridge_r2(X, Y[rng.permutation(n)], split, 1.0)
        best["r2_reverse_ridge_a1"] = ridge_r2(Y, X, split, 1.0)
        best["r2_reverse_ortho"] = ridge_r2(Y, X, split, ortho=True)
        res["layers"].append(best)
        print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in best.items()}), flush=True)
    a.out.write_text(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
