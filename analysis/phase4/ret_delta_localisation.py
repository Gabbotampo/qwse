"""RET preparation 2 (owner's authorisation 2026-11-15): read-only localisation of the weight deltas of two reasoning
donors against the official Qwen/Qwen3.6-35B-A3B, by HTTP byte range. Nothing is stored but the report; hard cap
3 GB read in total (all three checkpoints together).

THIS IS A STATISTICAL ANALYSIS OF WEIGHT DIFFERENCES. It can suggest where the post-training changed the weights;
it does not show that any component produces a reasoning gain (that needs functional tests of variants).

Donors (revisions pinned from the Hub API on 2026-11-15):
- collinzrj/qwen3.6-35b-a3b-stage2-grpo  (declares parent Qwen3.6 rev 995ad96e; same weight files as 345d467b)
- valendra/sherry-35b-a3b-0.1-preview    (declares parent Qwen3.6, revision not stated; ships unmerged LoRA tensors)

Sample, fixed before the run:
- routers: all 40 layers;
- routed experts: even layers 0..38, experts (37 L) mod 256 and (37 L + 128) mod 256;
- shared expert: even layers;
- full attention q/k/v/o: layers 3, 19, 39;  DeltaNet in_proj_qkv / in_proj_z / out_proj: layers 0, 18, 38;
- every tensor < 256 KiB of every layer (norms, A_log, dt_bias, conv1d, in_proj_a/b, q/k norms);
- 256 fixed rows (seed 0) of embed_tokens and lm_head;
- Sherry only: its LoRA factors in the sampled layers, reported as ||B A||_F (scaling alpha/r unknown: unscaled).
Per family: relative difference ||D - R|| / ||R|| and cosine; an extrapolated share of ||Delta||^2 over the whole
model (mean of the sampled units x number of units of the family; an estimate).

  python analysis/phase4/ret_delta_localisation.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "phase4"))
from qwse_p4.tensorio import HubReader  # noqa: E402

ARCH = ROOT / "analysis/phase4/architectures"
OUT = ROOT / "analysis/phase4/ret_delta_localisation"
CAP = 3_000_000_000
REF = "Qwen__Qwen3.6-35B-A3B"
DONORS = {"collinzrj": "collinzrj__qwen3.6-35b-a3b-stage2-grpo", "sherry": "valendra__sherry-35b-a3b-0.1-preview"}
P = "model.language_model."
EXP_LAYERS = list(range(0, 40, 2))
ATTN_LAYERS, DN_LAYERS = [3, 19, 39], [0, 18, 38]
ROWS = np.sort(np.random.default_rng(0).choice(248080, 256, replace=False))   # rows present in every model
# (Sherry has 248 080 embedding rows, the reference 248 320: found on the first run, 2026-11-15)
UNITS = {"routed_experts": 40 * 256, "shared_expert": 40, "router": 40, "full_attention": 10, "deltanet_proj": 30,
         "embed_rows": 248320, "lm_head_rows": 248320}


def readers():
    ref = HubReader(json.loads((ARCH / f"{REF}.arch.json").read_text()))
    don = {k: HubReader(json.loads((ARCH / f"{v}.arch.json").read_text())) for k, v in DONORS.items()}
    return ref, don


def used(ref, don):
    return ref.bytes_read + sum(d.bytes_read for d in don.values())


def stats(r: np.ndarray, d: np.ndarray) -> dict:
    r, d = r.astype(np.float64).ravel(), d.astype(np.float64).ravel()
    delta = d - r
    nr, nd = np.linalg.norm(r), np.linalg.norm(delta)
    return {"rel": float(nd / max(nr, 1e-30)), "cos": float(r @ d / max(nr * np.linalg.norm(d), 1e-30)),
            "delta_sq": float(nd ** 2), "identical": bool(nd == 0.0)}


def expert_rows(reader, name, e):
    return reader.rows(name, e)[0]


def main() -> int:
    experts_only = "--experts-only" in sys.argv   # second pass (2026-11-15): the first pass skipped this family
    OUT.mkdir(parents=True, exist_ok=True)
    ref, don = readers()
    fam = {k: {} for k in DONORS}
    small = {k: {} for k in DONORS}
    lora = {"sherry": {}}
    t0 = time.time()

    def add(family, key, r, getter):
        base_name = key.split("[")[0]   # "...experts.gate_up_proj[17]" -> the tensor that holds expert 17
        for k, rd in don.items():
            if base_name not in rd.refs:
                continue
            fam[k].setdefault(family, []).append({"tensor": key, **stats(r, getter(rd))})

    def guard(nxt):
        if used(ref, don) + nxt > CAP:
            raise SystemExit(f"stopping before {nxt} more bytes: cap of 3 GB would be exceeded")

    for L in range(40):
        p = f"{P}layers.{L}."
        guard(3 * (1 << 20))
        name = p + "mlp.gate.weight"
        if experts_only:
            if L in EXP_LAYERS:
                guard(3 * 2 * 6_300_000)
                for e in ((37 * L) % 256, (37 * L + 128) % 256):
                    for t in ("gate_up_proj", "down_proj"):
                        name = p + f"mlp.experts.{t}"
                        add("routed_experts", f"{name}[{e}]", expert_rows(ref, name, e), lambda rd: expert_rows(rd, name, e))
            print(f"layer {L:2d} read {used(ref, don) / 1e9:.2f} GB", flush=True)
            continue
        add("router", name, ref.tensor(name), lambda rd: rd.tensor(name))
        for n, refv in ref.refs.items():
            if n.startswith(p) and (refv.end - refv.start) <= 256 * 1024 and "mlp.gate.weight" not in n:
                r = ref.tensor(n)
                for k, rd in don.items():
                    if n in rd.refs:
                        small[k].setdefault(n[len(p):], []).append(stats(r, rd.tensor(n))["rel"])
        if L in EXP_LAYERS:
            guard(3 * (2 * 6_300_000 + 6 * (1 << 20)))
            for e in ((37 * L) % 256, (37 * L + 128) % 256):
                for t in ("gate_up_proj", "down_proj"):
                    name = p + f"mlp.experts.{t}"
                    add("routed_experts", f"{name}[{e}]", expert_rows(ref, name, e), lambda rd: expert_rows(rd, name, e))
            for t in ("gate_proj", "up_proj", "down_proj"):
                name = p + f"mlp.shared_expert.{t}.weight"
                add("shared_expert", name, ref.tensor(name), lambda rd: rd.tensor(name))
        if L in ATTN_LAYERS:
            guard(3 * 52 * (1 << 20))
            for t in ("q_proj", "k_proj", "v_proj", "o_proj"):
                name = p + f"self_attn.{t}.weight"
                add("full_attention", name, ref.tensor(name), lambda rd: rd.tensor(name))
        if L in DN_LAYERS:
            guard(3 * 64 * (1 << 20))
            for t in ("in_proj_qkv", "in_proj_z", "out_proj"):
                name = p + f"linear_attn.{t}.weight"
                add("deltanet_proj", name, ref.tensor(name), lambda rd: rd.tensor(name))
        if L in EXP_LAYERS + ATTN_LAYERS:   # Sherry's LoRA factors in the sampled layers (unscaled B @ A)
            s = don["sherry"]
            for mod in ("mlp.shared_expert.gate_proj", "mlp.shared_expert.up_proj", "mlp.shared_expert.down_proj",
                        "self_attn.q_proj", "self_attn.k_proj", "self_attn.v_proj", "self_attn.o_proj"):
                a, b = f"base_model.model.{p}{mod}.lora_A.weight", f"base_model.model.{p}{mod}.lora_B.weight"
                if a in s.refs and b in s.refs:
                    A, B = s.tensor(a).astype(np.float64), s.tensor(b).astype(np.float64)
                    base = ref.tensor(f"{p}{mod}.weight").astype(np.float64)
                    lora["sherry"][f"{L}.{mod}"] = {"BA_fro": float(np.linalg.norm(B @ A)),
                                                    "BA_fro_over_W": float(np.linalg.norm(B @ A) / np.linalg.norm(base))}
        print(f"layer {L:2d} read {used(ref, don) / 1e9:.2f} GB", flush=True)
    vocab = {k: rd.refs[f"{P}embed_tokens.weight"].shape[0] for k, rd in don.items()}
    for name, key in (() if experts_only else (("embed_rows", f"{P}embed_tokens.weight"), ("lm_head_rows", "lm_head.weight"))):
        try:
            rows = np.stack([ref.rows(key, int(i))[0] for i in ROWS])
            add(name, key, rows, lambda rd: np.stack([rd.rows(key, int(i))[0] for i in ROWS]))
        except Exception as exc:  # noqa: BLE001 - reported, the layer results are kept
            print(f"{name}: {exc}", flush=True)
    for tok in ("lm_head.token_adapter.trainable_tokens_delta",
                "model.language_model.embed_tokens.token_adapter.trainable_tokens_delta"):
        k = "base_model.model." + tok
        if k in don["sherry"].refs:
            lora["sherry"][tok] = {"shape": don["sherry"].refs[k].shape,
                                   "fro": float(np.linalg.norm(don["sherry"].tensor(k).astype(np.float64)))}
    rep = {"date": time.strftime("%F %T"), "kind": "statistical weight-difference analysis (not functional evidence)",
           "evidence_level": "P (sampled real tensors)", "reference": REF, "donors": DONORS,
           "bytes_read": used(ref, don), "seconds": round(time.time() - t0, 1),
           "embedding_rows_per_model": {"reference": ref.refs[f"{P}embed_tokens.weight"].shape[0], **vocab},
           "sample": {
               "expert_layers": EXP_LAYERS, "attention_layers": ATTN_LAYERS, "deltanet_layers": DN_LAYERS,
               "embedding_rows": len(ROWS)}, "donor": {}}
    for k in DONORS:
        fams = {}
        for f, items in fam[k].items():
            rel = [x["rel"] for x in items]
            fams[f] = {"n": len(items), "rel_median": float(np.median(rel)), "rel_max": float(np.max(rel)),
                       "cos_min": float(min(x["cos"] for x in items)), "identical": sum(x["identical"] for x in items),
                       "mean_delta_sq_per_unit": float(np.mean([x["delta_sq"] for x in items]))}
        # extrapolated share of ||Delta||^2: per-unit means x unit counts (an estimate)
        per_unit = {"routed_experts": 2, "shared_expert": 3, "router": 1, "full_attention": 4, "deltanet_proj": 3,
                    "embed_rows": 1 / len(ROWS), "lm_head_rows": 1 / len(ROWS)}
        tot = {f: v["mean_delta_sq_per_unit"] * per_unit[f] * UNITS[f] for f, v in fams.items()}
        s = sum(tot.values()) or 1.0
        for f in fams:
            fams[f]["share_of_delta_sq_est"] = round(tot[f] / s, 4)
        rep["donor"][k] = {"families": fams,
                           "small_tensors_rel_median": {n: float(np.median(v)) for n, v in sorted(small[k].items())},
                           "note": "families not sampled (norms are in small_tensors) carry little mass"}
    rep["donor"]["sherry"]["lora"] = lora["sherry"]
    (OUT / ("report_experts.json" if experts_only else "report.json")).write_text(json.dumps(rep, indent=1, default=str))
    print("bytes", rep["bytes_read"], "seconds", rep["seconds"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
