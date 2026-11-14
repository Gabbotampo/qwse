"""Reference Qwen3 forward pass in numpy, layer-streamed from the memory-mapped GGUF.

Purpose: measurement, not inference speed. It gives full access to internal activations (hooks) and
teacher-forced log-likelihoods, which llama-server does not expose. Weights are dequantized one layer at a
time (optionally cached as fp16 .npy files on disk, ~16 GiB for the whole model) so peak RAM stays at
~one layer in fp32 (~0.75 GiB) plus activations.

Architecture (from GGUF metadata, qwen3): RMSNorm pre-norm, GQA 32 q heads / 8 kv heads of dim 128,
per-head RMSNorm on q and k (QK-norm), NeoX-style RoPE (theta 1e6), SwiGLU FFN 4096 -> 12288 -> 4096,
untied output head. The HF->GGUF converter does not permute q/k for qwen3, so rows are in HF order.

Must be validated against llama-server before use (see tests/validate_reference_forward.py).
"""

from __future__ import annotations

from pathlib import Path
from typing import Callable

import numpy as np

from weight_editor.gguf_tools import GGUFModel

Hook = Callable[[int, str, np.ndarray], None]  # (layer, point, activation) -> None


def rmsnorm(x: np.ndarray, g: np.ndarray, eps: float) -> np.ndarray:
    return x / np.sqrt((x * x).mean(-1, keepdims=True) + eps) * g


def silu(x: np.ndarray) -> np.ndarray:
    return x / (1.0 + np.exp(-x))


class Qwen3Reference:
    def __init__(self, path: str | Path, cache_dir: str | Path | None = None):
        self.m = GGUFModel(path)
        g = self.m.meta
        self.n_layer = int(g("qwen3.block_count"))
        self.n_head = int(g("qwen3.attention.head_count"))
        self.n_kv = int(g("qwen3.attention.head_count_kv"))
        self.hd = int(g("qwen3.attention.key_length"))
        self.eps = float(g("qwen3.attention.layer_norm_rms_epsilon"))
        self.theta = float(g("qwen3.rope.freq_base"))
        self.cache_dir = Path(cache_dir) if cache_dir else None
        self.ablate: dict[tuple[int, str], np.ndarray] = {}  # (layer, point) -> boolean mask of units to zero

    # ------------------------------------------------------------- weights
    def w(self, name: str) -> np.ndarray:
        if self.cache_dir is None:
            return self.m.dequant(name)
        f = self.cache_dir / f"{name}.npy"
        if not f.exists():
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            np.save(f, self.m.dequant(name).astype(np.float16))
        return np.load(f, mmap_mode="r").astype(np.float32)

    def layer_weights(self, l: int) -> dict[str, np.ndarray]:
        names = ["attn_norm", "attn_q", "attn_k", "attn_v", "attn_q_norm", "attn_k_norm", "attn_output",
                 "ffn_norm", "ffn_gate", "ffn_up", "ffn_down"]
        return {n: self.w(f"blk.{l}.{n}.weight") for n in names}

    # ------------------------------------------------------------- rope
    def rope(self, x: np.ndarray, pos: np.ndarray) -> np.ndarray:
        half = self.hd // 2
        inv = self.theta ** (-np.arange(0, half, dtype=np.float64) / half)
        ang = pos[:, None].astype(np.float64) * inv[None, :]
        cos, sin = np.cos(ang).astype(np.float32)[:, None, :], np.sin(ang).astype(np.float32)[:, None, :]
        x1, x2 = x[..., :half], x[..., half:]
        return np.concatenate([x1 * cos - x2 * sin, x2 * cos + x1 * sin], axis=-1)

    # ------------------------------------------------------------- forward
    def embed(self, tokens: np.ndarray) -> np.ndarray:
        rows = np.unique(tokens)
        emb = np.zeros((tokens.size, 4096), np.float32)
        for r in rows:  # dequantize only the needed rows of the 151936 x 4096 table
            emb[tokens == r] = self.m.dequant("token_embd.weight", slice(int(r), int(r) + 1))[0]
        return emb

    def block(self, l: int, x: np.ndarray, W: dict, hook: Hook | None) -> np.ndarray:
        T = x.shape[0]
        h = rmsnorm(x, W["attn_norm"], self.eps)
        q = (h @ W["attn_q"].T).reshape(T, self.n_head, self.hd)
        k = (h @ W["attn_k"].T).reshape(T, self.n_kv, self.hd)
        v = (h @ W["attn_v"].T).reshape(T, self.n_kv, self.hd)
        q = rmsnorm(q, W["attn_q_norm"], self.eps)
        k = rmsnorm(k, W["attn_k_norm"], self.eps)
        pos = np.arange(T)
        q, k = self.rope(q, pos), self.rope(k, pos)
        rep = self.n_head // self.n_kv
        k = np.repeat(k, rep, axis=1)
        v = np.repeat(v, rep, axis=1)
        att = np.einsum("thd,shd->hts", q, k) / np.sqrt(self.hd)
        att += np.triu(np.full((T, T), -np.inf, np.float32), 1)[None]
        att -= att.max(-1, keepdims=True)
        np.exp(att, out=att)
        att /= att.sum(-1, keepdims=True)
        heads = np.einsum("hts,shd->thd", att, v)  # (T, H, hd)
        if (l, "heads") in self.ablate:
            heads[:, self.ablate[(l, "heads")], :] = 0
        if hook:
            hook(l, "heads", heads)
        o = heads.reshape(T, -1) @ W["attn_output"].T
        if hook:
            hook(l, "attn_out", o)
        x_mid = x + o
        h2 = rmsnorm(x_mid, W["ffn_norm"], self.eps)
        a = silu(h2 @ W["ffn_gate"].T) * (h2 @ W["ffn_up"].T)  # (T, 12288)
        if (l, "ffn_act") in self.ablate:
            a[:, self.ablate[(l, "ffn_act")]] = 0
        if hook:
            hook(l, "ffn_in", h2)
            hook(l, "ffn_act", a)
        f = a @ W["ffn_down"].T
        out = x_mid + f
        if hook:
            hook(l, "resid_in", x)
            hook(l, "resid_out", out)
        return out

    def forward_hidden(self, tokens: np.ndarray, hook: Hook | None = None, layers: range | None = None) -> np.ndarray:
        x = self.embed(np.asarray(tokens))
        for l in layers if layers is not None else range(self.n_layer):
            x = self.block(l, x, self.layer_weights(l), hook)
        return rmsnorm(x, self.w("output_norm.weight"), self.eps)

    def logits(self, hidden: np.ndarray, block_rows: int = 16384) -> np.ndarray:
        out = np.empty((hidden.shape[0], int(self.m.raw("output.weight").shape[-1])), np.float32)
        for start, blk in self.m.iter_row_blocks("output.weight", block_rows):
            out[:, start:start + blk.shape[0]] = hidden @ blk.T
        return out

    def nll(self, tokens: np.ndarray, hook: Hook | None = None) -> np.ndarray:
        """Teacher-forced negative log-likelihood of tokens[1:] (natural log, per token)."""
        tokens = np.asarray(tokens)
        lg = self.logits(self.forward_hidden(tokens[:-1], hook))
        lg -= lg.max(-1, keepdims=True)
        lse = np.log(np.exp(lg).sum(-1))
        return lse - lg[np.arange(len(tokens) - 1), tokens[1:]]
