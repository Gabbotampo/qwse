"""E5b-a: byte-exact ablation (zeroing) of the weight-dead FFN neurons of layers 1-4.

Neurons with ||gate||*||up||*||down|| < THR x global median (phase-1 structure_scores.npz). Zeroing keeps
tensor sizes, so this measures only the functional effect (KL divergence), not speed.

  python scripts/make_e5b_ablation.py [--thr 0.1]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from weight_editor.gguf_writer import GGUFEditor  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--thr", type=float, default=0.1)
    ap.add_argument("--random-control", type=int, metavar="SEED",
                    help="control: zero the SAME number of neurons per layer, chosen uniformly at random")
    args = ap.parse_args()
    nn = np.load(ROOT / "analysis/tensors/structure_scores.npz")["ffn_neuron_norm"]
    gm = float(np.median(nn))
    ed = GGUFEditor(ROOT / "models/working/qwen3-8b-uncensored-Q4_K_M.gguf")
    sel = {}
    for l in range(nn.shape[0]):
        idx = np.where(nn[l] < args.thr * gm)[0]
        if len(idx) and args.random_control is not None:
            idx = np.sort(np.random.default_rng(args.random_control + l).choice(nn.shape[1], len(idx), replace=False))
        if len(idx):
            ed.zero_ffn_neurons(l, idx)
            sel[l] = idx.tolist()
    name = f"e5b_zero_dead_thr{args.thr:g}" + (f"_random{args.random_control}" if args.random_control is not None else "")
    m = ed.write(ROOT / "models/experimental" / name / "model.gguf", {
        "experiment": "E5b-a" + (" random control" if args.random_control is not None else ""),
        "method": ("zero gate+up rows of RANDOM FFN neurons (same count per layer as weight-dead set)"
                   if args.random_control is not None else "zero gate+up rows (block scales) of weight-dead FFN neurons"),
        "threshold_x_global_median": args.thr, "n_neurons": int(sum(len(v) for v in sel.values())),
        "per_layer": {l: len(v) for l, v in sel.items()}})
    (ROOT / "models/experimental" / name / "neurons.json").write_text(json.dumps(sel))
    print(name, m["output_sha256"], {l: len(v) for l, v in sel.items()})


if __name__ == "__main__":
    main()
