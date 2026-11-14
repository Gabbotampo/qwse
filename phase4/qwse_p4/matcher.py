"""qwse-expert-matcher: compare the experts of two MoE checkpoints, analysis only (never modifies anything).

Per sampled layer and expert:
- weight-space: shape check, norms, cosine of the flattened weights, relative difference ||A-B|| / ||A||;
- task-vector view against a common parent P (optional): cosine of (A-P) and (B-P), relative sizes;
- function-space: outputs of both experts on the same probe inputs (random or real hidden states), cosine;
- index alignment: for a small set of experts, the cross-model similarity matrix and the best match of each
  expert, to test whether "same index = same function" (true only inside one lineage).

Experts are read one at a time (qwse_p4.tensorio), from local safetensors or the Hub by byte range.

  python -m qwse_p4.matcher A.arch.json B.arch.json [--parent P.arch.json] --layers 0 20 39 --experts 0 1 2 3
"""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .tensorio import HubReader, LocalReader

ROOT = Path(__file__).resolve().parents[2]


@dataclass
class Expert:
    gate: np.ndarray  # [F, H]
    up: np.ndarray    # [F, H]
    down: np.ndarray  # [H, F]

    def __call__(self, x: np.ndarray) -> np.ndarray:  # x [T, H] -> [T, H]; SwiGLU
        g = x @ self.gate.T
        return ((g / (1.0 + np.exp(-g))) * (x @ self.up.T)) @ self.down.T

    def flat(self) -> np.ndarray:
        return np.concatenate([self.gate.ravel(), self.up.ravel(), self.down.ravel()])


class ExpertSource:
    """Layout adapters: fused Qwen3.5/3.6 MoE (experts.gate_up_proj [E, 2F, H], experts.down_proj [E, H, F]) and
    per-expert tensors (Qwen3 MoE, Mixtral-like: experts.{e}.gate_proj/up_proj/down_proj)."""

    def __init__(self, reader):
        self.r = reader
        names = list(reader.refs)
        self.fused = any(n.endswith("mlp.experts.gate_up_proj") for n in names)
        lm = [n for n in names if ".layers.0." in n and "mtp" not in n and "visual" not in n]
        if not lm:
            raise ValueError("no decoder layers found")
        self.prefix = lm[0].split("layers.0.")[0]

    def expert(self, layer: int, e: int) -> Expert:
        p = f"{self.prefix}layers.{layer}.mlp.experts."
        if self.fused:
            gu = self.r.rows(p + "gate_up_proj", e)[0]          # [2F, H]
            f = gu.shape[0] // 2
            down = self.r.rows(p + "down_proj", e)[0]          # [H, F]
            return Expert(gu[:f], gu[f:], down)
        return Expert(self.r.tensor(f"{p}{e}.gate_proj.weight"), self.r.tensor(f"{p}{e}.up_proj.weight"),
                      self.r.tensor(f"{p}{e}.down_proj.weight"))

    def n_experts(self, layer: int) -> int:
        p = f"{self.prefix}layers.{layer}.mlp."
        if self.fused:
            return self.r.refs[p + "experts.down_proj"].shape[0]
        return len({n.split("experts.")[1].split(".")[0] for n in self.r.refs if n.startswith(p + "experts.")})


def reader_for(spec: str | Path):
    p = Path(spec)
    if p.suffix == ".json":
        return HubReader(p)
    return LocalReader(p)


def cos(a: np.ndarray, b: np.ndarray) -> float:
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    return float(a @ b / (na * nb)) if na and nb else 0.0


def compare_experts(a: Expert, b: Expert, probe: np.ndarray, parent: Expert | None = None) -> dict:
    if (a.gate.shape, a.down.shape) != (b.gate.shape, b.down.shape):
        return {"shape_compatible": False, "a": [a.gate.shape, a.down.shape], "b": [b.gate.shape, b.down.shape]}
    fa, fb = a.flat(), b.flat()
    oa, ob = a(probe), b(probe)
    out = {"shape_compatible": True, "norm_a": float(np.linalg.norm(fa)), "norm_b": float(np.linalg.norm(fb)),
           "weight_cos": cos(fa, fb), "rel_diff": float(np.linalg.norm(fa - fb) / np.linalg.norm(fa)),
           "output_cos": float(np.mean([cos(x, y) for x, y in zip(oa, ob)])),
           "output_rel_diff": float(np.linalg.norm(oa - ob) / max(np.linalg.norm(oa), 1e-12)),
           # per token: | ||out_a|| - ||out_b|| | / ||out_b||, mean and max (the merge check of PHASE4_REAP_PLAN §4)
           "output_norm_rel_err_mean": float(np.mean(np.abs(np.linalg.norm(oa, axis=1) - np.linalg.norm(ob, axis=1))
                                                     / np.maximum(np.linalg.norm(ob, axis=1), 1e-12))),
           "output_norm_rel_err_max": float(np.max(np.abs(np.linalg.norm(oa, axis=1) - np.linalg.norm(ob, axis=1))
                                                   / np.maximum(np.linalg.norm(ob, axis=1), 1e-12)))}
    if parent is not None:
        fp = parent.flat()
        da, db = fa - fp, fb - fp
        out.update({"tv_cos": cos(da, db), "tv_rel_a": float(np.linalg.norm(da) / np.linalg.norm(fp)),
                    "tv_rel_b": float(np.linalg.norm(db) / np.linalg.norm(fp))})
    return out


def index_alignment(ea: list[Expert], eb: list[Expert], probe: np.ndarray) -> dict:
    """Output-cosine matrix between two sets of experts; whether each expert's best match has the same index."""
    oa = [e(probe) for e in ea]
    ob = [e(probe) for e in eb]
    m = np.array([[float(np.mean([cos(x, y) for x, y in zip(p, q)])) for q in ob] for p in oa])
    best = m.argmax(axis=1)
    return {"matrix": m.round(4).tolist(), "best_match": best.tolist(),
            "same_index_fraction": float(np.mean(best == np.arange(len(ea)))),
            "diag_mean": float(np.mean(np.diag(m))), "offdiag_mean": float((m.sum() - np.trace(m)) / max(m.size - len(m), 1))}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="qwse-expert-matcher")
    ap.add_argument("a"), ap.add_argument("b")
    ap.add_argument("--parent", help="common parent, for task-vector statistics")
    ap.add_argument("--layers", type=int, nargs="+", default=[0, 20, 39])
    ap.add_argument("--experts", type=int, nargs="+", default=[0, 1, 2, 3])
    ap.add_argument("--layers-b", type=int, nargs="+", help="layer of B paired with each --layers entry (default: same)")
    ap.add_argument("--experts-b", type=int, nargs="+", help="experts of B (default: same indices); unrelated models "
                    "are compared through the alignment matrix only")
    ap.add_argument("--probe", type=int, default=64, help="random probe tokens (unit-RMS Gaussian)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    A, B = ExpertSource(reader_for(a.a)), ExpertSource(reader_for(a.b))
    P = ExpertSource(reader_for(a.parent)) if a.parent else None
    rng = np.random.default_rng(a.seed)
    res = {"a": str(a.a), "b": str(a.b), "parent": a.parent, "probe": f"gaussian {a.probe} tokens, seed {a.seed}",
           "layers": {}}
    lb = a.layers_b or a.layers
    if len(lb) != len(a.layers):
        ap.error("--layers-b needs one entry per --layers entry")
    xb = a.experts_b or a.experts
    for L, LB in zip(a.layers, lb):
        ea = [A.expert(L, e) for e in a.experts]
        eb = [B.expert(LB, e) for e in xb]
        ep = [P.expert(L, e) for e in a.experts] if P else [None] * len(ea)
        H = ea[0].gate.shape[1]
        probe = rng.standard_normal((a.probe, H)).astype(np.float32)
        same = xb == a.experts and len(ea) == len(eb)
        al = index_alignment(ea, eb, probe)
        pairs = {e: compare_experts(x, y, probe, p) for e, x, y, p in zip(a.experts, ea, eb, ep)} if same else {}
        al["max_cross_output_cos"] = float(np.max(al["matrix"]))
        res["layers"][L] = {"layer_b": LB, "pairs": pairs, "alignment": al}
        pr = pairs
        if not same:
            print(f"layer {L} vs {LB}: max output cos over {len(ea)}x{len(eb)} pairs {al['max_cross_output_cos']:.3f}, "
                  f"mean {np.mean(al['matrix']):.3f}", flush=True)
            continue
        print(f"layer {L}: weight_cos " + " ".join(f"{pr[e]['weight_cos']:.3f}" for e in a.experts)
              + f" | same-index best match {res['layers'][L]['alignment']['same_index_fraction']:.2f}"
              + (" | tv_cos " + " ".join(f"{pr[e]['tv_cos']:.3f}" for e in a.experts) if P else ""), flush=True)
    for r in (A.r, B.r) + ((P.r,) if P else ()):
        if hasattr(r, "bytes_read"):
            res.setdefault("bytes_read", []).append(r.bytes_read)
    out = a.out or ROOT / "analysis/phase4/matcher" / (Path(a.a).stem.replace(".arch", "") + "__vs__"
                                                         + Path(a.b).stem.replace(".arch", "") + ".json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1))
    print("->", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
