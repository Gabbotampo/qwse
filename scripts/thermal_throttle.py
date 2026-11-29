"""Thermal duty-cycle controller for one QWSE run scope (Phase 4, 2026-11-24; operating point "P4" beside the
CPUQuota point P2 of PHASE4_THERMAL_FEASIBILITY_AUDIT.md §4).

The frozen thermal guard (scripts/thermal_guard.py) and its thresholds are unchanged and stay in charge of stopping
a run. This controller only keeps the run's own scope below them: it freezes the scope's cgroup (cgroup.freeze, the
user's own delegated cgroup; no other process is touched) when k10temp Tctl reaches FREEZE, and thaws it when Tctl
falls to THAW. The engine's configuration is untouched (threads, devices, cache): only wall time changes. Frozen
intervals count against the harnesses' wall-time limits, which is recorded (freeze seconds) for the report.

  python scripts/thermal_throttle.py UNIT.scope OUT_JSON [--freeze 90] [--thaw 80] [--interval 0.2]

Waits up to 10 min for the scope to appear, ends when it is gone; always thaws before exiting.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import subprocess
import sys
import time


def tctl_path():
    for h in glob.glob("/sys/class/hwmon/hwmon*"):
        try:
            if open(f"{h}/name").read().strip() == "k10temp":
                for i in range(1, 10):
                    lab = f"{h}/temp{i}_label"
                    if os.path.exists(lab) and open(lab).read().strip() == "Tctl":
                        return f"{h}/temp{i}_input"
        except OSError:
            pass
    raise SystemExit("k10temp Tctl not found")


def cgroup_of(unit):
    r = subprocess.run(["systemctl", "--user", "show", "-p", "ControlGroup", "--value", unit],
                       capture_output=True, text=True)
    cg = r.stdout.strip()
    return f"/sys/fs/cgroup{cg}" if cg else None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("unit")
    ap.add_argument("out")
    ap.add_argument("--freeze", type=float, default=90.0)
    ap.add_argument("--thaw", type=float, default=80.0)
    ap.add_argument("--interval", type=float, default=0.2)
    a = ap.parse_args(argv)
    if not a.thaw < a.freeze < 95.0:
        raise SystemExit("need thaw < freeze < 95 (below the guard's stop levels)")
    sensor = tctl_path()
    t_start = time.monotonic()
    cg = None
    while time.monotonic() - t_start < 600:
        cg = cgroup_of(a.unit)
        if cg and os.path.exists(f"{cg}/cgroup.freeze"):
            break
        time.sleep(0.5)
    else:
        raise SystemExit(f"{a.unit} did not appear")
    rec = {"unit": a.unit, "cgroup": cg, "freeze_c": a.freeze, "thaw_c": a.thaw, "interval_s": a.interval,
           "freezes": 0, "frozen_s": 0.0, "max_c": 0.0, "max_c_while_frozen": 0.0, "events": []}
    frozen, t_frozen = False, 0.0
    t0 = time.monotonic()

    def setf(v):
        with open(f"{cg}/cgroup.freeze", "w") as fh:
            fh.write("1" if v else "0")

    try:
        while os.path.exists(f"{cg}/cgroup.freeze"):
            c = int(open(sensor).read()) / 1000.0
            rec["max_c"] = max(rec["max_c"], c)
            now = time.monotonic()
            if not frozen and c >= a.freeze:
                setf(True)
                frozen, t_frozen = True, now
                rec["freezes"] += 1
                if len(rec["events"]) < 2000:
                    rec["events"].append([round(now - t0, 1), "freeze", c])
            elif frozen:
                rec["max_c_while_frozen"] = max(rec["max_c_while_frozen"], c)
                if c <= a.thaw:
                    setf(False)
                    frozen = False
                    rec["frozen_s"] += now - t_frozen
                    if len(rec["events"]) < 2000:
                        rec["events"].append([round(now - t0, 1), "thaw", c])
            time.sleep(a.interval)
    except (OSError, ValueError) as exc:
        rec["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        if frozen:
            try:
                setf(False)
            except OSError:
                pass
            rec["frozen_s"] += time.monotonic() - t_frozen
        rec["elapsed_s"] = round(time.monotonic() - t0, 1)
        rec["frozen_s"] = round(rec["frozen_s"], 1)
        with open(a.out, "w") as fh:
            json.dump(rec, fh, indent=1)
    print(json.dumps({k: v for k, v in rec.items() if k != "events"}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
