"""Per-tensor and per-structure weight statistics (read-only, one tensor in RAM at a time).

Outputs:
  analysis/tensors/tensor_stats.json   global stats for each 2-D tensor
  analysis/tensors/structure_scores.npz per-layer vectors used by future pruning experiments:
      ffn_neuron_norm[l, i]   ||gate_i|| * ||up_i|| * ||down_:,i||  (weight-only FFN neuron magnitude)
      ffn_down_col_norm[l, i] ||down_:,i||
      head_q_norm[l, h]       Frobenius norm of the 128 q rows of head h
      head_o_norm[l, h]       Frobenius norm of the 128 attn_output columns of head h
      kv_k_norm[l, g], kv_v_norm[l, g]  per KV group (8 groups of 4 q heads)
      layer_resid_write[l]    ||attn_output||_F, ||ffn_down||_F  (how much each block writes to the residual)
  Norm-layer gains (attn_norm, ffn_norm, q_norm, k_norm, output_norm) are stored too.

These are *weight-only* heuristics. Real importance needs activations (phase 2 calibration).
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from weight_editor.gguf_tools import GGUFModel  # noqa: E402

HEAD_DIM = 128


def global_stats(w: np.ndarray) -> dict:
    a = np.abs(w)
    flat = w.ravel()
    sd = float(flat.std())
    mean = float(flat.mean())
    kurt = float(((flat - mean) ** 4).mean() / (sd ** 4)) if sd > 0 else 0.0
    rn = np.linalg.norm(w, axis=1)
    cn = np.linalg.norm(w, axis=0)
    return {"mean": mean, "std": sd, "absmax": float(a.max()), "kurtosis": kurt,
            "frac_abs_lt_1e-3": float((a < 1e-3).mean()), "frac_exact_zero": float((flat == 0).mean()),
            "outlier_frac_gt_6sd": float((a > 6 * sd).mean()),
            "row_norm": [float(rn.min()), float(np.median(rn)), float(rn.max())],
            "col_norm": [float(cn.min()), float(np.median(cn)), float(cn.max())],
            "fro": float(np.linalg.norm(rn))}


def main(path: str) -> None:
    m = GGUFModel(path)
    n_layers = int(m.meta("qwen3.block_count"))
    n_head = int(m.meta("qwen3.attention.head_count"))
    n_kv = int(m.meta("qwen3.attention.head_count_kv"))
    d_ff = int(m.meta("qwen3.feed_forward_length"))
    stats: dict[str, dict] = {}
    sc = {k: np.zeros(s, np.float32) for k, s in {
        "ffn_neuron_norm": (n_layers, d_ff), "ffn_down_col_norm": (n_layers, d_ff),
        "ffn_gate_row_norm": (n_layers, d_ff), "ffn_up_row_norm": (n_layers, d_ff),
        "head_q_norm": (n_layers, n_head), "head_o_norm": (n_layers, n_head),
        "kv_k_norm": (n_layers, n_kv), "kv_v_norm": (n_layers, n_kv),
        "layer_attn_out_fro": (n_layers,), "layer_ffn_down_fro": (n_layers,)}.items()}
    gains = {}
    t0 = time.time()
    for info in m.infos():
        if len(info.shape) == 1:
            gains[info.name] = m.dequant(info.name).astype(np.float32)
            continue
        if info.name in ("token_embd.weight", "output.weight"):
            # 151936 x 4096: stream in row blocks, keep only row norms + running moments
            norms = []
            s1 = s2 = 0.0
            amax = 0.0
            for _, blk in m.iter_row_blocks(info.name, 16384):
                norms.append(np.linalg.norm(blk, axis=1))
                s1 += float(blk.sum()); s2 += float((blk.astype(np.float64) ** 2).sum())
                amax = max(amax, float(np.abs(blk).max()))
            rn = np.concatenate(norms)
            cnt = info.n_elements
            stats[info.name] = {"qtype": info.qtype, "shape": info.shape, "mean": s1 / cnt,
                                "std": float(np.sqrt(s2 / cnt - (s1 / cnt) ** 2)), "absmax": amax,
                                "row_norm": [float(rn.min()), float(np.median(rn)), float(rn.max())]}
            np.save(ROOT / "analysis" / "tensors" / f"{info.name.split('.')[0]}_row_norms.npy", rn.astype(np.float32))
            print(f"{info.name} done {time.time() - t0:.0f}s", flush=True)
            continue
        w = m.dequant(info.name)
        stats[info.name] = {"qtype": info.qtype, "shape": info.shape, **global_stats(w)}
        l, role = info.layer, info.role
        if role == "ffn_gate.weight":
            sc["ffn_gate_row_norm"][l] = np.linalg.norm(w, axis=1)
        elif role == "ffn_up.weight":
            sc["ffn_up_row_norm"][l] = np.linalg.norm(w, axis=1)
        elif role == "ffn_down.weight":
            sc["ffn_down_col_norm"][l] = np.linalg.norm(w, axis=0)
            sc["layer_ffn_down_fro"][l] = stats[info.name]["fro"]
        elif role == "attn_q.weight":
            sc["head_q_norm"][l] = np.linalg.norm(w.reshape(n_head, HEAD_DIM, -1), axis=(1, 2))
        elif role == "attn_output.weight":
            sc["head_o_norm"][l] = np.linalg.norm(w.reshape(w.shape[0], n_head, HEAD_DIM), axis=(0, 2))
            sc["layer_attn_out_fro"][l] = stats[info.name]["fro"]
        elif role == "attn_k.weight":
            sc["kv_k_norm"][l] = np.linalg.norm(w.reshape(n_kv, HEAD_DIM, -1), axis=(1, 2))
        elif role == "attn_v.weight":
            sc["kv_v_norm"][l] = np.linalg.norm(w.reshape(n_kv, HEAD_DIM, -1), axis=(1, 2))
        del w
        if info.role == "ffn_up.weight":
            print(f"layer {l} done {time.time() - t0:.0f}s", flush=True)
    sc["ffn_neuron_norm"] = sc["ffn_gate_row_norm"] * sc["ffn_up_row_norm"] * sc["ffn_down_col_norm"]
    out = ROOT / "analysis" / "tensors"
    np.savez_compressed(out / "structure_scores.npz", **sc)
    np.savez_compressed(out / "norm_gains.npz", **gains)
    (out / "tensor_stats.json").write_text(json.dumps(stats, indent=1))
    print("saved in", time.time() - t0, "s")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "models/original/qwen3-8b-uncensored-Q4_K_M.gguf"))
