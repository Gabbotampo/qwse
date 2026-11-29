"""Large-data cross-architecture gate (Phase 4, 2026-11-29). Same measures as align_gate.py and functional_gate.py,
on many chunk captures of a few layer pairs, with a learning curve (R^2 against the number of training tokens), so
it shows whether the alignment saturates. States are kept in float16 until a pair is fitted, to stay under 6 GB.

  python analysis/phase4/xarch/big_gate.py --target-gguf T.gguf --source-gguf S.gguf --dir CAPTURE_DIR \
      --pairs 4:4 12:13 20:23 28:33 36:43 --out big_gate.json
Captures are CAPTURE_DIR/T_chunkNN.moe and CAPTURE_DIR/S_chunkNN.moe. The last 20 % of the chunks are the test set.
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


def fit(X, Y, alpha):
    mx, my = X.mean(0), Y.mean(0)
    A = X - mx
    G = A.T @ A
    G[np.diag_indices_from(G)] += alpha * np.trace(G) / G.shape[0]
    W = np.linalg.solve(G, A.T @ (Y - my))
    return lambda Z: (Z - mx) @ W + my


def r2(P, Y):
    return float(1 - np.sum((Y - P) ** 2) / np.sum((Y - Y.mean(0)) ** 2))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--target-gguf", type=Path, required=True)
    ap.add_argument("--source-gguf", type=Path, required=True)
    ap.add_argument("--dir", type=Path, required=True)
    ap.add_argument("--pairs", nargs="+", required=True)
    ap.add_argument("--experts", type=int, default=16)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    pairs = [tuple(map(int, p.split(":"))) for p in a.pairs]
    chunks = sorted(p.name[2:-4] for p in a.dir.glob("T_chunk*.moe") if (a.dir / f"S_{p.name[2:]}").exists())
    tv, sv = token_bytes(a.target_gguf), token_bytes(a.source_gguf)
    XT = {L: [] for L, _ in pairs}
    XS = {j: [] for _, j in pairs}
    IDS = {j: [] for _, j in pairs}
    sizes = []
    for c in chunks:
        t, s = read_capture(a.dir / f"T_{c}.moe"), read_capture(a.dir / f"S_{c}.moe")
        ti, si = pair(t["tokens"], tv, s["tokens"], sv)
        sizes.append(len(ti))
        for L, j in pairs:
            XT[L].append(t["layers"][L]["states"][ti].astype(np.float16))
            XS[j].append(s["layers"][j]["states"][si].astype(np.float16))
            IDS[j].append(s["layers"][j]["ids"][si])
        del t, s
    n_test_chunks = max(1, len(chunks) // 5)
    n_train = int(sum(sizes[:-n_test_chunks]))
    out = {"chunks": len(chunks), "paired_tokens": int(sum(sizes)), "train_tokens": n_train, "pairs": []}
    print(json.dumps({k: out[k] for k in ("chunks", "paired_tokens", "train_tokens")}), flush=True)
    rs = GGUFReader(str(a.source_gguf))
    tens = {t.name: t for t in rs.tensors}
    for L, j in pairs:
        X = np.concatenate(XT[L]).astype(np.float32)
        Y = np.concatenate(XS[j]).astype(np.float32)
        ids = np.concatenate(IDS[j])
        Xtr, Ytr, Xte, Yte, idt = X[:n_train], Y[:n_train], X[n_train:], Y[n_train:], ids[n_train:]
        rec = {"target_layer": L, "source_layer": j, "test_tokens": int(len(Xte)), "curve": []}
        best_f, best = None, -9.0
        for m in sorted({min(n_train, v) for v in (3000, 6000, 12000, 25000, n_train)}):
            bm, fm = -9.0, None
            for alpha in (0.1, 0.3, 1.0, 3.0):
                f = fit(Xtr[:m], Ytr[:m], alpha)
                v = r2(f(Xte), Yte)
                if v > bm:
                    bm, fm, am = v, f, alpha
            rec["curve"].append({"train_tokens": int(m), "r2": bm, "alpha": am})
            if m == n_train:
                best_f, best = fm, bm
        Yh = best_f(Xte)
        Wr = np.asarray(tens[f"blk.{j}.ffn_gate_inp.weight"].data, dtype=np.float32)
        k = ids.shape[1]
        top = np.argsort(-(Yh @ Wr.T), axis=1)[:, :k]
        rec["route_overlap_mapped"] = float(np.mean([len(set(p) & set(q)) / k for p, q in zip(top, idt)]))
        rec["route_overlap_chance"] = k / Wr.shape[0]
        used = np.bincount(ids[:n_train].ravel(), minlength=Wr.shape[0])
        r_up, r_gate = [], []
        for e in np.argsort(-used)[: a.experts]:
            for name, acc in (("ffn_up_exps", r_up), ("ffn_gate_exps", r_gate)):
                t = tens[f"blk.{j}.{name}.weight"]
                W = quants.dequantize(np.asarray(t.data[e]), t.tensor_type).astype(np.float32)
                acc.append(r2(Yh @ W.T, Yte @ W.T))
        rec.update({"r2_state": best, "r2_up_proj_median": float(np.median(r_up)),
                    "r2_gate_proj_median": float(np.median(r_gate))})
        out["pairs"].append(rec)
        print(json.dumps(rec), flush=True)
        del X, Y
    a.out.write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
