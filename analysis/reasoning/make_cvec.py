"""Write a llama.cpp control-vector GGUF from a per-layer direction file, for RUNTIME SCREENING only
(the accepted edit is later baked into the weights and verified equivalent).

direction.<l> is added to the residual after layer l (llama.cpp build_cvec), the same point where
llama-qwse-hidden captured the states, so v = alpha * d[l] with d = mean(exec) - mean(refl) shifts the
state from "reflection" towards "execution" by alpha times the mean gap.

  python analysis/reasoning/make_cvec.py --dir analysis/reasoning/reflection_direction_orig.npy \
      --layers 20 --alpha 1.0 --out checkpoints/cvec/refl_l20_a1.gguf
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from gguf import GGUFWriter


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", type=Path, required=True)
    ap.add_argument("--layers", type=int, nargs="+", required=True)
    ap.add_argument("--alpha", type=float, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    d = np.load(args.dir)  # [35, 4096], index = layer
    args.out.parent.mkdir(parents=True, exist_ok=True)
    w = GGUFWriter(str(args.out), "controlvector")
    w.add_string("controlvector.model_hint", "qwen3")
    w.add_uint32("controlvector.layer_count", len(args.layers))
    for l in args.layers:
        assert l >= 1, "llama.cpp never applies a control vector at layer 0"
        w.add_tensor(f"direction.{l}", (args.alpha * d[l]).astype(np.float32))
    w.write_header_to_file()
    w.write_kv_data_to_file()
    w.write_tensors_to_file()
    w.close()
    print("wrote", args.out, {l: float(np.linalg.norm(args.alpha * d[l])) for l in args.layers})


if __name__ == "__main__":
    main()
