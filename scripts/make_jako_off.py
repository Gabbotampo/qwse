"""Zero (byte-exact) the E4 ja/ko-specific FFN neurons on top of an already PRUNED model.

The base model's layers may have lost neurons in several steps; pass every neurons.json describing a
removal (original neuron ids) so indices are remapped to the pruned FFN. ja/ko neurons that were already
removed are counted and skipped.

  python scripts/make_jako_off.py --base models/experimental/e6_prune5 \
      --removed models/experimental/e5b_remove_dead_thr0.1/neurons.json models/experimental/e6_prune5/neurons.json \
      --name e6c_prune5_jako_off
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
    ap.add_argument("--base", type=Path, required=True)
    ap.add_argument("--removed", type=Path, nargs="*", default=[])
    ap.add_argument("--name", required=True)
    args = ap.parse_args()
    args.base = args.base.resolve()                      # relative_to(ROOT) below needs absolute paths
    args.removed = [f.resolve() for f in args.removed]
    mask = np.load(ROOT / "analysis/languages/ja_ko_specific_mask.npy")
    removed: dict[int, set[int]] = {}
    for f in args.removed:
        for l, ids in json.loads(f.read_text()).items():
            removed.setdefault(int(l), set()).update(int(i) for i in ids)
    ed = GGUFEditor(args.base / "model.gguf")
    n_ff = ed._per_layer(f"{ed.arch}.feed_forward_length")
    sel, skipped = {}, 0
    for l in range(mask.shape[0]):
        kept = np.setdiff1d(np.arange(mask.shape[1]), np.fromiter(removed.get(l, set()), int))
        assert len(kept) == n_ff[l], f"layer {l}: removal lists give {len(kept)} neurons, model has {n_ff[l]}"
        idx = np.where(mask[l])[0]
        present = np.isin(idx, kept)
        skipped += int((~present).sum())
        pos = np.searchsorted(kept, idx[present])
        if len(pos):
            ed.zero_ffn_neurons(l, pos)
            sel[l] = idx[present].tolist()   # original ids, for the viewer overlay
    out = ROOT / "models/experimental" / args.name
    m = ed.write(out / "model.gguf", {
        "experiment": "ja/ko off on pruned base", "base": str(args.base.relative_to(ROOT)),
        "removed_lists": [str(f.relative_to(ROOT)) for f in args.removed],
        "method": "zero (byte-exact) E4 ja/ko-specific FFN neurons, indices remapped to the pruned FFN",
        "n_zeroed": int(sum(len(v) for v in sel.values())), "already_removed": skipped})
    (out / "neurons.json").write_text(json.dumps(sel))
    print(args.name, m["output_sha256"], "zeroed", sum(len(v) for v in sel.values()), "already removed", skipped)


if __name__ == "__main__":
    main()
