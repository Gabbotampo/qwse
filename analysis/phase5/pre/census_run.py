"""P5-PRE F1-like donor census (authorised 2026-11-22). Reads exactly the requests of census_plan.json (361 small
tensors per donor, 4 donors) through the unchanged Phase 4 range client, hashes every tensor and compares the hashes
with those F1 recorded for the reference models (no reference model is read). Donor-to-donor statistics are computed
in memory; nothing but hashes and statistics is written. Thermal guard: start < 80 C, stop >= 90 C; no resume.

  python census_run.py OUT_DIR [--precheck]
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import threading
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
V2 = HERE.parents[1] / "phase4" / "lineage_forensics" / "v2"
sys.path.insert(0, str(V2))
from range_client import Artifact, FatalRange, Session  # noqa: E402

PLAN_SHA = "c4e443e0f2c9c423d87d17d8ea5cc6605ed6e859f881deec66e702499272281e"
CLIENT_SHA = "4ccb7ef64fb3a0e23b279f794cc849598ec35da62848fed0269c65543e1cc8c4"
AUTH = {"kat": (52290816, 122), "sage": (52290816, 122), "ornith": (52290816, 147), "huihui_aw": (52290816, 133)}
TREES = Path.home() / ".local/state/qwse/phase5-pre/trees"
F1 = [Path.home() / ".local/state/qwse/lineage-forensics/f1_20261121T235430Z/tensors.jsonl",
      Path.home() / ".local/state/qwse/lineage-forensics/f1_missing_20261122T092436Z/tensors.jsonl"]
F1_SHA = ["5705c246392eaf50bbf8ebb7387149519f32a7cbd4361432a86f0c1fc747e968",
          "dcd65d8f96b184270071f9b918890afe22e0f470b8512a271bc3129941a6fe5b"]
DONOR_PAIRS = [("sage", "kat"), ("ornith", "kat"), ("ornith", "sage"), ("huihui_aw", "kat"), ("huihui_aw", "sage"), ("huihui_aw", "ornith")]
TCTL_START, TCTL_STOP, RAM_MAX = 80.0, 90.0, 200 * 2**20


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def tctl_path():
    for h in sorted(Path("/sys/class/hwmon").glob("hwmon*")):
        if (h / "name").read_text().strip() == "k10temp":
            for lab in h.glob("temp*_label"):
                if lab.read_text().strip() == "Tctl":
                    return lab.with_name(lab.name.replace("_label", "_input"))
    raise SystemExit("no Tctl")


def rss():
    with open("/proc/self/status") as fh:
        for line in fh:
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) * 1024
    return 0


def bf16(raw):
    return (np.frombuffer(raw, dtype=np.uint16).astype(np.uint32) << 16).view(np.float32)


def stats(a, b):
    xa, xb = bf16(a).astype(np.float64), bf16(b).astype(np.float64)
    nb = float(np.linalg.norm(xb))
    return {"bit_identical": a == b, "equal_elements": float(np.mean(bf16(a) == bf16(b))),
            "rel": float(np.linalg.norm(xa - xb) / nb) if nb > 0 else None,
            "cos": float(xa @ xb / (np.linalg.norm(xa) * nb)) if nb > 0 and np.linalg.norm(xa) > 0 else None}


def main(out, precheck=False):
    assert sha(HERE / "census_plan.json") == PLAN_SHA, "plan hash"
    assert sha(V2 / "range_client.py") == CLIENT_SHA, "client hash"
    for p, h in zip(F1, F1_SHA):
        assert sha(p) == h, f"F1 record changed: {p}"
    plan = json.loads((HERE / "census_plan.json").read_text())
    ref = {}
    for p in F1:
        for line in p.read_text().splitlines():
            r = json.loads(line)
            ref[r["tensor"]] = {m: v["tensor_sha256"] for m, v in r["models"].items()}
    assert len(ref) == 361
    arts, reqs = {}, []
    for tag, m in plan["models"].items():
        assert not m["problems"] and m["tensors"] == 361
        assert (m["bytes"], m["requests"]) == AUTH[tag], (tag, m["bytes"], m["requests"])
        tree = {e["path"]: e for e in json.loads((TREES / f"{m['repo'].replace('/', '_')}_{m['revision']}.json").read_text())}
        for f, ident in m["files"].items():
            e = tree[f]
            assert e["lfs"]["oid"] == ident["lfs_sha256"] and e["size"] == ident["size"], (tag, f)
            arts[(tag, f)] = Artifact(tag, m["repo"], m["revision"], f, ident["lfs_sha256"], ident["size"])
        for f, a, b in m["requests_list"]:
            reqs.append((tag, f, a, b, [i for i in m["items"] if i["file"] == f and a <= i["range"][0] and i["range"][1] <= b]))
        assert sum(len(r[4]) for r in reqs if r[0] == tag) == 361
    print(f"pre-checks OK: plan {PLAN_SHA[:16]}, client {CLIENT_SHA[:16]}, {len(reqs)} requests, "
          f"{sum(v[0] for v in AUTH.values())} B, references from F1 ({len(ref)} tensors)", flush=True)
    if precheck:
        return 0
    tpath = tctl_path()
    tread = lambda: int(tpath.read_text()) / 1000
    c0 = tread()
    assert c0 < TCTL_START, f"Tctl {c0} at start"
    out = Path(out)
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    stop, temps = threading.Event(), []

    def watch():
        while not stop.is_set():
            c = tread()
            temps.append((time.time(), c))
            if c >= TCTL_STOP:
                stop.set()
                return
            time.sleep(2)
    threading.Thread(target=watch, daemon=True).start()
    s = Session(caps={"__total__": sum(v[0] for v in AUTH.values()), **{t: v[0] for t, v in AUTH.items()}})
    raw, status, done, max_rss = {}, "completed", 0, 0
    rec = open(out / "donor_tensors.jsonl", "w")
    # order: by the layer of each request's largest tensor, then donor (as F1), so the four copies of a tensor
    # arrive close together; a tensor's pair statistics are computed and its bytes dropped once all four are in
    def key(r):
        big = max(r[4], key=lambda i: i["range"][1] - i["range"][0])
        m = re.search(r"layers\.(\d+)\.", big["tensor"])
        return (int(m.group(1)) if m else 40, list(AUTH).index(r[0]))
    reqs.sort(key=key)
    pair = open(out / "donor_pairs.jsonl", "w")
    for tag, f, a, b, items in reqs:
        if stop.is_set():
            status = f"stopped: Tctl {max(t for _, t in temps):.1f} C"
            break
        try:
            data = s.fetch(arts[(tag, f)], a, b - 1)
        except FatalRange as e:
            status = f"aborted at {tag} {f} {a}-{b}: {e}"
            break
        for i in items:
            blob = data[i["range"][0] - a: i["range"][1] - a]
            h = hashlib.sha256(blob).hexdigest()
            refs = ref[i["tensor"]]
            row = {"model": tag, "tensor": i["tensor"], "sha256": h, "equal_to": sorted(m for m, v in refs.items() if v == h)}
            rec.write(json.dumps(row) + "\n")
            raw.setdefault(i["tensor"], {})[tag] = blob
            done += 1
            if len(raw[i["tensor"]]) == 4:
                v = raw.pop(i["tensor"])
                pair.write(json.dumps({"tensor": i["tensor"], "pairs": {f"{x}|{y}": stats(v[x], v[y]) for x, y in DONOR_PAIRS}}) + "\n")
        max_rss = max(max_rss, rss())
        if max_rss > RAM_MAX:
            status = f"aborted: RSS {rss()}"
            break
    rec.close()
    pair.close()
    stop.set()
    summ = {"status": status, "tensor_records": done, "expected": 361 * 4, "spent": s.spent, "get_requests": len(s.log),
            "body_bytes_read": s.body_bytes_read, "session_dead": s.dead, "tctl_start": c0,
            "tctl_max": max((t for _, t in temps), default=c0), "tctl_samples": len(temps), "max_rss": max_rss, "incomplete_tensors_dropped": len(raw),
            "plan_sha256": PLAN_SHA, "client_sha256": CLIENT_SHA, "runner_sha256": sha(Path(__file__))}
    (out / "requests.jsonl").write_text("".join(json.dumps(x) + "\n" for x in s.log))
    (out / "summary.json").write_text(json.dumps(summ, indent=1))
    for p in out.iterdir():
        p.chmod(0o600)
    print(json.dumps(summ))
    return 0 if status == "completed" else 1


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if x != "--precheck"]
    raise SystemExit(main(args[0] if args else "/nonexistent", precheck="--precheck" in sys.argv))
