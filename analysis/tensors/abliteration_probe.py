"""Look for the fingerprint of abliteration without a reference model.

Abliteration (Arditi et al. 2024, "Refusal in LLMs is mediated by a single direction") orthogonalises
the matrices that WRITE to the residual stream against a refusal direction r (unit, d_model=4096):
    W_out' = (I - r r^T) W_out      for attn_output and ffn_down (rows = residual dims)
    E'     = E (I - r r^T)          for token_embd (columns = residual dims)
so r^T W_out' = 0 and E' r = 0: r becomes an (almost) exact null direction, blurred only by Q4_K/Q6_K
re-quantisation noise. Matrices that only READ the residual (q, k, v, gate, up) are untouched.

Test: for every residual-writing matrix compute the eigen-decomposition of G = W W^T (4096 x 4096),
take the smallest eigenvalue (relative to the median one) and its eigenvector u_min. Then:
  * abnormally small relative sigma_min only in writers, not in readers (control: attn_q^T, ffn_gate^T,
    i.e. their column space, which lives in the residual too);
  * u_min directions that agree across layers and with the embedding null direction;
would together indicate abliteration and identify which layers were edited.
Also saves the full singular spectra (useful later for low-rank studies).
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

OUT = ROOT / "analysis" / "tensors"


def residual_gram(m: GGUFModel, name: str, residual_axis: int) -> np.ndarray:
    """Gram matrix over the residual axis: G = A A^T with A = W (rows=residual) or W^T."""
    if name in ("token_embd.weight", "output.weight"):
        g = np.zeros((4096, 4096), np.float64)
        for _, blk in m.iter_row_blocks(name, 8192):
            b = blk.astype(np.float64)
            g += b.T @ b
        return g
    w = m.dequant(name).astype(np.float64)
    return w @ w.T if residual_axis == 0 else w.T @ w


def analyse(g: np.ndarray, k: int = 4) -> tuple[dict, np.ndarray, np.ndarray]:
    ev, vec = np.linalg.eigh(g)
    ev = np.clip(ev, 0, None)
    sv = np.sqrt(ev)  # singular values, ascending
    med = float(np.median(sv))
    return ({"sigma_min_rel": float(sv[0] / med), "sigma_2_rel": float(sv[1] / med),
             "gap_1_2": float(sv[1] / max(sv[0], 1e-12)), "sigma_max_rel": float(sv[-1] / med),
             "energy_top1pct": float((ev[::-1][: len(ev) // 100]).sum() / ev.sum())},
            vec[:, :k].T.copy(), sv[::-1].astype(np.float32))


def main(path: str) -> None:
    m = GGUFModel(path)
    n_layers = int(m.meta("qwen3.block_count"))
    jobs = [("token_embd.weight", 1, "embed")]
    for l in range(n_layers):
        jobs += [(f"blk.{l}.attn_output.weight", 0, "writer"), (f"blk.{l}.ffn_down.weight", 0, "writer"),
                 (f"blk.{l}.attn_q.weight", 1, "reader"), (f"blk.{l}.ffn_gate.weight", 1, "reader")]
    jobs.append(("output.weight", 1, "reader"))
    res, dirs, spectra = {}, {}, {}
    t0 = time.time()
    for name, axis, kind in jobs:
        s, v, sv = analyse(residual_gram(m, name, axis))
        res[name] = {"kind": kind, **s}
        dirs[name] = v
        spectra[name] = sv
        print(f"{name:28s} {kind:6s} smin_rel={s['sigma_min_rel']:.4f} gap={s['gap_1_2']:.2f} t={time.time() - t0:.0f}s", flush=True)
    # cross-layer agreement of the smallest direction
    names = list(dirs)
    U = np.stack([dirs[n][0] for n in names])
    cos = np.abs(U @ U.T)
    emb = names.index("token_embd.weight")
    for i, n in enumerate(names):
        res[n]["abs_cos_with_embed_null"] = float(cos[i, emb])
    writers = [i for i, n in enumerate(names) if res[n]["kind"] == "writer"]
    readers = [i for i, n in enumerate(names) if res[n]["kind"] == "reader"]
    summary = {
        "mean_abs_cos_writer_writer": float(cos[np.ix_(writers, writers)][~np.eye(len(writers), dtype=bool)].mean()),
        "mean_abs_cos_reader_reader": float(cos[np.ix_(readers, readers)][~np.eye(len(readers), dtype=bool)].mean()),
        "random_baseline_abs_cos": float(np.sqrt(2 / np.pi / 4096)),
    }
    (OUT / "abliteration_probe.json").write_text(json.dumps({"summary": summary, "tensors": res}, indent=1))
    np.savez_compressed(OUT / "abliteration_null_dirs.npz", names=np.array(names), U=U, cos=cos)
    np.savez_compressed(OUT / "singular_spectra.npz", **{n.replace(".", "_"): s for n, s in spectra.items()})
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "models/original/qwen3-8b-uncensored-Q4_K_M.gguf"))
