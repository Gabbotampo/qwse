"""E3: combined candidate = E5b-b (weight-dead FFN neurons removed) + drop the N least important layers
according to E2 (results/e2_layer_drop/summary.json, ranking by mean KLD). Layers 0 and the last one are
never dropped. Byte-exact on top of the E5b-b file.

  python scripts/make_e3_combined.py [--n 1]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from weight_editor.gguf_writer import GGUFEditor  # noqa: E402

BASE = ROOT / "models/experimental/e5b_remove_dead_thr0.1/model.gguf"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=1)
    args = ap.parse_args()
    e2 = json.loads((ROOT / "results/e2_layer_drop/summary.json").read_text())
    ranking = [(int(l), k) for l, k in e2["ranking_by_mean_kld"] if int(l) not in (0, 35)]
    drop = sorted(l for l, _ in ranking[: args.n])
    ed = GGUFEditor(BASE)
    ed.drop_layers(drop)
    name = f"e3_e5b_drop{args.n}"
    m = ed.write(ROOT / "models/experimental" / name / "model.gguf", {
        "experiment": "E3", "base": "e5b_remove_dead_thr0.1", "dropped_layers": drop,
        "e2_mean_kld_of_dropped": {l: k for l, k in ranking[: args.n]},
        "method": "E5b-b + byte-exact removal of the least important layers by single-layer KLD (E2)"})
    print(name, "dropped", drop, m["output_sha256"])


if __name__ == "__main__":
    main()
