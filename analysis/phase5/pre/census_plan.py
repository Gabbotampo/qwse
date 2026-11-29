"""P5-PRE: exact plan (not run) for an F1-like census of the four donors. The tensor list is the frozen F1 selection
(plan_v2.json, 361 small tensors, Qwen3.6 names); offsets come from the donors' safetensors headers (read in P5-PRE).
Donor hashes would be compared with the Qwen3.6 / AgentWorld / Huihui hashes already recorded by F1, so no Qwen3.6
read is needed.

  python census_plan.py HEADERS_DIR OUT_JSON
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN_V2 = HERE.parents[1] / "phase4" / "lineage_forensics" / "v2" / "plan_v2.json"
PLAN_V2_SHA = "9e676cd4881a396dcca0bdc1786e64220755dc7595e376c277a6ae2342a14f9b"
TAGS = ["kat", "sage", "ornith", "huihui_aw"]


def main(hdir, out_json):
    assert hashlib.sha256(PLAN_V2.read_bytes()).hexdigest() == PLAN_V2_SHA
    plan = json.loads(PLAN_V2.read_text())
    ref = [i for i in plan["items"]["q36"] if i["test"] == "F1"]
    assert len(ref) == 361
    out = {"schema": "qwse-p5pre-census-plan-v1", "authorised": False, "source_plan_sha256": PLAN_V2_SHA,
           "compare_with": "tensor_sha256 of q36 / huihui / aw / base / q35i recorded in F1 tensors.jsonl (5705c246…, dcd65d8f…)",
           "models": {}}
    for tag in TAGS:
        hp = Path(hdir) / f"{tag}_headers.json"
        d = json.loads(hp.read_text())
        loc = {}
        for f, h in d["shards"].items():
            base = 8 + h["header_len"]
            for n, v in h["header"].items():
                if n != "__metadata__":
                    loc[n] = (f, base + v["data_offsets"][0], base + v["data_offsets"][1], v["dtype"], v["shape"])
        items, problems = [], []
        for i in ref:
            n = i["tensor"]
            if n not in loc:
                problems.append(f"missing {n}")
                continue
            f, a, b, dt, sh = loc[n]
            if sh != i["shape"]:
                problems.append(f"shape {n} {sh} != {i['shape']}")
            if dt != i["dtype"]:
                problems.append(f"dtype {n} {dt} != {i['dtype']}")
            items.append({"tensor": n, "file": f, "range": [a, b], "dtype": dt, "shape": sh})
        by = {}
        for it in sorted(items, key=lambda x: (x["file"], x["range"][0])):
            by.setdefault(it["file"], []).append(it)
        reqs = []
        for f, its in by.items():
            cur = None
            for it in its:
                a, b = it["range"]
                if cur and a <= cur["b"]:
                    cur["b"] = max(cur["b"], b); cur["n"] += 1
                else:
                    cur = {"file": f, "a": a, "b": b, "n": 1}; reqs.append(cur)
        files = {f: {"lfs_sha256": d["shards"][f]["lfs_sha256"], "size": d["shards"][f]["size"],
                     "header_sha256": d["shards"][f]["header_sha256"]} for f in by}
        out["models"][tag] = {"repo": d["repo"], "revision": d["revision"], "headers_file_sha256": hashlib.sha256(hp.read_bytes()).hexdigest(),
                              "tensors": len(items), "problems": problems, "bytes": sum(r["b"] - r["a"] for r in reqs),
                              "requests": len(reqs), "files": files, "items": items,
                              "requests_list": [[r["file"], r["a"], r["b"]] for r in reqs]}
    out["totals"] = {"bytes": sum(m["bytes"] for m in out["models"].values()),
                     "requests": sum(m["requests"] for m in out["models"].values())}
    Path(out_json).write_text(json.dumps(out, indent=1, sort_keys=True))
    print(json.dumps({t: {k: m[k] for k in ("tensors", "bytes", "requests")} | {"problems": m["problems"][:3], "n_problems": len(m["problems"])}
                      for t, m in out["models"].items()} | {"totals": out["totals"]}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
