"""Lineage forensics, plan v2 (PHASE4_TENSOR_FORENSIC_METHOD_V2). PLAN ONLY: no weight file is opened and no network
request is made. Inputs: the existing header inventories (analysis/phase4/architectures/*.arch.json) and the
revision trees already saved as text in ~/.local/state/qwse/lineage-raw/deep_audit_20261121/.

  python forensic_plan_v2.py plan       # writes plan_v2.json, prints the budget table
  python forensic_plan_v2.py selftest   # rounding-mode and memory tests on synthetic arrays only
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARCH = HERE.parent.parent / "architectures"
RAW = Path.home() / ".local/state/qwse/lineage-raw/deep_audit_20261121"
# tag: (repository, full revision read, arch inventory, saved tree with LFS sha256 + sizes for that revision or None)
MODELS = {
    "base": ("Qwen/Qwen3.5-35B-A3B-Base", "cbb3419314a02b3597a1a8640a25c53dba36b0b6",
             "Qwen__Qwen3.5-35B-A3B-Base.arch.json", "q35base_tree_cbb34193.json"),
    "q35i": ("Qwen/Qwen3.5-35B-A3B", "59d61f3ce65a6d9863b86d2e96597125219dc754", "Qwen__Qwen3.5-35B-A3B.arch.json", None),
    "q36": ("Qwen/Qwen3.6-35B-A3B", "7da1103448ba36029c34ce1a9a741dfe93ee0c50", "Qwen__Qwen3.6-35B-A3B.arch.json",
            "q36_tree_7da11034.json"),
    "aw": ("Qwen/Qwen-AgentWorld-35B-A3B", "60d2b0434a53d2e62a7c00a489586815d94ebffb",
           "Qwen__Qwen-AgentWorld-35B-A3B.arch.json", "aw_tree_60d2b043.json"),
    "huihui": ("huihui-ai/Huihui-Qwen3.6-35B-A3B-abliterated", "7bb481a713f63c57ba3fc1eb497332618cae41fa",
               "huihui-ai__Huihui-Qwen3.6-35B-A3B-abliterated.arch.json", "huihui_tree_7bb481a7.json"),
    "ctl_grpo": ("collinzrj/qwen3.6-35b-a3b-stage2-grpo", "f171d9e91e59c1cc662682280eb2f8a60ae2f405",
                 "collinzrj__qwen3.6-35b-a3b-stage2-grpo.arch.json", None),
    "ctl_sherry": ("valendra/sherry-35b-a3b-0.1-preview", "ed523e50674abebdb620597cb9c55305c4e8c592",
                   "valendra__sherry-35b-a3b-0.1-preview.arch.json", None),
}
LOCAL = {"aw"}                                              # read from the verified local snapshot, not the network
P = "model.language_model."
SMALL = ["linear_attn.dt_bias", "linear_attn.A_log", "linear_attn.norm.weight", "linear_attn.conv1d.weight",
         "linear_attn.in_proj_a.weight", "linear_attn.in_proj_b.weight", "input_layernorm.weight",
         "post_attention_layernorm.weight", "self_attn.q_norm.weight", "self_attn.k_norm.weight", "mlp.gate.weight",
         "mlp.shared_expert_gate.weight"]
EXPERT_LAYERS = [0, 5, 10, 15, 20, 25, 30, 35, 39]          # unchanged from v1
EXPERT_OFFSETS = [0, 64, 128, 192]                          # e = (37L + d) mod 256, unchanged from v1
F3_FULL_MAX = 1 << 20                                       # whole tensor up to 1 MiB
F3_CHUNKS, F3_CHUNK = 16, 4096                              # otherwise 16 distributed 4 KiB windows (64 KiB per tensor)
F1_MODELS = ["base", "q35i", "q36", "aw", "huihui", "ctl_grpo", "ctl_sherry"]
F2_MODELS = ["base", "q35i", "q36", "aw", "ctl_grpo"]       # sherry's experts were measured identical to Q36 [MP]
F3_MODELS = ["q36", "huihui"]


def arch(tag):
    return json.loads((ARCH / MODELS[tag][2]).read_text())["tensors"]


def tree(tag):
    t = MODELS[tag][3]
    if not t or not (RAW / t).is_file():
        return None
    return {e["path"]: {"lfs_sha256": (e.get("lfs") or {}).get("oid"), "size": e.get("size")}
            for e in json.loads((RAW / t).read_text()) if e["path"].endswith(".safetensors")}


def item(test, tag, name, t, a, b, **kw):           # [a, b) half-open internally; requests are inclusive b-1
    return {"test": test, "model": tag, "tensor": name, "file": t["file"], "dtype": t["dtype"], "shape": t["shape"],
            "range": [a, b], **kw}


def f1(tag):
    T, out = arch(tag), []
    names = [f"{P}layers.{L}.{s}" for L in range(40) for s in SMALL] + [f"{P}norm.weight"]
    for n in names:
        if n in T:
            out.append(item("F1", tag, n, T[n], *T[n]["offsets"], logical="whole tensor"))
    return out


def f2(tag):
    T, out = arch(tag), []
    for L in EXPERT_LAYERS:
        for d in EXPERT_OFFSETS:
            e = (37 * L + d) % 256
            for kind, logical in (("gate_up_proj", ["gate rows 0-511", "up rows 512-1023"]), ("down_proj", ["down"])):
                n = f"{P}layers.{L}.mlp.experts.{kind}"
                t = T[n]
                assert t["shape"][0] == 256 and t["dtype"] == "BF16", (tag, n)
                stride = (t["offsets"][1] - t["offsets"][0]) // 256
                a = t["offsets"][0] + e * stride
                out.append(item("F2", tag, n, t, a, a + stride, layer=L, expert=e, logical=logical,
                                slice_shape=t["shape"][1:]))
    return out


def f3(tag):
    T, out = arch(tag), []
    for n, t in sorted(T.items()):
        if not n.startswith((P, "lm_head")):
            continue
        a, b = t["offsets"]
        size = b - a
        if size <= F3_FULL_MAX:
            out.append(item("F3", tag, n, t, a, b, coverage="whole"))
            continue
        for i in range(F3_CHUNKS):
            off = (int((i + 0.5) * size / F3_CHUNKS) // F3_CHUNK) * F3_CHUNK
            out.append(item("F3", tag, n, t, a + off, a + off + F3_CHUNK, coverage=f"window {i + 1}/{F3_CHUNKS}",
                            window_offset_in_tensor=off, tensor_bytes=size))
    return out


def merge(items):
    """Per file, union of half-open ranges; adjacent or overlapping ranges become one request."""
    by = {}
    for it in items:
        by.setdefault(it["file"], []).append(tuple(it["range"]))
    out = {}
    for f, rs in by.items():
        rs.sort()
        m = [list(rs[0])]
        for a, b in rs[1:]:
            if a <= m[-1][1]:
                m[-1][1] = max(m[-1][1], b)
            else:
                m.append([a, b])
        out[f] = m
    return out


def plan() -> int:
    items = {t: [] for t in MODELS}
    for t in F1_MODELS:
        items[t] += f1(t)
    for t in F2_MODELS:
        items[t] += f2(t)
    for t in F3_MODELS:
        items[t] += f3(t)
    rows, requests, identity, problems = {}, {}, {}, []
    for tag, its in items.items():
        per = {k: sum(i["range"][1] - i["range"][0] for i in its if i["test"] == k) for k in ("F1", "F2", "F3")}
        merged = merge(its)
        uniq = sum(b - a for rs in merged.values() for a, b in rs)
        tr = tree(tag)
        files = sorted(merged)
        ident = {}
        for f in files:
            e = (tr or {}).get(f)
            if not e or not e.get("lfs_sha256"):
                ident[f] = None
                continue
            if max(b for a, b in merged[f]) > e["size"]:
                problems.append(f"{tag}/{f}: planned range beyond the file size")
            ident[f] = e
        identity[tag] = {"repo": MODELS[tag][0], "revision": MODELS[tag][1], "local": tag in LOCAL,
                         "files": ident, "complete": all(v for v in ident.values())}
        requests[tag] = {f: [[a, b - 1] for a, b in rs] for f, rs in merged.items()}     # inclusive, as sent
        rows[tag] = {**per, "unique": uniq, "overlap_removed": sum(per.values()) - uniq,
                     "requests": sum(len(r) for r in merged.values()), "local": tag in LOCAL}
    remote = sum(r["unique"] for t, r in rows.items() if not r["local"])
    local = sum(r["unique"] for t, r in rows.items() if r["local"])
    caps = {"__total__": remote, **{t: r["unique"] for t, r in rows.items() if not r["local"]}}
    f2_counts = {"experts": len(EXPERT_LAYERS) * len(EXPERT_OFFSETS), "logical_matrices": len(EXPERT_LAYERS) * len(EXPERT_OFFSETS) * 3,
                 "physical_tensors_per_layer": 2, "physical_tensors": len(EXPERT_LAYERS) * 2,
                 "slices": len(EXPERT_LAYERS) * len(EXPERT_OFFSETS) * 2,
                 "slice_bytes": {"gate_up_proj": 1024 * 2048 * 2, "down_proj": 2048 * 512 * 2}}
    doc = {"schema": "qwse-lineage-forensic-plan/2", "supersedes": "plan.json sha256 fecffb8c9fdaa46cdad17b405d356f8e2c9582f78ed5bb162a615d6a38495ead",
           "models": {t: {"repo": v[0], "revision": v[1], "arch": v[2],
                          "arch_sha256": hashlib.sha256((ARCH / v[2]).read_bytes()).hexdigest()} for t, v in MODELS.items()},
           "f2_counts": f2_counts, "f3": {"name": "sampled map of Huihui changes against Qwen3.6", "full_max": F3_FULL_MAX,
           "windows": F3_CHUNKS, "window_bytes": F3_CHUNK}, "budget_rows": rows, "caps_bytes": caps,
           "local_bytes": local, "identity": identity, "problems": problems, "requests": requests, "items": items}
    (HERE / "plan_v2.json").write_text(json.dumps(doc, indent=1))
    print(f"{'model':10s} {'F1':>10s} {'F2':>11s} {'F3':>10s} {'overlap':>9s} {'unique':>11s} {'requests':>8s} identity")
    for t, r in rows.items():
        print(f"{t:10s} {r['F1']:10d} {r['F2']:11d} {r['F3']:10d} {r['overlap_removed']:9d} {r['unique']:11d} {r['requests']:8d} "
              f"{'local' if r['local'] else ('known' if identity[t]['complete'] else 'PENDING (no saved tree)')}")
    print(f"remote unique bytes {remote} ({remote / 1e9:.3f} GB); local {local} ({local / 1e9:.3f} GB); "
          f"remote requests {sum(r['requests'] for r in rows.values() if not r['local'])}")
    print("F2:", f2_counts)
    print("problems:", problems or "none")
    print("plan_v2.json sha256", hashlib.sha256((HERE / "plan_v2.json").read_bytes()).hexdigest())
    return 0


# --------------------------------------------------------------------------------------------- synthetic selftests
def bf16_rne(x):
    import numpy as np
    u = x.astype(np.float32).view(np.uint32)
    return ((u + 0x7FFF + ((u >> 16) & 1)) >> 16).astype(np.uint16)


def bf16_trunc(x):
    import numpy as np
    return (x.astype(np.float32).view(np.uint32) >> 16).astype(np.uint16)


def bf16_stochastic(x, rng):
    import numpy as np
    u = x.astype(np.float32).view(np.uint32)
    return ((u + rng.integers(0, 1 << 16, size=u.shape, dtype=np.uint32)) >> 16).astype(np.uint16)


def selftest() -> int:
    import resource
    import tracemalloc
    import numpy as np
    rng = np.random.default_rng(1)
    a_log = rng.uniform(-3, 2, size=32).astype(np.float32)          # synthetic A_log-like F32 vector
    rne, tr, st = bf16_rne(a_log), bf16_trunc(a_log), bf16_stochastic(a_log, rng)
    print(f"rounding modes on 32 synthetic F32 values: RNE vs trunc differ {np.sum(rne != tr)}, RNE vs stochastic {np.sum(rne != st)}")
    assert np.sum(rne != tr) > 0                                    # the modes are distinguishable on real-valued data
    big = rng.standard_normal(1 << 20).astype(np.float32)
    assert np.mean(bf16_rne(big) != bf16_trunc(big)) > 0.3          # roughly half the values differ
    # memory: one gate_up slice (1024x2048 BF16 = 4 MiB) of three models, as float64, plus the metrics
    tracemalloc.start()
    n = 1024 * 2048
    xs = [rng.standard_normal(n).astype(np.float32).astype(np.float64) for _ in range(3)]
    base, q, aw = xs
    tq, ta, d = q - base, aw - base, aw - q
    _ = (float(ta @ tq) / float(tq @ tq), float(d @ tq) / (np.linalg.norm(d) * np.linalg.norm(tq)), float(np.mean(aw == q)))
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    print(f"memory for one gate_up slice x3 models: tracemalloc peak {peak / 2**20:.0f} MiB, process max RSS {rss / 2**20:.0f} MiB")
    assert peak < 200 * 2**20
    print("selftest OK (synthetic arrays only)")
    return 0


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else ""
    raise SystemExit(plan() if c == "plan" else selftest() if c == "selftest" else print(__doc__) or 2)
