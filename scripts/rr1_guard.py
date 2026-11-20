"""Guard for one reproducible-baseline suite (Phase 4, 2026-11-18). Runs beside the suite and:

1. verifies that the protocol was really applied, from the engine's own startup line:
   janas-server log or janas-bench report must say "expert cache <EXPECT> GiB", and must NOT say
   "experts loading in the background" (JANAS_WARM=0: no profile warm-up). A server log older than the suite's
   start is ignored. Each server start is checked (a suite may start several servers).
2. watches memory: MemAvailable below 1 GiB for 60 s in a row, or system swap growth above SWAP_LIMIT GiB since
   the start, stops the suite's own systemd scope (and nothing else).
3. (2026-11-20) watches for heavy foreign applications (browsers, Discord, Electron apps, Steam, LM Studio; names in
   RR1_FOREIGN, matched exactly against the process name): if one appears during the suite, the measurement is
   contaminated, so the suite's own scope is stopped and the reason recorded as "contaminated" (nothing else is
   touched; the foreign program is never stopped).
4. writes its findings to <out>/<name>.guard.json (never overwritten) and exits when the scope is gone.

  python scripts/rr1_guard.py NAME SCOPE_UNIT EXPECT_GIB LOG_GLOB [LOG_GLOB ...]
"""
from __future__ import annotations

import glob
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

GiB = 2 ** 30
SWAP_LIMIT = float(os.environ.get("RR1_SWAP_LIMIT_GIB", "6.0"))
FOREIGN = os.environ.get("RR1_FOREIGN", "librewolf firefox chrome chromium Discord discord electron steam lm-studio "
                         "lmstudio thunderbird").split()


def foreign_running() -> list[str]:
    found = []
    for n in FOREIGN:
        r = subprocess.run(["pgrep", "-x", n], capture_output=True, text=True)
        if r.stdout.strip():
            found.append(n)
    return found
# since 2026-11-20 the records go to the run's PRIVATE directory (docs/phase4/PHASE4_PRIVATE_RUN_RECORDS.md), never
# to a default inside the repository: QWSE_MEASURE_OUT is required and verified
OUT = Path(os.environ["QWSE_MEASURE_OUT"]) if os.environ.get("QWSE_MEASURE_OUT") else None


def meminfo():
    m = {}
    for line in open("/proc/meminfo"):
        k, v = line.split(":", 1)
        m[k] = int(v.split()[0]) * 1024
    return m


def active(unit):
    return subprocess.run(["systemctl", "--user", "is-active", "--quiet", unit]).returncode == 0


def main() -> int:
    name, unit, expect, globs = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4:]
    os.umask(0o077)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import qwse_private
    if OUT is None:
        raise SystemExit("QWSE_MEASURE_OUT must name the run's private record directory")
    try:
        qwse_private.check_dir(OUT)
    except qwse_private.RecordError as e:
        raise SystemExit(f"record directory refused: {e}")
    out = OUT / f"{name}.guard.json"
    if out.exists():
        raise SystemExit(f"{out} exists")
    t0 = time.time()
    m0 = meminfo()
    swap0 = m0["SwapTotal"] - m0["SwapFree"]
    rec = {"name": name, "unit": unit, "expect_cache_gib": expect, "started": time.strftime("%F %T"),
           "server_starts": [], "violations": [], "stopped_by_guard": False, "min_mem_available_gib": None,
           "max_swap_growth_gib": 0.0}
    checked: dict[str, int] = {}
    low_since = None
    # the scope may take a while to appear: since 2026-11-20 it starts only after the thermal wrapper's preflight,
    # which may wait up to 900 s for the CPU to cool, and after its guard is armed (up to 30 s)
    for _ in range(960):
        if active(unit):
            break
        if (OUT / f"{name}.scope_exit").exists():      # the thermal wrapper's scope already ended (or never started)
            break
        time.sleep(1)
    while active(unit):
        m = meminfo()
        avail, growth = m["MemAvailable"], (m["SwapTotal"] - m["SwapFree"] - swap0)
        rec["min_mem_available_gib"] = round(min(avail / GiB, rec["min_mem_available_gib"] or 1e9), 2)
        rec["max_swap_growth_gib"] = round(max(growth / GiB, rec["max_swap_growth_gib"]), 2)
        reason = None
        if avail < GiB:
            low_since = low_since or time.time()
            if time.time() - low_since >= 60:
                reason = f"MemAvailable below 1 GiB for 60 s ({avail / GiB:.2f} GiB)"
        else:
            low_since = None
        if growth / GiB > SWAP_LIMIT:
            reason = f"swap growth {growth / GiB:.2f} GiB above {SWAP_LIMIT} GiB"
        fg = foreign_running()
        if fg:
            reason = "contaminated: foreign application running: " + " ".join(fg)
        for g in globs:
            for f in glob.glob(g):
                try:
                    if os.path.getmtime(f) < t0:
                        continue
                    text = open(f, errors="replace").read()
                except OSError:
                    continue
                starts = [mm.start() for mm in re.finditer(r"expert cache [0-9.]+ GiB", text)]
                for pos in starts:
                    key = f"{f}:{pos}"
                    if checked.get(key):
                        continue
                    line = text[max(0, text.rfind("\n", 0, pos)) + 1: text.find("\n", pos)]
                    got = float(re.search(r"expert cache ([0-9.]+) GiB", line).group(1))
                    warm = "experts loading in the background" in line
                    ok = abs(got - expect) < 0.05 and not warm
                    rec["server_starts"].append({"file": f, "cache_gib": got, "warm_loading": warm, "ok": ok,
                                                 "seen": time.strftime("%F %T")})
                    checked[key] = 1
                    if not ok:
                        reason = f"protocol not applied: cache {got} GiB (expected {expect}), warm {warm}"
        if reason and not rec["stopped_by_guard"]:
            rec["violations"].append({"t": time.strftime("%F %T"), "reason": reason})
            rec["stopped_by_guard"] = True
            subprocess.run(["systemctl", "--user", "kill", "--signal=TERM", unit])
            out.write_text(json.dumps(rec, indent=1))
        time.sleep(5)
    rec["ended"] = time.strftime("%F %T")
    if not rec["server_starts"]:
        rec["violations"].append({"t": rec["ended"], "reason": "no engine startup line seen: protocol unverified"})
    out.write_text(json.dumps(rec, indent=1))
    print(json.dumps({k: rec[k] for k in ("name", "stopped_by_guard", "violations", "min_mem_available_gib",
                                          "max_swap_growth_gib")} | {"starts": len(rec["server_starts"])}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
