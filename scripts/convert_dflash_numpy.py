"""Convert the z-lab Qwen3-8B DFlash draft (safetensors, BF16) to a GGUF for llama.cpp's draft-dflash, with numpy only.

Credit: the tensor mapping and metadata follow the DFlash support of llama.cpp's convert_hf_to_gguf.py
(MIT, github.com/ggml-org/llama.cpp); DFlash is by Chen, Liang and Liu, arXiv:2602.06036.

Why not convert_hf_to_gguf.py: it imports torch, which the project does not install. This script reproduces what
tools/llama.cpp-p3/conversion/qwen.py (DFlashModel) writes for a plain DFlash checkpoint (no conv / selector /
LiLiCorr heads, no mask_embedding.pt):
  - arch "dflash", Qwen3 hyper-parameters, {arch}.block_size, {arch}.target_layers = target_layer_ids + 1,
    tokenizer.ggml.mask_token_id;
  - tokenizer metadata of the TARGET (copied from our E16 GGUF: same Qwen3 vocabulary);
  - tensors fc, enc.output_norm (hidden_norm), output_norm (norm) and the 5 Qwen3 layers; no token_embd / output:
    llama.cpp then shares the target's embeddings and LM head.
Tensors are copied bit-exact as BF16 (norms as F32). No code from the model repository is executed.

  python scripts/convert_dflash_numpy.py --src <dir with model.safetensors + config.json> --out models/drafts/x.gguf
"""
from __future__ import annotations

import argparse
import json
import struct
from pathlib import Path

import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/llama.cpp-p3/gguf-py"))   # gguf-py of the same llama.cpp (knows arch dflash)
from gguf import GGMLQuantizationType as Q, GGUFReader, GGUFValueType, GGUFWriter  # noqa: E402

TARGET = ROOT / "models/experimental/e16_nemotron_lam0.15/model.gguf"

LAYER_MAP = {
    "input_layernorm.weight": "attn_norm.weight", "post_attention_layernorm.weight": "ffn_norm.weight",
    "self_attn.q_proj.weight": "attn_q.weight", "self_attn.k_proj.weight": "attn_k.weight",
    "self_attn.v_proj.weight": "attn_v.weight", "self_attn.o_proj.weight": "attn_output.weight",
    "self_attn.q_norm.weight": "attn_q_norm.weight", "self_attn.k_norm.weight": "attn_k_norm.weight",
    "mlp.gate_proj.weight": "ffn_gate.weight", "mlp.up_proj.weight": "ffn_up.weight",
    "mlp.down_proj.weight": "ffn_down.weight",
}
TOP_MAP = {"fc.weight": "fc.weight", "hidden_norm.weight": "enc.output_norm.weight", "norm.weight": "output_norm.weight"}


def gguf_name(hf: str) -> str:
    if hf in TOP_MAP:
        return TOP_MAP[hf]
    _, i, rest = hf.split(".", 2)
    return f"blk.{i}.{LAYER_MAP[rest]}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--target", type=Path, default=TARGET, help="GGUF whose tokenizer metadata is copied")
    args = ap.parse_args()
    cfg = json.loads((args.src / "config.json").read_text())
    dcfg = cfg["dflash_config"]
    st = args.src / "model.safetensors"
    with open(st, "rb") as f:
        n = struct.unpack("<Q", f.read(8))[0]
        header = json.loads(f.read(n))
    base = 8 + n
    mm = np.memmap(st, dtype=np.uint8, mode="r")

    w = GGUFWriter(str(args.out), "dflash")
    w.add_name("Qwen3-8B-DFlash-b16 (z-lab, MIT)")
    w.add_context_length(cfg["max_position_embeddings"])
    w.add_embedding_length(cfg["hidden_size"])
    w.add_block_count(cfg["num_hidden_layers"])
    w.add_feed_forward_length(cfg["intermediate_size"])
    w.add_head_count(cfg["num_attention_heads"])
    w.add_head_count_kv(cfg["num_key_value_heads"])
    w.add_key_length(cfg["head_dim"])
    w.add_value_length(cfg["head_dim"])
    w.add_rope_freq_base(cfg["rope_theta"])
    w.add_layer_norm_rms_eps(cfg["rms_norm_eps"])
    w.add_block_size(cfg.get("block_size", 16))
    w.add_target_layers([i + 1 for i in dcfg["target_layer_ids"]])
    w.add_file_type(32)  # MOSTLY_BF16
    tgt = GGUFReader(args.target, "r")
    for key, fld in tgt.fields.items():
        if key.startswith("tokenizer."):
            vt = GGUFValueType(fld.types[0])
            sub = GGUFValueType(fld.types[-1]) if vt == GGUFValueType.ARRAY else None
            w.add_key_value(key, fld.contents(), vt, sub_type=sub)
    w.add_mask_token_id(dcfg["mask_token_id"])

    plan = []
    for hf, m in sorted(header.items()):
        if hf == "__metadata__":
            continue
        assert m["dtype"] == "BF16", (hf, m["dtype"])
        name = gguf_name(hf)
        shape = m["shape"]
        raw = mm[base + m["data_offsets"][0]: base + m["data_offsets"][1]].view(np.uint16).reshape(shape)
        if len(shape) == 1:   # norms in F32, like the official converter
            data = (raw.astype(np.uint32) << 16).view(np.float32)
            w.add_tensor(name, np.ascontiguousarray(data))
        else:
            w.add_tensor(name, np.ascontiguousarray(raw), raw_shape=shape, raw_dtype=Q.BF16)
        plan.append((hf, name, shape))
    w.write_header_to_file()
    w.write_kv_data_to_file()
    w.write_tensors_to_file()
    w.close()
    for hf, name, shape in plan:
        print(f"{hf:45s} -> {name:28s} {shape}")
    print("wrote", args.out, args.out.stat().st_size)


if __name__ == "__main__":
    main()
