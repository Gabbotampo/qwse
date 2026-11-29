"""Lineage forensics, PLAN ONLY (docs/phase4/lineage_audit/independent_verification/PHASE4_TENSOR_FORENSIC_METHOD.md).

It reads only the existing header inventories (analysis/phase4/architectures/*.arch.json). From them it computes the
exact byte ranges and budgets of a pre-registered, stratified tensor sample. It never opens a weight file and never
makes a network request. Reading the planned ranges needs a separate, explicit authorisation, and then a run script
built on the fetch/budget/206 discipline of analysis/phase4/agentworld_base_l1l3.py.

  python analysis/phase4/lineage_forensics/forensic_plan.py plan      # writes plan.json, prints budgets
  python analysis/phase4/lineage_forensics/forensic_plan.py selftest  # comparison maths on synthetic arrays only
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARCH = HERE.parent / "architectures"
# repository, revision to read, arch inventory (same LFS objects as the read revision, checked at run time by HEAD)
MODELS = {
    "base": ("Qwen/Qwen3.5-35B-A3B-Base", "cbb3419314a02b3597a1a8640a25c53dba36b0b6", "Qwen__Qwen3.5-35B-A3B-Base.arch.json"),
    "q35i": ("Qwen/Qwen3.5-35B-A3B", "59d61f3ce65a6d9863b86d2e96597125219dc754", "Qwen__Qwen3.5-35B-A3B.arch.json"),
    "q36": ("Qwen/Qwen3.6-35B-A3B", "7da1103448ba36029c34ce1a9a741dfe93ee0c50", "Qwen__Qwen3.6-35B-A3B.arch.json"),
    "aw": ("Qwen/Qwen-AgentWorld-35B-A3B", "60d2b0434a53d2e62a7c00a489586815d94ebffb", "Qwen__Qwen-AgentWorld-35B-A3B.arch.json"),
    "huihui": ("huihui-ai/Huihui-Qwen3.6-35B-A3B-abliterated", "7bb481a713f63c57ba3fc1eb497332618cae41fa",
               "huihui-ai__Huihui-Qwen3.6-35B-A3B-abliterated.arch.json"),
    "ctl_grpo": ("collinzrj/qwen3.6-35b-a3b-stage2-grpo", "f171d9e91e59c1cc662682280eb2f8a60ae2f405", "collinzrj__qwen3.6-35b-a3b-stage2-grpo.arch.json"),
    "ctl_sherry": ("valendra/sherry-35b-a3b-0.1-preview", "ed523e50674abebdb620597cb9c55305c4e8c592", "valendra__sherry-35b-a3b-0.1-preview.arch.json"),
}
P = "model.language_model."
SMALL = ["linear_attn.dt_bias", "linear_attn.A_log", "linear_attn.norm.weight", "linear_attn.conv1d.weight",
         "linear_attn.in_proj_a.weight", "linear_attn.in_proj_b.weight", "input_layernorm.weight",
         "post_attention_layernorm.weight", "self_attn.q_norm.weight", "self_attn.k_norm.weight", "mlp.gate.weight",
         "mlp.shared_expert_gate.weight"]
EXPERT_LAYERS = [0, 5, 10, 15, 20, 25, 30, 35, 39]          # stratified over the depth, not only 30-39
EXPERT_OFFSETS = [0, 64, 128, 192]                          # e = (37*L + d) mod 256, as in T0-c2, V2 and L3
HEAD_TAIL = 64 * 1024                                       # Huihui map: head and tail of every large tensor
FULL_MAX = 1 << 20                                          # tensors up to 1 MiB are read whole
BYTES = {"BF16": 2, "F16": 2, "F32": 4, "F8_E4M3": 1, "I32": 4, "U8": 1}


def arch(tag):
    d = json.loads((ARCH / MODELS[tag][2]).read_text())
    return d, d["tensors"]


def nbytes(t):
    return t["offsets"][1] - t["offsets"][0]


def small_plan(tag):
    _, T = arch(tag)
    out = []
    for L in range(40):
        for s in SMALL:
            n = f"{P}layers.{L}.{s}"
            if n in T:
                out.append({"tensor": n, "file": T[n]["file"], "range": T[n]["offsets"], "dtype": T[n]["dtype"],
                            "shape": T[n]["shape"]})
    n = f"{P}norm.weight"
    if n in T:
        out.append({"tensor": n, "file": T[n]["file"], "range": T[n]["offsets"], "dtype": T[n]["dtype"], "shape": T[n]["shape"]})
    return out


def expert_plan(tag):
    _, T = arch(tag)
    out = []
    for L in EXPERT_LAYERS:
        for d in EXPERT_OFFSETS:
            e = (37 * L + d) % 256
            for kind in ("gate_up_proj", "down_proj"):
                n = f"{P}layers.{L}.mlp.experts.{kind}"
                if n not in T:
                    continue
                t = T[n]
                assert t["shape"][0] == 256, (tag, n, t["shape"])
                stride = nbytes(t) // 256
                a = t["offsets"][0] + e * stride
                out.append({"tensor": n, "expert": e, "layer": L, "file": t["file"], "range": [a, a + stride],
                            "dtype": t["dtype"], "shape": t["shape"][1:]})
    return out


def huihui_plan(tag):
    _, T = arch(tag)
    out = []
    for n, t in sorted(T.items()):
        if not n.startswith((P, "lm_head")):
            continue                                        # text model only; vision and MTP are not in the target GGUF
        a, b = t["offsets"]
        parts = [[a, b]] if b - a <= FULL_MAX else [[a, a + HEAD_TAIL], [b - HEAD_TAIL, b]]
        out.append({"tensor": n, "file": t["file"], "ranges": parts, "dtype": t["dtype"], "shape": t["shape"]})
    return out


def total(items):
    return sum((r["range"][1] - r["range"][0]) if "range" in r else sum(b - a for a, b in r["ranges"]) for r in items)


def plan() -> int:
    tests = {
        "F1_small_all_layers": {t: small_plan(t) for t in ("base", "q35i", "q36", "aw", "huihui", "ctl_grpo", "ctl_sherry")},
        "F2_experts_stratified": {t: expert_plan(t) for t in ("base", "q35i", "q36", "aw", "ctl_grpo")},
        "F3_huihui_map": {t: huihui_plan(t) for t in ("q36", "huihui")},
    }
    budget = {}
    for test, per in tests.items():
        for tag, items in per.items():
            budget.setdefault(tag, {})[test] = {"items": len(items), "bytes": total(items)}
    doc = {"schema": "qwse-lineage-forensic-plan/1", "models": {k: {"repo": v[0], "revision": v[1], "arch": v[2],
           "arch_sha256": hashlib.sha256((ARCH / v[2]).read_bytes()).hexdigest()} for k, v in MODELS.items()},
           "expert_layers": EXPERT_LAYERS, "expert_offsets": EXPERT_OFFSETS, "head_tail_bytes": HEAD_TAIL,
           "full_max_bytes": FULL_MAX, "budget": budget, "tests": tests}
    (HERE / "plan.json").write_text(json.dumps(doc, indent=1))
    grand, remote = 0, 0
    for tag, per in budget.items():
        s = sum(v["bytes"] for v in per.values())
        grand += s
        remote += 0 if tag == "aw" else s
        print(f"{tag:10s} " + "  ".join(f"{k}: {v['items']} items {v['bytes'] / 1e6:.1f} MB" for k, v in per.items())
              + f"  | total {s / 1e6:.1f} MB")
    print(f"all models {grand / 1e6:.1f} MB; network (all but the local AgentWorld copy) {remote / 1e6:.1f} MB")
    print("plan.json sha256", hashlib.sha256((HERE / "plan.json").read_bytes()).hexdigest())
    return 0


# ------------------------------------------------------------------------------------- comparison maths (synthetic)
def metrics(base, q36, aw):
    """The per-matrix quantities of the method, for float64 numpy arrays of equal shape."""
    import numpy as np
    tq, ta, d = q36 - base, aw - base, aw - q36
    nb = np.linalg.norm(base)
    p = float(ta.ravel() @ tq.ravel() / (tq.ravel() @ tq.ravel()))
    return {"rel_aw_q36": float(np.linalg.norm(d) / nb), "tau_aw": float(np.linalg.norm(ta) / nb),
            "tau_q36": float(np.linalg.norm(tq) / nb), "foot_p": p,
            "cos_dq": float(d.ravel() @ tq.ravel() / (np.linalg.norm(d) * np.linalg.norm(tq))),
            "eq_aw_q36": float(np.mean(aw == q36)), "eq_aw_base": float(np.mean(aw == base)),
            "eq_q36_base": float(np.mean(q36 == base))}


def selftest() -> int:
    import numpy as np
    rng = np.random.default_rng(0)
    n = 200_000
    base = rng.standard_normal(n)
    shared = 0.27 * rng.standard_normal(n)
    # H4: AgentWorld = released Qwen3.6 + its own training (independent direction)
    q36 = base + shared
    aw_h4 = q36 + 0.064 * rng.standard_normal(n)
    # H3: common state X, then Qwen3.6 continues (b) and AgentWorld trains separately (a)
    x = base + shared
    q36_h3 = x + 0.06 * rng.standard_normal(n)
    aw_h3 = x + 0.02 * rng.standard_normal(n)
    # H1: AgentWorld trained independently from the Base
    aw_h1 = base + 0.27 * rng.standard_normal(n)
    m4, m3, m1 = metrics(base, q36, aw_h4), metrics(base, q36_h3, aw_h3), metrics(base, q36, aw_h1)
    print("H4 synthetic:", {k: round(v, 4) for k, v in m4.items()})
    print("H3 synthetic:", {k: round(v, 4) for k, v in m3.items()})
    print("H1 synthetic:", {k: round(v, 4) for k, v in m1.items()})
    assert abs(m4["cos_dq"]) < 0.02 and m4["foot_p"] > 0.98          # isotropic H4: no pull back towards the Base
    assert m3["cos_dq"] < -0.1 and m3["foot_p"] < 0.98                # H3: AW-Q36 points back along Q36's history
    assert m1["rel_aw_q36"] > 0.3 and abs(m1["foot_p"]) < 0.05        # H1: unrelated directions, no closeness
    # bf16-like exact equality survives only where a value was not updated
    b16 = lambda a: (a.astype(np.float32).view(np.uint32) >> 16)
    frozen = base.copy()
    assert np.mean(b16(frozen) == b16(base)) == 1.0 and np.mean(b16(q36) == b16(base)) < 0.05
    print("selftest OK (synthetic arrays only; the isotropic assumptions are the method's stated limit)")
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    raise SystemExit(plan() if cmd == "plan" else selftest() if cmd == "selftest" else print(__doc__) or 2)
