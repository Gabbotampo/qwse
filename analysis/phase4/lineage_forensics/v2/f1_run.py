"""F1 run (authorised 2026-11-21): census of the 361 small tensors of plan_v2.json in seven models.

Remote reads go only through range_client.Session; AgentWorld is read from the verified local snapshot. Every check
is done before the first request: plan and client hashes, the exact authorised bytes and request counts per model,
artefact identity (saved trees and step 0 trees), and the local snapshot's file sizes. Tensor bytes are kept in memory
only until the same tensor has arrived from all seven models; nothing but hashes and statistics is written.

  python f1_run.py STEP0_DIR OUT_DIR [--precheck] [--only-missing]

--only-missing (authorised 2026-11-22): read only the 65 tensors the second session (f1_20261121T235430Z, stopped by
the thermal guard) did not complete, in all seven models, with caps equal to exactly their bytes and request counts.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import threading
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from range_client import Artifact, FatalRange, Session  # noqa: E402

PLAN_SHA = "9e676cd4881a396dcca0bdc1786e64220755dc7595e376c277a6ae2342a14f9b"
CLIENT_SHA = "4ccb7ef64fb3a0e23b279f794cc849598ec35da62848fed0269c65543e1cc8c4"
AUTH = {"base": (52300416, 61), "q35i": (52300416, 61), "q36": (52290816, 101), "huihui": (52290816, 101),
        "ctl_grpo": (52290816, 132), "ctl_sherry": (52640512, 82)}
AUTH_TOTAL = (314113792, 538)
AW_LOCAL_MAX = 52290816
AW_DIR = Path("$QWSE_DATA/QWSE/hf/Qwen__Qwen-AgentWorld-35B-A3B/60d2b0434a53d2e62a7c00a489586815d94ebffb")
RAW = Path.home() / ".local/state/qwse/lineage-raw/deep_audit_20261121"
SAVED_TREES = {"base": "q35base_tree_cbb34193.json", "q36": "q36_tree_7da11034.json", "huihui": "huihui_tree_7bb481a7.json",
               "aw": "aw_tree_60d2b043.json"}
ORDER = ["base", "q35i", "q36", "aw", "huihui", "ctl_grpo", "ctl_sherry"]
PAIRS = [("aw", "q36"), ("aw", "base"), ("q36", "base"), ("ctl_grpo", "q36"), ("ctl_sherry", "q36"), ("aw", "ctl_grpo"),
         ("aw", "ctl_sherry"), ("q35i", "base"), ("q35i", "q36"), ("aw", "q35i"), ("huihui", "q36")]
RAM_MAX = 200 * 2**20
TCTL_STOP = 90.0
MISSING_FROM = Path.home() / ".local/state/qwse/lineage-forensics/f1_20261121T235430Z"
MISSING_TENSORS_SHA = "5705c246392eaf50bbf8ebb7387149519f32a7cbd4361432a86f0c1fc747e968"
MISSING_COUNT = 65
AUTH_MISSING = {"base": (9082304, 13), "q35i": (9082304, 13), "q36": (9080704, 27), "huihui": (9080704, 27),
                "ctl_grpo": (9080704, 24), "ctl_sherry": (9149568, 16)}
AUTH_MISSING_TOTAL = (54556288, 120)
AW_MISSING_MAX = 9080704


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def tctl_path():
    for h in sorted(Path("/sys/class/hwmon").glob("hwmon*")):
        try:
            if (h / "name").read_text().strip() == "k10temp":
                for lab in h.glob("temp*_label"):
                    if lab.read_text().strip() == "Tctl":
                        return lab.with_name(lab.name.replace("_label", "_input"))
        except OSError:
            pass
    raise SystemExit("no k10temp Tctl sensor")


def rss():
    for line in open("/proc/self/status"):
        if line.startswith("VmRSS:"):
            return int(line.split()[1]) * 1024
    return 0


def merged_f1(items):
    by = {}
    for i in items:
        by.setdefault(i["file"], []).append(i)
    reqs = []
    for f, its in by.items():
        its.sort(key=lambda x: x["range"][0])
        cur = None
        for i in its:
            a, b = i["range"]
            if cur and a <= cur["b"]:
                cur["b"] = max(cur["b"], b)
                cur["tensors"].append(i)
            else:
                cur = {"file": f, "a": a, "b": b, "tensors": [i]}
                reqs.append(cur)
    return reqs


def decode(raw, dtype):
    if dtype == "BF16":
        return (np.frombuffer(raw, dtype=np.uint16).astype(np.uint32) << 16).view(np.float32)
    if dtype == "F32":
        return np.frombuffer(raw, dtype=np.float32)
    raise ValueError(dtype)


def bf16_bits_rne(x32):
    u = x32.view(np.uint32)
    return ((u + 0x7FFF + ((u >> 16) & 1)) >> 16).astype(np.uint16)


def bf16_bits_trunc(x32):
    return (x32.view(np.uint32) >> 16).astype(np.uint16)


def compare(a, b):
    """a, b: dicts with raw bytes, dtype, shape. Statistics of a against reference b."""
    out = {"dtypes": [a["dtype"], b["dtype"]], "shape_equal": a["shape"] == b["shape"]}
    if not out["shape_equal"]:
        return out
    xa, xb = decode(a["raw"], a["dtype"]), decode(b["raw"], b["dtype"])
    out["bit_identical"] = a["dtype"] == b["dtype"] and a["raw"] == b["raw"]
    if a["dtype"] != b["dtype"]:
        f32, bf = (xa, b["raw"]) if a["dtype"] == "F32" else (xb, a["raw"])
        bfb = np.frombuffer(bf, dtype=np.uint16)
        out["f32_vs_bf16"] = {"equal_after_rne": float(np.mean(bf16_bits_rne(f32) == bfb)),
                              "equal_after_trunc": float(np.mean(bf16_bits_trunc(f32) == bfb))}
    da, db = xa.astype(np.float64), xb.astype(np.float64)
    d = da - db
    nb, na = float(np.linalg.norm(db)), float(np.linalg.norm(da))
    out["equal_elements"] = float(np.mean(xa == xb))
    out["cos"] = float(da @ db / (na * nb)) if na > 0 and nb > 0 else None
    out["rel"] = float(np.linalg.norm(d) / nb) if nb > 0 else None
    ad = np.abs(d)
    out["absdiff_q"] = {q: float(np.quantile(ad, p)) for q, p in (("p50", .5), ("p90", .9), ("p99", .99), ("max", 1.0))}
    ref = np.abs(db)
    ulp = np.where(ref > 0, np.exp2(np.floor(np.log2(np.where(ref > 0, ref, 1.0))) - 7), 2.0 ** -133)
    out["within_1_bf16_ulp"] = float(np.mean(ad <= ulp))
    return out


def main(step0, out):
    out = Path(out)
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    log = open(out / "run.log", "w")
    say = lambda m: (log.write(f"{time.strftime('%FT%TZ', time.gmtime())} {m}\n"), log.flush(), print(m, flush=True))
    # ---------------- integrity before anything else
    assert sha(HERE / "plan_v2.json") == PLAN_SHA, "plan_v2.json hash mismatch"
    assert sha(HERE / "range_client.py") == CLIENT_SHA, "range_client.py hash mismatch"
    plan = json.loads((HERE / "plan_v2.json").read_text())
    trees = {t: {e["path"]: e for e in json.loads((RAW / f).read_text()) if e["path"].endswith(".safetensors")}
             for t, f in SAVED_TREES.items()}
    step0 = Path(step0)
    for t in ("q35i", "ctl_grpo", "ctl_sherry"):
        rev = plan["models"][t]["revision"]
        trees[t] = {e["path"]: e for e in json.loads((step0 / f"{t}_tree_{rev}.json").read_text()) if e["path"].endswith(".safetensors")}
    reqs, arts = {}, {}
    for t in ORDER:
        items = [i for i in plan["items"][t] if i["test"] == "F1"]
        assert len(items) == 361, (t, len(items))
        reqs[t] = merged_f1(items)
        nbytes, nreq = sum(r["b"] - r["a"] for r in reqs[t]), len(reqs[t])
        if t == "aw":
            assert nbytes <= AW_LOCAL_MAX, (t, nbytes)
        else:
            assert (nbytes, nreq) == AUTH[t], (t, nbytes, nreq, AUTH[t])
        for r in reqs[t]:
            e = trees[t].get(r["file"])
            assert e and (e.get("lfs") or {}).get("oid") and e.get("size"), (t, r["file"], "identity missing")
            assert r["b"] <= e["size"], (t, r["file"], "range beyond file")
            if t != "aw":
                arts[(t, r["file"])] = Artifact(t, plan["models"][t]["repo"], plan["models"][t]["revision"], r["file"],
                                                e["lfs"]["oid"], e["size"])
    assert (sum(AUTH[t][0] for t in AUTH), sum(AUTH[t][1] for t in AUTH)) == AUTH_TOTAL
    for f in {r["file"] for r in reqs["aw"]}:
        p = AW_DIR / f
        assert p.is_file() and p.stat().st_size == trees["aw"][f]["size"], ("local AgentWorld shard", f)
    say(f"pre-checks OK: plan {PLAN_SHA[:16]}, client {CLIENT_SHA[:16]}, remote {AUTH_TOTAL}, local AW <= {AW_LOCAL_MAX}")
    auth, aw_max = AUTH, AW_LOCAL_MAX
    names = {i["tensor"] for i in plan["items"]["base"] if i["test"] == "F1"}
    if ONLY_MISSING:
        assert sha(MISSING_FROM / "tensors.jsonl") == MISSING_TENSORS_SHA, "previous tensors.jsonl hash mismatch"
        names = names - {json.loads(x)["tensor"] for x in (MISSING_FROM / "tensors.jsonl").read_text().splitlines()}
        assert len(names) == MISSING_COUNT, len(names)
        for t in ORDER:
            reqs[t] = merged_f1([i for i in plan["items"][t] if i["test"] == "F1" and i["tensor"] in names])
            nbytes, nreq = sum(r["b"] - r["a"] for r in reqs[t]), len(reqs[t])
            if t == "aw":
                assert nbytes == AW_MISSING_MAX, (t, nbytes)
            else:
                assert (nbytes, nreq) == AUTH_MISSING[t], (t, nbytes, nreq, AUTH_MISSING[t])
            assert all((t, r["file"]) in arts for r in reqs[t]) or t == "aw"
        assert (sum(AUTH_MISSING[t][0] for t in AUTH_MISSING), sum(AUTH_MISSING[t][1] for t in AUTH_MISSING)) == AUTH_MISSING_TOTAL
        auth, aw_max = AUTH_MISSING, AW_MISSING_MAX
        say(f"only missing: {len(names)} tensors, remote {AUTH_MISSING_TOTAL}, local AW <= {AW_MISSING_MAX}")
    if PRECHECK:
        say("precheck only: no request made")
        return 0
    # ---------------- monitors
    tpath = tctl_path()
    temps, stop = [], threading.Event()

    def watch():
        while not stop.is_set():
            c = int(tpath.read_text()) / 1000
            temps.append(c)
            if c >= TCTL_STOP:
                stop.set()
            time.sleep(2)
    c0 = int(tpath.read_text()) / 1000
    assert c0 < 80, f"Tctl {c0} >= 80 at start"
    threading.Thread(target=watch, daemon=True).start()
    session = Session(caps={"__total__": sum(auth[t][0] for t in auth), **{t: auth[t][0] for t in auth}})
    # ---------------- schedule: global order by the layer of each request's largest tensor
    def key(r):
        big = max(r["tensors"], key=lambda i: i["range"][1] - i["range"][0])
        m = re.search(r"layers\.(\d+)\.", big["tensor"])
        return (int(m.group(1)) if m else 40, ORDER.index(r["model"]))
    queue = [dict(r, model=t) for t in ORDER for r in reqs[t]]
    queue.sort(key=key)
    buf, done, local_read, max_rss, results = {}, 0, 0, 0, open(out / "tensors.jsonl", "w")
    status = "completed"
    for r in queue:
        if stop.is_set():
            status = f"stopped: Tctl reached {max(temps):.1f} C"
            break
        t = r["model"]
        try:
            if t == "aw":
                with open(AW_DIR / r["file"], "rb") as fh:
                    fh.seek(r["a"])
                    data = fh.read(r["b"] - r["a"])
                assert len(data) == r["b"] - r["a"]
                local_read += len(data)
                assert local_read <= aw_max
            else:
                data = session.fetch(arts[(t, r["file"])], r["a"], r["b"] - 1)
        except (FatalRange, AssertionError, OSError) as e:
            status = f"aborted at {t} {r['file']} {r['a']}-{r['b']}: {e}"
            break
        for i in r["tensors"]:
            raw = data[i["range"][0] - r["a"]: i["range"][1] - r["a"]]
            buf.setdefault(i["tensor"], {})[t] = {"raw": raw, "dtype": i["dtype"], "shape": i["shape"]}
        del data
        for n in [n for n, v in buf.items() if len(v) == len(ORDER)]:
            v = buf.pop(n)
            rec = {"tensor": n, "models": {m: {"dtype": v[m]["dtype"], "shape": v[m]["shape"],
                                               "tensor_sha256": hashlib.sha256(v[m]["raw"]).hexdigest()} for m in ORDER},
                   "pairs": {f"{a}|{b}": compare(v[a], v[b]) for a, b in PAIRS}}
            results.write(json.dumps(rec) + "\n")
            done += 1
        max_rss = max(max_rss, rss())
        if max_rss > RAM_MAX:
            status = f"aborted: RSS {max_rss} > {RAM_MAX}"
            break
    stop.set()
    results.close()
    summary = {"status": status, "tensors_completed": done, "tensors_expected": len(names),
               "remote_bytes_read": session.spent.get("__total__", 0), "remote_bytes_by_model": {k: v for k, v in session.spent.items() if k != "__total__"},
               "remote_requests_ok": len(session.log), "local_aw_bytes_read": local_read, "caps": session.caps,
               "max_rss_bytes": max_rss, "tctl_start": c0, "tctl_max": max(temps) if temps else c0,
               "tctl_samples": len(temps), "session_dead": session.dead, "buffered_incomplete": len(buf),
               "plan_sha256": PLAN_SHA, "client_sha256": CLIENT_SHA, "only_missing": ONLY_MISSING}
    (out / "requests.jsonl").write_text("".join(json.dumps(x) + "\n" for x in session.log))
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    for f in out.iterdir():
        os.chmod(f, 0o600)
    say(json.dumps(summary))
    return 0 if status == "completed" else 1


PRECHECK = "--precheck" in sys.argv
ONLY_MISSING = "--only-missing" in sys.argv

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a not in ("--precheck", "--only-missing")]
    raise SystemExit(main(args[0], args[1]))
