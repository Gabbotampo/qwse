"""F1 accounting audit (2026-11-22): recomputes, from the session records only, what each F1 session reserved,
received, processed, discarded and re-read. No network, no weight file is opened.

  python f1_accounting.py OUT_JSON
"""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
V2 = HERE.parent / "v2"
STATE = Path.home() / ".local/state/qwse/lineage-forensics"
SESSIONS = {"s1_aborted": "f1_20261121T231512Z", "s2_thermal_stop": "f1_20261121T235430Z",
            "s3_only_missing": "f1_missing_20261122T092436Z"}
ORDER = ["base", "q35i", "q36", "aw", "huihui", "ctl_grpo", "ctl_sherry"]
AUTH = {"base": (52300416, 61), "q35i": (52300416, 61), "q36": (52290816, 101), "huihui": (52290816, 101),
        "ctl_grpo": (52290816, 132), "ctl_sherry": (52640512, 82)}
AW_LOCAL_MAX = 52290816


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def merged(items):
    """Same merging rule as f1_run.merged_f1: adjacent or overlapping ranges in one file become one request."""
    by, out = defaultdict(list), []
    for i in items:
        by[i["file"]].append(i)
    for f, its in by.items():
        its.sort(key=lambda x: x["range"][0])
        cur = None
        for i in its:
            a, b = i["range"]
            if cur and a <= cur["b"]:
                cur["b"] = max(cur["b"], b)
                cur["tensors"].append(i["tensor"])
            else:
                cur = {"file": f, "a": a, "b": b, "tensors": [i["tensor"]]}
                out.append(cur)
    return out


def union_len(ivs):
    tot, cur = 0, None
    for a, b in sorted(ivs):
        if cur and a <= cur[1]:
            cur[1] = max(cur[1], b)
        else:
            if cur:
                tot += cur[1] - cur[0]
            cur = [a, b]
    return tot + (cur[1] - cur[0] if cur else 0)


def main(out_json):
    plan = json.loads((V2 / "plan_v2.json").read_text())
    items = {t: [i for i in plan["items"][t] if i["test"] == "F1"] for t in ORDER}
    tensor_iv = {t: {i["tensor"]: (i["file"], i["range"][0], i["range"][1]) for i in items[t]} for t in ORDER}
    names = set(tensor_iv["base"])
    rep = {"plan_sha256": sha(V2 / "plan_v2.json"), "sessions": {}}
    recs, reads = {}, {}                       # per session: tensor names written; per model list of (file, a, b) read
    for tag, d in SESSIONS.items():
        p = STATE / d
        summ = json.loads((p / "summary.json").read_text())
        log = [json.loads(x) for x in (p / "requests.jsonl").read_text().splitlines()]
        tens = [json.loads(x)["tensor"] for x in (p / "tensors.jsonl").read_text().splitlines()]
        recs[tag] = tens
        r = defaultdict(list)
        for x in log:
            r[x["model"]].append((x["path"], x["range"][0], x["range"][1] + 1))
        reads[tag] = r
        rep["sessions"][tag] = {
            "dir": d, "files_sha256": {f.name: sha(f) for f in sorted(p.iterdir())},
            "status": summ["status"], "client_sha256": summ["client_sha256"],
            "summary_remote_bytes_read (reserved)": summ["remote_bytes_read"],
            "received_remote_bytes": sum(x["bytes"] for x in log),
            "received_by_model": dict(Counter({m: sum(x["bytes"] for x in log if x["model"] == m) for m in ORDER if m != "aw"})),
            "get_requests": len(log), "get_by_repo": dict(Counter(x["repo"] for x in log)),
            "local_aw_bytes": summ["local_aw_bytes_read"], "tensors_written": len(tens),
            "tensors_written_unique": len(set(tens)), "buffered_incomplete_discarded": summ["buffered_incomplete"],
            "log_bytes_equal_ranges": all(x["bytes"] == x["range"][1] - x["range"][0] + 1 for x in log),
            "duplicate_ranges_in_session": sum(c - 1 for c in Counter((x["model"], x["path"], tuple(x["range"])) for x in log).values()),
        }
    # HEAD resolves: one per accepted GET, plus the HEAD that s1 made without any GET (the summary says aborted on redirect)
    for tag in SESSIONS:
        s = rep["sessions"][tag]
        s["head_requests"] = s["get_requests"] + (1 if tag == "s1_aborted" else 0)
    # AW local reads: replay the s2 schedule (the runner's own order) up to its stop point; s3 reads all its AW items
    sys.path.insert(0, str(V2))
    import re
    def key(r):
        big = max(r["tensors"], key=lambda n: tensor_iv[r["model"]][n][2] - tensor_iv[r["model"]][n][1])
        m = re.search(r"layers\.(\d+)\.", big)
        return (int(m.group(1)) if m else 40, ORDER.index(r["model"]))
    q2 = sorted([dict(r, model=t) for t in ORDER for r in merged(items[t])], key=key)
    log2 = [json.loads(x) for x in (STATE / SESSIONS["s2_thermal_stop"] / "requests.jsonl").read_text().splitlines()]
    k, stop = 0, None
    for n, r in enumerate(q2):
        if r["model"] == "aw":
            continue
        if k < len(log2) and (log2[k]["model"], log2[k]["path"], log2[k]["range"]) == (r["model"], r["file"], [r["a"], r["b"] - 1]):
            k += 1
        else:
            stop = n
            break
    for r in q2[:stop]:
        if r["model"] == "aw":
            reads["s2_thermal_stop"]["aw"].append((r["file"], r["a"], r["b"]))
    missing = names - set(recs["s2_thermal_stop"])
    for r in merged([i for i in items["aw"] if i["tensor"] in missing]):
        reads["s3_only_missing"]["aw"].append((r["file"], r["a"], r["b"]))
    rep["s2_replay"] = {"remote_matched_in_order": k, "remote_logged": len(log2), "first_unprocessed_queue_item": stop,
                        "queue_items": len(q2), "aw_local_reads": sum(1 for r in q2[:stop] if r["model"] == "aw"),
                        "aw_local_bytes_replayed": sum(r["b"] - r["a"] for r in q2[:stop] if r["model"] == "aw")}
    rep["s3_aw_local_reads"] = len(reads["s3_only_missing"]["aw"])
    # per model: transferred, unique, duplicate, processed, discarded
    done2, done3 = set(recs["s2_thermal_stop"]), set(recs["s3_only_missing"])
    per = {}
    for t in ORDER:
        def tens_bytes(ns):
            return sum(tensor_iv[t][n][2] - tensor_iv[t][n][1] for n in ns)
        byfile = defaultdict(list)
        for tag in ("s2_thermal_stop", "s3_only_missing"):
            for f, a, b in reads[tag][t]:
                byfile[f].append((a, b))
        transferred = sum(b - a for f, a, b in reads["s2_thermal_stop"][t] + reads["s3_only_missing"][t])
        unique = sum(union_len(v) for v in byfile.values())
        # bytes read in s2 that belong to tensors s2 did not write (discarded at the stop)
        s2iv = defaultdict(list)
        for f, a, b in reads["s2_thermal_stop"][t]:
            s2iv[f].append((a, b))
        def covered(n):
            f, a, b = tensor_iv[t][n]
            return sum(max(0, min(b, y) - max(a, x)) for x, y in s2iv[f])
        discarded = sum(covered(n) for n in missing)
        partial = {n: covered(n) for n in missing if covered(n)}
        per[t] = {"cap_bytes": AUTH[t][0] if t in AUTH else AW_LOCAL_MAX, "cap_requests": AUTH[t][1] if t in AUTH else None,
                  "s2_bytes": sum(b - a for f, a, b in reads["s2_thermal_stop"][t]),
                  "s3_bytes": sum(b - a for f, a, b in reads["s3_only_missing"][t]),
                  "transferred": transferred, "unique": unique, "duplicated_between_sessions": transferred - unique,
                  "all_361_tensor_bytes": tens_bytes(names), "processed_s2": tens_bytes(done2), "processed_s3": tens_bytes(done3),
                  "discarded_s2": discarded, "tensors_partly_read_in_s2": len(partial),
                  "s2_requests": len(reads["s2_thermal_stop"][t]), "s3_requests": len(reads["s3_only_missing"][t])}
        per[t]["excess_over_cap"] = per[t]["transferred"] - per[t]["cap_bytes"]
    rep["per_model"] = per
    rep["integrity"] = {"s2_unique_names": len(done2), "s3_unique_names": len(done3), "overlap_s2_s3": len(done2 & done3),
                        "union": len(done2 | done3), "union_equals_plan": (done2 | done3) == names,
                        "s3_equals_missing_after_s2": done3 == missing,
                        "discarded_tensor_names_from_s2": sorted({n for t in ORDER for n in missing
                                                                  if any(tensor_iv[t][n][0] == f and min(tensor_iv[t][n][2], y) > max(tensor_iv[t][n][1], x)
                                                                         for f, x, y in reads["s2_thermal_stop"][t])})}
    Path(out_json).write_text(json.dumps(rep, indent=1))
    print(json.dumps({k: v for k, v in rep.items() if k != "integrity"} | {"integrity_counts": {k: v for k, v in rep["integrity"].items() if k != "discarded_tensor_names_from_s2"}, "discarded_tensors": len(rep["integrity"]["discarded_tensor_names_from_s2"])}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
