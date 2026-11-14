"""Measure how much each residual-touching matrix still "sees" the common ffn_down null direction r.

ratio = ||r^T A|| / mean_k ||q_k^T A|| over 64 random unit directions q_k, with A oriented so that its rows
live in the residual space. ratio ~ 1 means untouched, ratio << 1 means r was projected out.
"""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from weight_editor.gguf_tools import GGUFModel

m = GGUFModel(ROOT / "models/working/qwen3-8b-uncensored-Q4_K_M.gguf")
r = np.load(ROOT / "analysis/tensors/ffn_down_common_null_direction.npy").astype(np.float64)
rng = np.random.default_rng(0)
Q = rng.standard_normal((64, 4096)); Q /= np.linalg.norm(Q, axis=1, keepdims=True)
P = np.vstack([r, Q])
out = {}
def ratio_rows(A):  # A: (4096 residual, k)
    n = np.linalg.norm(P @ A, axis=1); return float(n[0] / n[1:].mean())
for l in range(36):
    for role, resid_rows in (("attn_output", True), ("ffn_down", True), ("attn_q", False), ("attn_k", False), ("attn_v", False), ("ffn_gate", False), ("ffn_up", False)):
        w = m.dequant(f"blk.{l}.{role}.weight").astype(np.float64)
        out[f"blk.{l}.{role}"] = ratio_rows(w if resid_rows else w.T)
for name in ("token_embd.weight", "output.weight"):
    acc = np.zeros(65)
    for _, blk in m.iter_row_blocks(name, 16384):
        acc += ((blk.astype(np.float64) @ P.T) ** 2).sum(0)
    n = np.sqrt(acc); out[name] = float(n[0] / n[1:].mean())
(ROOT / "analysis/tensors/abliteration_projection.json").write_text(json.dumps(out, indent=1))
for role in ("attn_output", "ffn_down", "attn_q", "attn_k", "attn_v", "ffn_gate", "ffn_up"):
    v = [out[f"blk.{l}.{role}"] for l in range(36)]
    print(f"{role:12s} ratio min {min(v):.3f} median {np.median(v):.3f} max {max(v):.3f}")
print("token_embd", round(out["token_embd.weight"], 3), "output", round(out["output.weight"], 3))
