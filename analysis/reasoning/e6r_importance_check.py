"""E6r step 0: does the E6 pruning (importance from code/en/it imatrix) remove neurons that matter for the
model's own REASONING text? Uses the reasoning imatrix of the original on the DEV traces
(checkpoints/imatrix_reason/orig.gguf; disjoint from every benchmark).
Per layer: share of FFN input energy (sum of activation^2) carried by the neurons E6 5 % removed, under
(a) the code corpora (what E6 optimised) and (b) the reasoning traces; and overlap between the E6 set and
the lowest-energy set under reasoning.  ->  analysis/reasoning/e6r_importance_check.json
"""
import json
from pathlib import Path

import numpy as np
from gguf import GGUFReader

ROOT = Path(__file__).resolve().parents[2]
CODE = ["code_python", "code_c", "code_cpp", "code_rust", "code_java", "code_ts", "code_bash"]


def reasoning_energy() -> np.ndarray:
    r = GGUFReader(ROOT / "checkpoints/imatrix_reason/orig.gguf", "r")
    t = {x.name: np.asarray(x.data) for x in r.tensors}
    return np.stack([t[f"blk.{l}.ffn_down.weight.in_sum2"] / t[f"blk.{l}.ffn_down.weight.counts"][0] for l in range(36)])


def main() -> None:
    E = np.load(ROOT / "analysis/languages/activation_by_corpus.npz")
    code = sum(E[c] / E[c].sum(1, keepdims=True) for c in CODE) / len(CODE)
    reas = reasoning_energy()
    reas = reas / reas.sum(1, keepdims=True)
    e5b = {int(k): set(v) for k, v in json.loads((ROOT / "models/experimental/e5b_remove_dead_thr0.1/neurons.json").read_text()).items()}
    e6 = {int(k): np.array(v) for k, v in json.loads((ROOT / "models/experimental/e6_prune5/neurons.json").read_text()).items()}
    rows, tot_c, tot_r = {}, [], []
    for l, idx in sorted(e6.items()):
        alive = np.array([i for i in range(12288) if i not in e5b.get(l, set())])
        k = len(idx)
        low_r = set(alive[np.argsort(reas[l][alive])[:k]].tolist())
        sc, sr = float(code[l][idx].sum()), float(reas[l][idx].sum())
        rows[l] = {"n": k, "share_code": round(sc, 5), "share_reason": round(sr, 5), "ratio": round(sr / sc, 2),
                   "overlap_with_low_reason": round(len(low_r & set(idx.tolist())) / k, 3),
                   "share_reason_if_low_reason": round(float(reas[l][list(low_r)].sum()), 5)}
        tot_c.append(sc); tot_r.append(sr)
    out = {"layers": rows, "mean_share_code": float(np.mean(tot_c)), "mean_share_reason": float(np.mean(tot_r)),
           "corr_code_vs_reason_energy_per_layer": {l: round(float(np.corrcoef(code[l], reas[l])[0, 1]), 3) for l in range(36)}}
    (ROOT / "analysis/reasoning/e6r_importance_check.json").write_text(json.dumps(out, indent=1))
    for l, v in rows.items():
        print(l, v)
    print("mean share code %.4f reason %.4f" % (out["mean_share_code"], out["mean_share_reason"]))


if __name__ == "__main__":
    main()
