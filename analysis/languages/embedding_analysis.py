"""Role of the embeddings by script (Phase 1, section 5 "Il ruolo degli embedding"). Read-only, memory-light.

For the input table (token_embd, Q4_K) and the output head (output, Q6_K):
  * row-norm statistics per token class (classes from tokenizer_analysis.py);
  * centroid geometry: cosine between class centroids, mean within-class cosine;
  * separability: nearest-centroid classification accuracy on held-out rows (how distinct each script is
    in embedding space - a proxy for how cleanly vocabulary-level removal can target one script);
  * projection of every class on the ja/ko-vs-rest centroid direction.

  python analysis/languages/embedding_analysis.py  ->  analysis/languages/embedding_analysis.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from gguf import GGMLQuantizationType as Q
from gguf.quants import dequantize

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from weight_editor.gguf_tools import GGUFModel  # noqa: E402

CLASSES = ["latin_ascii", "latin_ext", "symbol_code", "han", "kana", "hangul", "cyrillic", "arabic", "thai", "hebrew"]
PER_CLASS = 1500


def rows(m: GGUFModel, name: str, idx: np.ndarray) -> np.ndarray:
    t = m.raw(name)
    q = np.ascontiguousarray(np.asarray(t.data)[idx])
    return dequantize(q, Q(t.tensor_type)).reshape(len(idx), -1).astype(np.float32)


def main() -> None:
    m = GGUFModel(ROOT / "models/working/qwen3-8b-uncensored-Q4_K_M.gguf")
    ids = json.loads((ROOT / "analysis/languages/token_ids_by_class.json").read_text())
    rng = np.random.default_rng(0)
    sample = {c: np.sort(rng.choice(ids[c], min(PER_CLASS, len(ids[c])), replace=False)) for c in CLASSES}
    out = {"per_class": PER_CLASS, "tables": {}}
    for table in ("token_embd.weight", "output.weight"):
        norms = np.load(ROOT / "analysis/tensors" / f"{table.split('.')[0]}_row_norms.npy")
        X = {c: rows(m, table, sample[c]) for c in CLASSES}
        cent = {c: X[c].mean(0) for c in CLASSES}
        unit = {c: cent[c] / np.linalg.norm(cent[c]) for c in CLASSES}
        res = {"row_norm": {c: {"median": float(np.median(norms[ids[c]])), "p10": float(np.percentile(norms[ids[c]], 10)),
                                "p90": float(np.percentile(norms[ids[c]], 90))} for c in CLASSES},
               "centroid_cos": {a: {b: round(float(unit[a] @ unit[b]), 3) for b in CLASSES} for a in CLASSES},
               "within_class_mean_cos": {}}
        for c in CLASSES:
            Z = X[c] / np.linalg.norm(X[c], axis=1, keepdims=True)
            k = min(400, len(Z))
            G = Z[:k] @ Z[:k].T
            res["within_class_mean_cos"][c] = round(float((G.sum() - k) / (k * k - k)), 4)
        # nearest-centroid accuracy: centroids from the first half, test on the second half
        half = {c: len(X[c]) // 2 for c in CLASSES}
        C = np.stack([X[c][:half[c]].mean(0) for c in CLASSES])
        C /= np.linalg.norm(C, axis=1, keepdims=True)
        acc = {}
        for i, c in enumerate(CLASSES):
            T = X[c][half[c]:]
            T = T / np.linalg.norm(T, axis=1, keepdims=True)
            acc[c] = round(float((np.argmax(T @ C.T, 1) == i).mean()), 3)
        res["nearest_centroid_accuracy"] = acc
        # ja/ko direction: centroid(kana+hangul) - centroid(all other classes)
        jk = np.concatenate([X["kana"], X["hangul"]]).mean(0)
        rest = np.concatenate([X[c] for c in CLASSES if c not in ("kana", "hangul")]).mean(0)
        d = (jk - rest) / np.linalg.norm(jk - rest)
        res["projection_on_jako_direction"] = {c: round(float((X[c] @ d).mean()), 4) for c in CLASSES}
        out["tables"][table] = res
        print(table, "accuracy", acc)
        print("  cos(han,kana)", res["centroid_cos"]["han"]["kana"], "cos(kana,hangul)", res["centroid_cos"]["kana"]["hangul"],
              "cos(latin_ascii,latin_ext)", res["centroid_cos"]["latin_ascii"]["latin_ext"],
              "cos(latin_ascii,han)", res["centroid_cos"]["latin_ascii"]["han"])
        print("  median row norm", {c: round(v["median"], 3) for c, v in res["row_norm"].items()})
    (ROOT / "analysis/languages/embedding_analysis.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
