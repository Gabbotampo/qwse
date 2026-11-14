"""E4: per-neuron activation statistics per corpus (from llama-imatrix), languages vs code.

Input: checkpoints/imatrix/<corpus>.gguf produced by scripts/run_e4_imatrix.sh on the ORIGINAL model.
For ffn_down, imatrix stores in_sum2[i] = sum over tokens of a_i^2, where a = silu(gate) * up is the FFN
activation of neuron i. Energy of neuron i on corpus c:  E_c[l, i] = in_sum2 / count * ||down[:, i]||^2
(mean squared contribution of the neuron to the residual stream).

Outputs (analysis/languages/):
  activation_by_corpus.json   summary numbers used in LANGUAGE_ANALYSIS.md
  activation_by_corpus.npz    E[c, l, i] for every corpus (float32)

Analyses:
  1. Layer-wise similarity of neuron-energy profiles between corpora (cosine of log-energy vectors):
     a proxy for H-L1 (shared representations) - do en/it/zh/ja/ko use the same neurons, layer by layer?
  2. Language-specific neurons on the PARALLEL ui_* corpora (same content in 5 languages):
     p_c = E_c / sum_c E_c over the 5 languages; specific to language L if p_L > 0.8 and E_L is in the
     top 20 % of that layer. Count per layer and per language (H-L2).
  3. Overlap of language-specific neurons with code-important neurons (top 10 % energy on code corpora),
     i.e. what ablating ja/ko-specific neurons would risk for coding (H-L3/H-L4).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from gguf import GGUFReader

ROOT = Path(__file__).resolve().parents[2]
IM = ROOT / "checkpoints" / "imatrix"
OUT = ROOT / "analysis" / "languages"
LANGS = ["ui_en", "ui_it", "ui_zh", "ui_ja", "ui_ko"]
CODE = ["code_python", "code_c", "code_cpp", "code_rust", "code_java", "code_ts", "code_bash"]
N_LAYER, D_FF = 36, 12288


def load_energy(corpus: str, down_norm2: np.ndarray) -> np.ndarray:
    r = GGUFReader(IM / f"{corpus}.gguf")
    T = {t.name: np.asarray(t.data) for t in r.tensors}
    E = np.zeros((N_LAYER, D_FF), np.float32)
    for l in range(N_LAYER):
        s2 = T[f"blk.{l}.ffn_down.weight.in_sum2"].ravel()
        c = float(T[f"blk.{l}.ffn_down.weight.counts"].ravel()[0])
        E[l] = s2 / c * down_norm2[l]
    return E


def main() -> None:
    sc = np.load(ROOT / "analysis/tensors/structure_scores.npz")
    down_norm2 = sc["ffn_down_col_norm"].astype(np.float64) ** 2
    corpora = sorted(p.stem for p in IM.glob("*.gguf"))
    E = {c: load_energy(c, down_norm2) for c in corpora}
    np.savez_compressed(OUT / "activation_by_corpus.npz", **E)
    res: dict = {"corpora": corpora}

    # 1. layer-wise cosine similarity of log-energy profiles
    def logp(x):
        return np.log10(x + 1e-12)
    pairs = [("ui_en", "ui_it"), ("ui_en", "ui_zh"), ("ui_en", "ui_ja"), ("ui_en", "ui_ko"), ("ui_zh", "ui_ja"),
             ("ui_ja", "ui_ko"), ("ui_en", "code_python"), ("docs_en", "docs_it"), ("docs_en", "code_c")]
    sim = {}
    for a, b in pairs:
        if a in E and b in E:
            va, vb = logp(E[a]), logp(E[b])
            va = va - va.mean(1, keepdims=True)
            vb = vb - vb.mean(1, keepdims=True)
            sim[f"{a}~{b}"] = [round(float((va[l] @ vb[l]) / (np.linalg.norm(va[l]) * np.linalg.norm(vb[l]))), 4)
                               for l in range(N_LAYER)]
    res["layer_similarity"] = sim
    # centred version: subtract the mean log-energy over ALL corpora, so only corpus-specific deviations
    # are compared (raw log-energy cosine is dominated by each neuron's general magnitude and sits near 1)
    mean_log = np.mean([logp(E[c]) for c in corpora], axis=0)
    simc = {}
    for a, b in pairs:
        if a in E and b in E:
            va, vb = logp(E[a]) - mean_log, logp(E[b]) - mean_log
            simc[f"{a}~{b}"] = [round(float((va[l] @ vb[l]) / (np.linalg.norm(va[l]) * np.linalg.norm(vb[l]) + 1e-12)), 4)
                                for l in range(N_LAYER)]
    res["layer_similarity_centred"] = simc

    # 2. language-specific neurons on parallel corpora
    if all(c in E for c in LANGS):
        stack = np.stack([E[c] / E[c].sum(1, keepdims=True) for c in LANGS])  # normalise per layer and corpus
        p = stack / (stack.sum(0, keepdims=True) + 1e-30)
        spec = {}
        masks = {}
        for k, c in enumerate(LANGS):
            hot = stack[k] >= np.quantile(stack[k], 0.8, axis=1, keepdims=True)
            m = (p[k] > 0.8) & hot
            masks[c] = m
            spec[c] = {"total": int(m.sum()), "per_layer": m.sum(1).astype(int).tolist()}
        res["language_specific"] = spec
        # 3. overlap with code-important neurons
        if all(c in E for c in CODE):
            code = sum(E[c] / E[c].sum(1, keepdims=True) for c in CODE)
            code_top = code >= np.quantile(code, 0.9, axis=1, keepdims=True)
            res["overlap_with_code_top10"] = {c: {"n": int(masks[c].sum()),
                                                   "also_code_important": int((masks[c] & code_top).sum())}
                                              for c in LANGS}
            # energy share that ja/ko-specific neurons carry on code corpora
            jk = masks["ui_ja"] | masks["ui_ko"]
            res["ja_ko_specific_share_of_code_energy"] = {
                c: float((E[c] * jk).sum() / E[c].sum()) for c in CODE}
            np.save(OUT / "ja_ko_specific_mask.npy", jk)
    (OUT / "activation_by_corpus.json").write_text(json.dumps(res, indent=1))
    for k in ("language_specific",):
        for c, v in res.get(k, {}).items():
            print(c, "specific neurons:", v["total"])
    print(json.dumps(res.get("overlap_with_code_top10"), indent=None))
    print(json.dumps(res.get("ja_ko_specific_share_of_code_energy"), indent=None))
    for k, v in simc.items():
        print(f"centred {k:24s} " + " ".join(f"{x:+.2f}" for x in v[::3]))


if __name__ == "__main__":
    sys.exit(main())
