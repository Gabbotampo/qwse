"""F2 expert-forensics plan (prepared 2026-11-22; NOT authorised, NOT run).

Builds f2_plan.json from the frozen plan_v2.json (F2 items unchanged), the header inventories and the saved revision
trees, and checks every item against them. No network; no weight file is opened (local AgentWorld shards: stat only).

  python f2_plan.py build    # writes f2_plan.json next to this file
  python f2_plan.py check    # rebuilds in memory and compares with f2_plan.json
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
V2 = HERE.parent / "v2"
ARCH = HERE.parent.parent / "architectures"
RAW = Path.home() / ".local/state/qwse/lineage-raw/deep_audit_20261121"
STEP0 = Path.home() / ".local/state/qwse/lineage-forensics/step0_20261121T225703Z"
AW_DIR = Path("$QWSE_DATA/QWSE/hf/Qwen__Qwen-AgentWorld-35B-A3B/60d2b0434a53d2e62a7c00a489586815d94ebffb")

PLAN_V2_SHA = "9e676cd4881a396dcca0bdc1786e64220755dc7595e376c277a6ae2342a14f9b"
MODELS = ["base", "q35i", "q36", "aw", "ctl_grpo"]           # the F2 models of plan v2 (Huihui and Sherry are not in F2)
REMOTE = ["base", "q35i", "q36", "ctl_grpo"]
LAYERS = [0, 5, 10, 15, 20, 25, 30, 35, 39]
OFFSETS_D = [0, 64, 128, 192]
SESSIONS = {"A": [0, 5, 10], "B": [15, 20, 25], "C": [30, 35, 39]}
# trees used for identity: saved trees (lineage-raw, covered by its SHA256SUMS) and the Step 0 trees (pinned hashes)
TREES = {"base": RAW / "q35base_tree_cbb34193.json", "q36": RAW / "q36_tree_7da11034.json", "aw": RAW / "aw_tree_60d2b043.json",
         "q35i": STEP0 / "q35i_tree_59d61f3ce65a6d9863b86d2e96597125219dc754.json",
         "ctl_grpo": STEP0 / "ctl_grpo_tree_f171d9e91e59c1cc662682280eb2f8a60ae2f405.json"}
STEP0_SHA = {"q35i": "637346cd77d0064b1d89efec15511e90719460ce30d8dfa30bb69dc18853941c",
             "ctl_grpo": "4b4fd54d414a433f69540287995997e12eef84f9598a9d309613675f06f55e00"}
# inventories taken at another revision: their tree must hold the same LFS objects for every F2 file
INVENTORY_TREES = {"base": RAW / "q35base_tree_0f081307.json", "q36": RAW / "q36_tree_345d467b.json"}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def tree(p):
    return {e["path"]: e for e in json.loads(Path(p).read_text()) if e["path"].endswith(".safetensors")}


def expert(L, d):
    return (37 * L + d) % 256


def build():
    problems = []
    def need(cond, msg):
        if not cond:
            problems.append(msg)
    need(sha(V2 / "plan_v2.json") == PLAN_V2_SHA, "plan_v2.json hash")
    plan = json.loads((V2 / "plan_v2.json").read_text())
    for t, h in STEP0_SHA.items():
        need(sha(TREES[t]) == h, f"step0 tree hash {t}")
    out = {"schema": "qwse-f2-plan-v1", "authorised": False, "source_plan_sha256": PLAN_V2_SHA,
           "layers": LAYERS, "expert_rule": "e = (37*L + d) mod 256, d in {0, 64, 128, 192}",
           "models": {}, "items": [], "sessions": {}, "totals": {}}
    by_model = defaultdict(list)
    for t in MODELS:
        m = plan["models"][t]
        arch_p = ARCH / m["arch"]
        need(sha(arch_p) == m["arch_sha256"], f"arch hash {t}")
        arch = json.loads(arch_p.read_text())
        need(arch["repo"] == m["repo"], f"arch repo {t}")
        tr = tree(TREES[t])
        inv_tr = tree(INVENTORY_TREES[t]) if t in INVENTORY_TREES else None
        if inv_tr is None:
            need(arch["revision"] == m["revision"], f"arch revision {t} {arch['revision']} != {m['revision']}")
        items = [i for i in plan["items"][t] if i["test"] == "F2"]
        need(len(items) == 72, f"{t}: {len(items)} F2 items")
        files = {}
        for i in items:
            L, e, name = i["layer"], i["expert"], i["tensor"]
            comp = "gate_up_proj" if name.endswith("gate_up_proj") else "down_proj"
            need(name == f"model.language_model.layers.{L}.mlp.experts.{comp}", f"{t}: name {name}")
            need(L in LAYERS and e in {expert(L, d) for d in OFFSETS_D}, f"{t}: layer {L} expert {e}")
            a_t = arch["tensors"].get(name)
            need(a_t is not None, f"{t}: {name} not in inventory")
            if a_t is None:
                continue
            shape = [256, 1024, 2048] if comp == "gate_up_proj" else [256, 2048, 512]
            need(a_t["dtype"] == "BF16" and a_t["shape"] == shape and i["shape"] == shape and i["dtype"] == "BF16",
                 f"{t}: {name} dtype/shape {a_t['dtype']} {a_t['shape']}")
            need(a_t["file"] == i["file"], f"{t}: {name} file")
            s_bytes = math.prod(shape[1:]) * 2
            o0, o1 = a_t["offsets"]
            need(o1 - o0 == 256 * s_bytes, f"{t}: {name} tensor length")
            need(i["range"] == [o0 + e * s_bytes, o0 + (e + 1) * s_bytes], f"{t}: {name} expert {e} range")
            f = tr.get(i["file"])
            need(f is not None and (f.get("lfs") or {}).get("oid") and f.get("size"), f"{t}: {i['file']} identity")
            if f is None:
                continue
            need(i["range"][1] <= f["size"], f"{t}: {name} range beyond file")
            if inv_tr is not None:
                g = inv_tr.get(i["file"])
                need(g is not None and g["lfs"]["oid"] == f["lfs"]["oid"] and g["size"] == f["size"],
                     f"{t}: {i['file']} differs between inventory revision and read revision")
            files[i["file"]] = {"lfs_sha256": f["lfs"]["oid"], "size": f["size"]}
            a = i["range"][0]
            logical = ({"gate": [a, a + s_bytes // 2], "up": [a + s_bytes // 2, a + s_bytes]} if comp == "gate_up_proj"
                       else {"down": [a, a + s_bytes]})
            it = {"model": t, "layer": L, "expert": e, "component": comp, "tensor": name, "file": i["file"],
                  "range": i["range"], "bytes": s_bytes, "slice_shape": shape[1:], "logical": logical,
                  "session": next(k for k, v in SESSIONS.items() if L in v)}
            by_model[t].append(it)
            out["items"].append(it)
        if t == "aw":
            for fn, f in files.items():
                p = AW_DIR / fn
                need(p.is_file() and p.stat().st_size == f["size"], f"aw local shard {fn} size")
        out["models"][t] = {"repo": m["repo"], "revision": m["revision"], "arch": m["arch"], "arch_sha256": m["arch_sha256"],
                            "access": "local" if t == "aw" else "network", "files": files,
                            "inventory_revision": arch["revision"]}
    # same layout in every model; no overlap, no adjacency (one request per slice), no duplicate
    keys = {t: sorted((i["layer"], i["expert"], i["component"]) for i in by_model[t]) for t in MODELS}
    need(all(keys[t] == keys["base"] for t in MODELS), "selection differs between models")
    need(len(set(keys["base"])) == 72 and len({(l, e) for l, e, c in keys["base"]}) == 36, "36 experts x 2 slices")
    for t in MODELS:
        ivs = defaultdict(list)
        for i in by_model[t]:
            ivs[i["file"]].append(tuple(i["range"]))
        for f, v in ivs.items():
            v.sort()
            need(all(v[k][1] < v[k + 1][0] for k in range(len(v) - 1)), f"{t}: overlap or adjacency in {f}")
        f1 = [(i["file"], i["range"]) for i in plan["items"][t] if i["test"] == "F1"]
        need(not any(f == i["file"] and r[0] < i["range"][1] and i["range"][0] < r[1] for f, r in f1 for i in by_model[t]),
             f"{t}: F2 overlaps F1")
    # budgets: exact bytes and requests, per model, per session, per layer, per expert, per component
    for s, Ls in SESSIONS.items():
        caps = {t: sum(i["bytes"] for i in by_model[t] if i["layer"] in Ls) for t in MODELS}
        reqs = {t: sum(1 for i in by_model[t] if i["layer"] in Ls) for t in MODELS}
        out["sessions"][s] = {"layers": Ls, "remote_caps_bytes": {t: caps[t] for t in REMOTE},
                              "remote_requests": {t: reqs[t] for t in REMOTE}, "remote_total_bytes": sum(caps[t] for t in REMOTE),
                              "remote_total_requests": sum(reqs[t] for t in REMOTE), "aw_local_bytes": caps["aw"],
                              "aw_local_reads": reqs["aw"]}
    out["totals"] = {
        "per_model_bytes": {t: sum(i["bytes"] for i in by_model[t]) for t in MODELS},
        "per_model_requests": {t: len(by_model[t]) for t in MODELS},
        "remote_bytes": sum(i["bytes"] for t in REMOTE for i in by_model[t]),
        "remote_requests": sum(len(by_model[t]) for t in REMOTE), "head_resolves": sum(len(by_model[t]) for t in REMOTE),
        "aw_local_bytes": sum(i["bytes"] for i in by_model["aw"]), "aw_local_reads": len(by_model["aw"]),
        "per_layer_bytes_per_model": {str(L): sum(i["bytes"] for i in by_model["base"] if i["layer"] == L) for L in LAYERS},
        "per_expert_bytes_per_model": 4194304 + 2097152,
        "per_component_bytes_per_model": dict(Counter({c: sum(i["bytes"] for i in by_model["base"] if i["component"] == c)
                                                       for c in ("gate_up_proj", "down_proj")})),
        "logical_matrices": 108, "physical_slices_per_model": 72, "experts": 36}
    out["problems"] = problems
    return out


def main(cmd):
    plan = build()
    path = HERE / "f2_plan.json"
    text = json.dumps(plan, indent=1, sort_keys=True)
    if cmd == "build":
        path.write_text(text)
    elif cmd == "check":
        if path.read_text() != text:
            raise SystemExit("f2_plan.json differs from a fresh build")
    else:
        raise SystemExit(__doc__)
    print(json.dumps({"problems": plan["problems"], "totals": plan["totals"], "sessions": plan["sessions"]}, indent=1))
    return 1 if plan["problems"] else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else ""))
