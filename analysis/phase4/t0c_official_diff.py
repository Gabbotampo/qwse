"""Phase 4 T0-c (authorised 2026-11-15): read-only comparison of the official Qwen/Qwen3.6-35B-A3B and
Qwen/Qwen-AgentWorld-35B-A3B tensors, by HTTP byte range at the revisions of the inspector headers. Nothing is
stored but this report; every fetched array lives in memory for one layer only. Hard cap: 3 GB read in total.

What it measures, kept apart in the report:
- structure: architecture fields, tensor names, shapes, dtypes, expert layout and orientation;
- weight differences: per layer, routers (all 256 rows), shared experts, 4 sampled routed experts, small tensors
  (norms, linear-attention parameters), as relative difference ||A - B|| / ||B|| and cosine;
- output differences of the sampled experts and shared experts on GAUSSIAN probe vectors (64 x 2048, seed 0).
  These are NOT real activations: no capture of real hidden states exists yet (T0-d is not authorised);
- mapping to the local base GGUF (Huihui abliterated Q4_K_M): the base router against the official Qwen3.6
  router, and expert 0 / 1 of a layer dequantised against the official experts (orientation and index mapping).
Routing usage cannot be measured without a routing capture; the report says so instead of inferring it.

  python analysis/phase4/t0c_official_diff.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "phase4"))
from qwse_p4.matcher import ExpertSource, compare_experts  # noqa: E402
from qwse_p4.tensorio import HubReader  # noqa: E402

ARCH = ROOT / "analysis/phase4/architectures"
BASE_GGUF = ROOT / "models/candidates/huihui-qwen3.6-35b-a3b-abliterated/Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf"
OUT = ROOT / "analysis/phase4/t0c_official_diff"
CAP = 3_000_000_000
N_LAYERS, N_EXP = 40, 256
SAMPLE = lambda L: sorted({(L * 37 + k * 64) % N_EXP for k in range(4)})  # noqa: E731  fixed before the run


def rel(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.linalg.norm(a - b) / max(np.linalg.norm(b), 1e-12))


def cos(a: np.ndarray, b: np.ndarray) -> float:
    a, b = a.ravel().astype(np.float64), b.ravel().astype(np.float64)
    return float(a @ b / max(np.linalg.norm(a) * np.linalg.norm(b), 1e-12))


def swiglu(g, u, dn, x):
    h = x @ g.T
    return ((h / (1 + np.exp(-h))) * (x @ u.T)) @ dn.T


class Budget:
    def __init__(self, *readers):
        self.readers = readers

    def used(self) -> int:
        return sum(r.bytes_read for r in self.readers)

    def check(self, upcoming: int):
        if self.used() + upcoming > CAP:
            raise SystemExit(f"stopping: {self.used() + upcoming} bytes would exceed the 3 GB cap")


def structure(a: dict, b: dict) -> dict:
    lm = lambda d: {k: v for k, v in d["tensors"].items() if "visual" not in k}  # noqa: E731
    ta, tb = lm(a), lm(b)
    common = sorted(set(ta) & set(tb))
    shape_diff = [k for k in common if ta[k]["shape"] != tb[k]["shape"] or ta[k]["dtype"] != tb[k]["dtype"]]
    cfg_keys = ("hidden_size", "num_hidden_layers", "num_experts", "num_experts_per_tok", "moe_intermediate_size",
                "shared_expert_intermediate_size", "vocab_size", "full_attention_interval", "num_attention_heads",
                "num_key_value_heads", "head_dim", "linear_num_value_heads", "linear_num_key_heads", "rope_theta")

    def cfg(d):
        c = d.get("config", {})
        c = c.get("text_config", c)
        return {k: c.get(k) for k in cfg_keys}
    ca, cb = cfg(a), cfg(b)
    return {"qwen3.6": {"repo": a["repo"], "revision": a["revision"], "tensors_text": len(ta)},
            "agentworld": {"repo": b["repo"], "revision": b["revision"], "tensors_text": len(tb)},
            "only_in_qwen3.6": sorted(set(ta) - set(tb))[:20], "n_only_in_qwen3.6": len(set(ta) - set(tb)),
            "only_in_agentworld": sorted(set(tb) - set(ta))[:20], "n_only_in_agentworld": len(set(tb) - set(ta)),
            "common": len(common), "shape_or_dtype_differences": shape_diff,
            "config_qwen3.6": ca, "config_agentworld": cb, "config_differences": {k: (ca[k], cb[k]) for k in cfg_keys
                                                                                  if ca[k] != cb[k]}}


def gguf_mapping(qa: HubReader, src_a: ExpertSource, layer: int = 20) -> dict:
    """Local base GGUF vs the official Qwen3.6: router (exact type) and two dequantised experts."""
    from gguf import GGUFReader
    from gguf.quants import dequantize
    r = GGUFReader(BASE_GGUF, "r")
    t = {x.name: x for x in r.tensors}
    out = {"layer": layer}
    gi = t[f"blk.{layer}.ffn_gate_inp.weight"]
    base_router = dequantize(gi.data, gi.tensor_type).reshape(N_EXP, -1).astype(np.float32)
    off_router = qa.tensor(f"{src_a.prefix}layers.{layer}.mlp.gate.weight")
    out["router"] = {"gguf_type": gi.tensor_type.name, "gguf_shape": [int(x) for x in gi.shape],
                     "rel_diff_vs_official": rel(base_router, off_router), "cos": cos(base_router, off_router)}
    deq = {}
    for kind in ("gate", "up", "down"):
        x = t[f"blk.{layer}.ffn_{kind}_exps.weight"]
        deq[kind] = (x.tensor_type.name, x)
    out["expert_tensor_types"] = {k: v[0] for k, v in deq.items()}
    for e in (0, 1):
        off = src_a.expert(layer, e)
        g = dequantize(deq["gate"][1].data[e], deq["gate"][1].tensor_type).astype(np.float32)
        u = dequantize(deq["up"][1].data[e], deq["up"][1].tensor_type).astype(np.float32)
        dn = dequantize(deq["down"][1].data[e], deq["down"][1].tensor_type).astype(np.float32)
        out[f"expert_{e}"] = {"gguf_gate_shape": list(g.shape), "official_gate_shape": list(off.gate.shape),
                              "rel_diff_gate_same_index": rel(g, off.gate), "cos_gate_same_index": cos(g, off.gate),
                              "rel_diff_down_same_index": rel(dn, off.down), "cos_down_same_index": cos(dn, off.down),
                              "rel_diff_up_same_index": rel(u, off.up)}
    other = src_a.expert(layer, 1)
    g0 = dequantize(deq["gate"][1].data[0], deq["gate"][1].tensor_type).astype(np.float32)
    out["cos_gate_gguf0_vs_official1"] = cos(g0, other.gate)
    return out


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    ja = json.loads((ARCH / "Qwen__Qwen3.6-35B-A3B.arch.json").read_text())
    jb = json.loads((ARCH / "Qwen__Qwen-AgentWorld-35B-A3B.arch.json").read_text())
    rep = {"date": time.strftime("%F %T"), "evidence_level": "P (real tensors, sampled; official checkpoints)",
           "probe": "gaussian 64 x 2048, seed 0 (not real activations)", "cap_bytes": CAP,
           "structure": structure(ja, jb)}
    qa, qb = HubReader(ja), HubReader(jb)
    sa, sb = ExpertSource(qa), ExpertSource(qb)
    bud = Budget(qa, qb)
    probe = np.random.default_rng(0).standard_normal((64, 2048)).astype(np.float32)
    rep["orientation"] = {"gate_up_proj": ja["tensors"][f"{sa.prefix}layers.0.mlp.experts.gate_up_proj"]["shape"],
                          "down_proj": ja["tensors"][f"{sa.prefix}layers.0.mlp.experts.down_proj"]["shape"],
                          "reading": "gate_up_proj [E, 2F, H]: rows 0..F-1 gate, F..2F-1 up; down_proj [E, H, F]; "
                                     "GGUF ffn_{gate,up}_exps [H, F, E] and ffn_down_exps [F, H, E] in ggml order "
                                     "(numpy [E, F, H] / [E, H, F]): expert axis outermost in both"}
    t0 = time.time()
    rep["gguf_mapping"] = gguf_mapping(qa, sa)
    layers = {}
    for L in range(N_LAYERS):
        p = f"{sa.prefix}layers.{L}."
        bud.check(2 * (1 << 20) + 2 * 6 * (1 << 20) + 8 * 6_300_000)
        rec = {}
        ra, rb = qa.tensor(p + "mlp.gate.weight"), qb.tensor(p + "mlp.gate.weight")
        rows = np.array([cos(ra[e], rb[e]) for e in range(N_EXP)])
        nrel = np.array([rel(rb[e], ra[e]) for e in range(N_EXP)])
        rec["router"] = {"rel_diff": rel(rb, ra), "row_cos_min": float(rows.min()), "row_cos_median": float(np.median(rows)),
                         "row_rel_diff_max": float(nrel.max()), "row_rel_diff_median": float(np.median(nrel)),
                         "top5_rows_by_rel_diff": [int(i) for i in np.argsort(-nrel)[:5]]}
        sh = {}
        for k in ("gate_proj", "up_proj", "down_proj"):
            sh[k] = (qa.tensor(p + f"mlp.shared_expert.{k}.weight"), qb.tensor(p + f"mlp.shared_expert.{k}.weight"))
        oa, ob = swiglu(*(sh[k][0] for k in sh), probe), swiglu(*(sh[k][1] for k in sh), probe)
        rec["shared_expert"] = {**{f"rel_diff_{k}": rel(v[1], v[0]) for k, v in sh.items()},
                                "output_cos_gaussian": cos(oa, ob), "output_rel_diff_gaussian": rel(ob, oa)}
        ex = {}
        for e in SAMPLE(L):
            A, B = sa.expert(L, e), sb.expert(L, e)
            c = compare_experts(A, B, probe)   # relative to Qwen3.6
            ex[str(e)] = {"weight_cos": c["weight_cos"], "rel_diff": c["rel_diff"],
                          "output_cos_gaussian": c["output_cos"], "output_rel_diff_gaussian": c["output_rel_diff"],
                          "delta_norm": {k: float(np.linalg.norm(getattr(B, k) - getattr(A, k))) for k in ("gate", "up", "down")},
                          "rel_diff_per_matrix": {k: rel(getattr(B, k), getattr(A, k)) for k in ("gate", "up", "down")}}
        rec["sampled_experts"] = ex
        small = {}
        for name, ref in qa.refs.items():
            if name.startswith(p) and name in qb.refs and (ref.end - ref.start) <= 256 * 1024 and ".mlp." not in name:
                small[name[len(p):]] = rel(qb.tensor(name), qa.tensor(name))
        rec["small_tensors_rel_diff"] = small
        layers[str(L)] = rec
        print(f"layer {L:2d}: router {rec['router']['rel_diff']:.4f}  shared {rec['shared_expert']['output_rel_diff_gaussian']:.4f}"
              f"  experts {np.mean([v['rel_diff'] for v in ex.values()]):.4f}  read {bud.used() / 1e9:.2f} GB", flush=True)
    rep["layers"] = layers
    rep["bytes_read"] = bud.used()
    rep["seconds"] = round(time.time() - t0, 1)
    rep["network_MBps"] = round(bud.used() / 1e6 / max(rep["seconds"], 1e-6), 1)
    rep["not_measured"] = {"real_activation_outputs": "no capture of real hidden states exists (T0-d not authorised)",
                           "routing_usage": "needs routing captures of both models on the same text (T0-d)",
                           "functional_relevance": "weight or output differences are not evidence of a transferable "
                                                   "capability; only DEV measurements of variants can show that"}
    (OUT / "report.json").write_text(json.dumps(rep, indent=1))
    print("bytes read", rep["bytes_read"], "seconds", rep["seconds"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
