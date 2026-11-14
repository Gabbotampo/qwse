"""E5c: combined candidate = E5b-b (weight-dead neurons removed, layers 1-4) + E5 (ja/ko-specific neurons
zeroed, byte-exact). Neuron indices of layers 1-4 are remapped to the pruned FFN (neurons already removed
by E5b-b are skipped).

  python scripts/make_e5c_combined.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from weight_editor.gguf_writer import GGUFEditor  # noqa: E402

BASE = ROOT / "models/experimental/e5b_remove_dead_thr0.1"


def main() -> None:
    removed = {int(k): np.array(v) for k, v in json.loads((BASE / "neurons.json").read_text()).items()}
    mask = np.load(ROOT / "analysis/languages/ja_ko_specific_mask.npy")
    ed = GGUFEditor(BASE / "model.gguf")
    sel, skipped = {}, 0
    for l in range(mask.shape[0]):
        idx = np.where(mask[l])[0]
        if l in removed:
            kept = np.setdiff1d(np.arange(mask.shape[1]), removed[l])
            present = np.isin(idx, kept)
            skipped += int((~present).sum())
            idx = np.searchsorted(kept, idx[present])
        if len(idx):
            ed.zero_ffn_neurons(l, idx)
            sel[l] = idx.tolist()
    out = ROOT / "models/experimental/e5c_e5b_plus_jako_off"
    m = ed.write(out / "model.gguf", {
        "experiment": "E5c", "base": "e5b_remove_dead_thr0.1",
        "method": "E5b-b + zero (byte-exact) the E4 ja/ko-specific FFN neurons, indices remapped to pruned layers",
        "n_zeroed": int(sum(len(v) for v in sel.values())), "already_removed_by_e5b": skipped})
    print("e5c", m["output_sha256"], "zeroed", sum(len(v) for v in sel.values()), "already removed", skipped)


if __name__ == "__main__":
    main()
