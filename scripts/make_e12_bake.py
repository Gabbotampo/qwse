"""E12: bake a residual steering vector into the weights as blk.<L>.ffn_down.bias (exactly what the
llama.cpp control vector adds after layer L). Every other tensor is byte-identical to the source.

  python scripts/make_e12_bake.py --layer 28 --alpha 1.0 [--base models/working/...gguf]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from weight_editor.gguf_writer import GGUFEditor  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--layer", type=int, required=True)
    ap.add_argument("--alpha", type=float, required=True)
    ap.add_argument("--base", type=Path, default=ROOT / "models/working/qwen3-8b-uncensored-Q4_K_M.gguf")
    ap.add_argument("--direction", type=Path, default=ROOT / "analysis/reasoning/reflection_direction_orig.npy")
    ap.add_argument("--name")
    args = ap.parse_args()
    d = np.load(args.direction)[args.layer] * args.alpha
    name = args.name or f"e12_refl_l{args.layer}_a{args.alpha:g}"
    ed = GGUFEditor(args.base)
    ed.add_ffn_down_bias(args.layer, d)
    man = ed.write(ROOT / "models/experimental" / name / "model.gguf",
                   {"experiment": "E12", "base": str(args.base), "layer": args.layer, "alpha": args.alpha,
                    "direction": str(args.direction), "direction_sha": None,
                    "undo": "drop tensor blk.L.ffn_down.bias (all other tensors byte-identical to base)"})
    print(name, man["output_sha256"])


if __name__ == "__main__":
    main()
