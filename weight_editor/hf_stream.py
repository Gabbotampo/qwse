"""Stream individual tensors (or row blocks) of a Hugging Face safetensors checkpoint with HTTP Range
requests, without downloading whole shards. Used for donor transfer (Phase 2, P2-6): disk use stays ~0.

  from weight_editor.hf_stream import HFCheckpoint
  ck = HFCheckpoint("Qwen/Qwen3-8B", revision="b968826d...")
  w = ck.rows("model.layers.10.mlp.down_proj.weight", 0, 512)   # float32 [512, 12288]
"""

from __future__ import annotations

import json
import struct
import time
import urllib.request

import numpy as np

# HF tensor name -> GGUF name (qwen3; no q/k permutation for NeoX RoPE, layouts identical row-major [out, in])
HF2GGUF = {
    "self_attn.q_proj.weight": "attn_q.weight", "self_attn.k_proj.weight": "attn_k.weight",
    "self_attn.v_proj.weight": "attn_v.weight", "self_attn.o_proj.weight": "attn_output.weight",
    "self_attn.q_norm.weight": "attn_q_norm.weight", "self_attn.k_norm.weight": "attn_k_norm.weight",
    "mlp.gate_proj.weight": "ffn_gate.weight", "mlp.up_proj.weight": "ffn_up.weight",
    "mlp.down_proj.weight": "ffn_down.weight", "input_layernorm.weight": "attn_norm.weight",
    "post_attention_layernorm.weight": "ffn_norm.weight",
}
TOP = {"model.embed_tokens.weight": "token_embd.weight", "lm_head.weight": "output.weight",
       "model.norm.weight": "output_norm.weight"}


def gguf_to_hf(name: str) -> str:
    for k, v in TOP.items():
        if name == v:
            return k
    _, l, rest = name.split(".", 2)
    inv = {v: k for k, v in HF2GGUF.items()}
    return f"model.layers.{l}.{inv[rest]}"


class HFCheckpoint:
    def __init__(self, repo: str, revision: str = "main", retries: int = 5):
        self.base = f"https://huggingface.co/{repo}/resolve/{revision}/"
        self.retries = retries
        self.bytes_fetched = 0
        index = json.loads(self._get(self.base + "model.safetensors.index.json"))
        self.meta = {}
        for shard in sorted(set(index["weight_map"].values())):
            n = struct.unpack("<Q", self._get(self.base + shard, 0, 7))[0]
            header = json.loads(self._get(self.base + shard, 8, 8 + n - 1))
            for name, m in header.items():
                if name != "__metadata__":
                    self.meta[name] = {"shard": shard, "dtype": m["dtype"], "shape": m["shape"],
                                       "start": 8 + n + m["data_offsets"][0], "end": 8 + n + m["data_offsets"][1]}

    def _get(self, url: str, start: int | None = None, end: int | None = None) -> bytes:
        for k in range(self.retries):
            try:
                hdr = {"Range": f"bytes={start}-{end}"} if start is not None else {}
                with urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=120) as r:
                    b = r.read()
                if start is not None and len(b) != end - start + 1:
                    raise IOError(f"short read {len(b)} != {end - start + 1}")
                self.bytes_fetched += len(b)
                return b
            except Exception:
                if k == self.retries - 1:
                    raise
                time.sleep(2 * (k + 1))
        raise RuntimeError("unreachable")

    def rows(self, name: str, r0: int = 0, r1: int | None = None) -> np.ndarray:
        m = self.meta[name]
        shape = m["shape"]
        assert m["dtype"] in ("BF16", "F32", "F16"), m["dtype"]
        es = {"BF16": 2, "F16": 2, "F32": 4}[m["dtype"]]
        ncol = int(np.prod(shape[1:])) if len(shape) > 1 else 1
        r1 = shape[0] if r1 is None else r1
        a = m["start"] + r0 * ncol * es
        b = m["start"] + r1 * ncol * es - 1
        raw = self._get(self.base + m["shard"], a, b)
        if m["dtype"] == "BF16":
            x = (np.frombuffer(raw, np.uint16).astype(np.uint32) << 16).view(np.float32)
        elif m["dtype"] == "F16":
            x = np.frombuffer(raw, np.float16).astype(np.float32)
        else:
            x = np.frombuffer(raw, np.float32).copy()
        return x.reshape((r1 - r0,) + tuple(shape[1:])) if len(shape) > 1 else x
