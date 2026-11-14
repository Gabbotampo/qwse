"""E5: zero (byte-exact) the FFN neurons found ja/ko-specific by E4 (analysis/languages/ja_ko_specific_mask.npy).
--random-control SEED zeroes the same number of neurons per layer chosen at random (excluding the ja/ko set).

  python scripts/make_e5_lang_ablation.py [--random-control 0]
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
    ap.add_argument("--random-control", type=int, metavar="SEED")
    args = ap.parse_args()
    mask = np.load(ROOT / "analysis/languages/ja_ko_specific_mask.npy")
    ed = GGUFEditor(ROOT / "models/working/qwen3-8b-uncensored-Q4_K_M.gguf")
    sel = {}
    for l in range(mask.shape[0]):
        idx = np.where(mask[l])[0]
        if args.random_control is not None and len(idx):
            pool = np.where(~mask[l])[0]
            idx = np.sort(np.random.default_rng(args.random_control + l).choice(pool, len(idx), replace=False))
        if len(idx):
            ed.zero_ffn_neurons(l, idx)
            sel[l] = idx.tolist()
    name = "e5_zero_jako_specific" + (f"_random{args.random_control}" if args.random_control is not None else "")
    m = ed.write(ROOT / "models/experimental" / name / "model.gguf", {
        "experiment": "E5" + (" random control" if args.random_control is not None else ""),
        "method": ("zero gate+up rows of random FFN neurons, same count per layer as the ja/ko-specific set"
                   if args.random_control is not None else
                   "zero gate+up rows of FFN neurons specific to ja/ko on parallel gettext corpora (E4)"),
        "n_neurons": int(sum(len(v) for v in sel.values())), "per_layer": {l: len(v) for l, v in sel.items()}})
    (ROOT / "models/experimental" / name / "neurons.json").write_text(json.dumps(sel))
    print(name, m["output_sha256"], "neurons:", sum(len(v) for v in sel.values()))


if __name__ == "__main__":
    main()
