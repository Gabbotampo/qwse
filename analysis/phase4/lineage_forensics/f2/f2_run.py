"""F2 expert-forensics runner (prepared 2026-11-22; NOT authorised).

Reads, for one sub-session (A: layers 0/5/10, B: 15/20/25, C: 30/35/39), the expert slices of f2_plan.json from five
models: Base, Qwen3.5-instruct, Qwen3.6 and GRPO through range_client.Session (HTTP Range), AgentWorld from its local
snapshot. The unit of work is one expert: its 10 slices (5 models x gate_up + down) are read, its 3 logical matrices are
compared, the records are written and fsync'ed, and the bytes are dropped. A stop (thermal guard, RSS, any client
error) discards only the expert in progress, and its bytes are counted as discarded.

It refuses to run a sub-session that is not in AUTHORISED_SESSIONS. That set is empty: only an explicit authorisation
may change it, and the change alters this file's hash.

  python f2_run.py SESSION OUT_DIR [--precheck]
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "v2"))
import f2_metrics as fm  # noqa: E402
import f2_plan  # noqa: E402

AUTHORISED_SESSIONS: frozenset = frozenset()
F2_PLAN_SHA = "c5bed73176965f7cddd52eeaefa97016a16f33f715e86b020c53c6763b1f1f0d"
CLIENT_SHA = "4ccb7ef64fb3a0e23b279f794cc849598ec35da62848fed0269c65543e1cc8c4"
MODELS = ["base", "q35i", "q36", "aw", "ctl_grpo"]
REMOTE = ["base", "q35i", "q36", "ctl_grpo"]
SESSION_CAP = 75497472                          # bytes per model per sub-session (24 slices: 12 x 4 MiB + 12 x 2 MiB)
SESSION_REQUESTS = 24                           # range requests per remote model per sub-session
RAM_MAX = 200 * 2**20
TCTL_START_MAX = 80.0
TCTL_STOP = 90.0


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def rss():
    with open("/proc/self/status") as fh:
        for line in fh:
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) * 1024
    return 0


def expert_groups(plan, session):
    """[(layer, expert), [items in model order, gate_up before down]] in layer order, then expert order."""
    its = [i for i in plan["items"] if i["session"] == session]
    keys = sorted({(i["layer"], i["expert"]) for i in its})
    comp = {"gate_up_proj": 0, "down_proj": 1}
    return [(k, sorted((i for i in its if (i["layer"], i["expert"]) == k),
                       key=lambda i: (MODELS.index(i["model"]), comp[i["component"]]))) for k in keys]


def top_procs(prev):
    """CPU share per process since the previous call (from /proc), top 3; for the thermal record only."""
    now, cur = time.monotonic(), {}
    for p in Path("/proc").iterdir():
        if p.name.isdigit():
            try:
                f = (p / "stat").read_text()
                name = f[f.index("(") + 1:f.rindex(")")]
                v = f[f.rindex(")") + 2:].split()
                cur[p.name] = (name, int(v[11]) + int(v[12]))
            except (OSError, ValueError, IndexError):
                pass
    out = []
    if prev:
        t0, old = prev
        hz, dt = os.sysconf("SC_CLK_TCK"), max(now - t0, 1e-3)
        for pid, (name, ticks) in cur.items():
            if pid in old:
                out.append((round(100 * (ticks - old[pid][1]) / hz / dt, 1), name))
        out.sort(reverse=True)
    return (now, cur), out[:3]


def run(groups, fetch, out: Path, tctl_read, ram_max=RAM_MAX, tctl_stop=TCTL_STOP, sample_every=2.0):
    """Core loop. fetch(item) -> bytes. Returns the accounting dict; writes experts.jsonl and thermal.jsonl in out."""
    stop, temps = threading.Event(), []
    th = open(out / "thermal.jsonl", "w")

    def watch():
        prev, n = None, 0
        while not stop.is_set():
            c = tctl_read()
            temps.append(c)
            row = {"t": time.time(), "tctl": c, "load1": float(Path("/proc/loadavg").read_text().split()[0])}
            if n % 5 == 0:
                prev, row["top_cpu"] = top_procs(prev)
            th.write(json.dumps(row) + "\n")
            th.flush()
            n += 1
            if c >= tctl_stop:
                stop.set()
                return
            time.sleep(sample_every)
    w = threading.Thread(target=watch, daemon=True)
    w.start()
    ex = open(out / "experts.jsonl", "w")
    acc = {"status": "completed", "experts_expected": len(groups), "experts_completed": 0, "matrices_written": 0,
           "received": {m: 0 for m in MODELS}, "processed": {m: 0 for m in MODELS}, "discarded": {m: 0 for m in MODELS},
           "reads": {m: 0 for m in MODELS}, "max_rss_bytes": 0, "stopped_at": None}
    records = []
    for (layer, expert), items in groups:
        if stop.is_set():
            acc["status"] = f"stopped: Tctl reached {max(temps):.1f} C"
            acc["stopped_at"] = {"layer": layer, "expert": expert, "before_first_read": True}
            break
        buf, err = {}, None
        for it in items:
            if stop.is_set():
                err = f"stopped: Tctl reached {max(temps):.1f} C"
                break
            try:
                data = fetch(it)
            except Exception as e:                                    # FatalRange, OSError, AssertionError
                err = f"aborted at {it['model']} L{layer} e{expert} {it['component']}: {type(e).__name__}: {e}"
                break
            acc["received"][it["model"]] += len(data)
            acc["reads"][it["model"]] += 1
            buf[(it["model"], it["component"])] = data
        if err:
            for (m, _c), d in buf.items():
                acc["discarded"][m] += len(d)
            acc["status"] = err
            acc["stopped_at"] = {"layer": layer, "expert": expert, "before_first_read": not buf,
                                 "slices_read_and_discarded": len(buf)}
            break
        recs = []
        for part, comp in (("gate", "gate_up_proj"), ("up", "gate_up_proj"), ("down", "down_proj")):
            raws = {m: fm.logical_parts(buf[(m, comp)], comp)[part] for m in MODELS}
            recs.append(fm.matrix_record(layer, expert, part, raws))
        for r in recs:
            r["slice_sha256"] = {m: {c: hashlib.sha256(buf[(m, c)]).hexdigest() for c in ("gate_up_proj", "down_proj")}
                                 for m in MODELS}
            ex.write(json.dumps(r) + "\n")
        ex.flush()
        os.fsync(ex.fileno())
        for (m, _c), d in buf.items():
            acc["processed"][m] += len(d)
        records += recs
        acc["experts_completed"] += 1
        acc["matrices_written"] += len(recs)
        del buf, recs
        acc["max_rss_bytes"] = max(acc["max_rss_bytes"], rss())
        if acc["max_rss_bytes"] > ram_max:
            acc["status"] = f"aborted: RSS {acc['max_rss_bytes']} > {ram_max}"
            break
    stop.set()
    w.join(timeout=5)
    ex.close()
    th.close()
    acc.update(tctl_max=max(temps) if temps else None, tctl_samples=len(temps))
    if records:
        acc["aggregates"] = {"all": fm.aggregate(records)["all"],
                             "by_layer": fm.aggregate(records, key=lambda r: r["layer"]),
                             "by_expert": fm.aggregate(records, key=lambda r: f"{r['layer']}:{r['expert']}"),
                             "by_part": fm.aggregate(records, key=lambda r: r["part"])}
    return acc


def main(session, out, precheck=False):
    if session not in f2_plan.SESSIONS:
        raise SystemExit(f"unknown session {session}")
    assert sha(HERE / "f2_plan.json") == F2_PLAN_SHA, "f2_plan.json hash mismatch"
    assert sha(HERE.parent / "v2" / "range_client.py") == CLIENT_SHA, "range_client.py hash mismatch"
    fresh = f2_plan.build()                                           # metadata only: inventories, trees, local sizes
    assert not fresh["problems"], fresh["problems"]
    plan = json.loads((HERE / "f2_plan.json").read_text())
    assert json.dumps(fresh, sort_keys=True) == json.dumps(plan, sort_keys=True), "f2_plan.json differs from a fresh build"
    s = plan["sessions"][session]
    assert all(s["remote_caps_bytes"][t] == SESSION_CAP and s["remote_requests"][t] == SESSION_REQUESTS for t in REMOTE)
    assert s["aw_local_bytes"] == SESSION_CAP and s["aw_local_reads"] == SESSION_REQUESTS
    groups = expert_groups(plan, session)
    assert len(groups) == 12 and all(len(g[1]) == 10 for g in groups)
    print(f"pre-checks OK: session {session}, plan {F2_PLAN_SHA[:16]}, client {CLIENT_SHA[:16]}, "
          f"remote {4 * SESSION_CAP} B / {4 * SESSION_REQUESTS} requests, local AW {SESSION_CAP} B")
    if precheck:
        return 0
    if session not in AUTHORISED_SESSIONS:                            # before any network object exists
        raise SystemExit(f"session {session} is not authorised (AUTHORISED_SESSIONS is {sorted(AUTHORISED_SESSIONS)})")
    from range_client import Artifact, Session
    tpath = f2_plan_tctl()
    tread = lambda: int(tpath.read_text()) / 1000
    c0 = tread()
    assert c0 < TCTL_START_MAX, f"Tctl {c0} >= {TCTL_START_MAX} at start"
    out = Path(out)
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    session_obj = Session(caps={"__total__": 4 * SESSION_CAP, **{t: SESSION_CAP for t in REMOTE}})
    arts, local = {}, {"bytes": 0}
    for t in REMOTE:
        m = plan["models"][t]
        for fn, f in m["files"].items():
            arts[(t, fn)] = Artifact(t, m["repo"], m["revision"], fn, f["lfs_sha256"], f["size"])
    req_log = open(out / "requests.jsonl", "w")

    def fetch(it):
        a, b = it["range"]
        if it["model"] == "aw":
            with open(f2_plan.AW_DIR / it["file"], "rb") as fh:
                fh.seek(a)
                data = fh.read(b - a)
            assert len(data) == b - a, "short local read"
            local["bytes"] += len(data)
            assert local["bytes"] <= SESSION_CAP, "local AgentWorld cap"
            return data
        data = session_obj.fetch(arts[(it["model"], it["file"])], a, b - 1)
        req_log.write(json.dumps(session_obj.log[-1]) + "\n")
        req_log.flush()
        return data
    t0 = time.time()
    acc = run(groups, fetch, out, tread)
    req_log.close()
    acc.update(session=session, started=t0, ended=time.time(), tctl_start=c0, caps=session_obj.caps,
               reserved_remote=session_obj.spent, body_bytes_read=session_obj.body_bytes_read,
               get_requests=len(session_obj.log), session_dead=session_obj.dead, local_aw_bytes=local["bytes"],
               plan_sha256=F2_PLAN_SHA, client_sha256=CLIENT_SHA, runner_sha256=sha(Path(__file__)))
    (out / "summary.json").write_text(json.dumps(acc, indent=1))
    for f in out.iterdir():
        os.chmod(f, 0o600)
    print(json.dumps({k: v for k, v in acc.items() if k != "aggregates"}))
    return 0 if acc["status"] == "completed" else 1


def f2_plan_tctl():
    for h in sorted(Path("/sys/class/hwmon").glob("hwmon*")):
        try:
            if (h / "name").read_text().strip() == "k10temp":
                for lab in h.glob("temp*_label"):
                    if lab.read_text().strip() == "Tctl":
                        return lab.with_name(lab.name.replace("_label", "_input"))
        except OSError:
            pass
    raise SystemExit("no k10temp Tctl sensor")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--precheck"]
    if len(args) != 2:
        raise SystemExit(__doc__)
    raise SystemExit(main(args[0], args[1], precheck="--precheck" in sys.argv))
