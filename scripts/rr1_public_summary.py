#!/usr/bin/env python3
"""Public, aggregated summary of one private rr1 run directory (Phase 4, 2026-11-20;
docs/phase4/PHASE4_PRIVATE_RUN_RECORDS.md).

The output is built from an explicit ALLOWLIST: every published field is listed below, numbers are coerced to
numbers, and the only strings are the suite name (validated), the run date and words from fixed vocabularies. Nothing
is copied through from the private records: no PID, cgroup, unit or invocation id, path, username, command,
environment, raw log, sensor path or free text (a stop reason is published as a category, never as its text).

  rr1_public_summary.py PRIVATE_RUN_DIR [--out FILE]     (FILE is created exclusively; stdout without --out)
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

SUITE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,80}$")
DIR_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})_([A-Za-z0-9][A-Za-z0-9_.-]{0,80})$")
STOP_OUTCOMES = {"orderly_completed", "forced_completed", "terminated_request_failed", "scope_still_active",
                 "communication_error", "requested_unverified"}
GUARD_EXIT = {0: "ended_normally", 3: "refused", 4: "systemd_communication_lost", 5: "scope_missing_or_foreign",
              7: "guard_interrupted", 10: "thermal_stop", 11: "sensor_failure_stop"}
SCHEMA = "rr1-public-summary-1"


def _load(p: Path) -> dict | None:
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return None


def _num(v, nd=2):
    return round(float(v), nd) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _int(v):
    return int(v) if isinstance(v, int) and not isinstance(v, bool) else None


def stop_reason(thermal: dict | None) -> str:
    """Category of the thermal guard's intervention (never its text)."""
    if not thermal or not thermal.get("intervention"):
        return "none"
    code = thermal.get("exit_code")
    reason = str(thermal["intervention"].get("reason", ""))
    if code == 10:
        return "thermal_immediate_100c" if "immediate" in reason else "thermal_persistent_95c"
    return {11: "sensor_failure", 7: "guard_interrupted", 4: "systemd_communication_lost"}.get(code, "other")


def memory_guard_kinds(guard: dict | None) -> list[str]:
    kinds = []
    for v in (guard or {}).get("violations", []):
        r = str(v.get("reason", ""))
        k = ("contaminated" if r.startswith("contaminated") else "low_memory" if r.startswith("MemAvailable")
             else "swap_growth" if r.startswith("swap growth") else "protocol_not_applied" if r.startswith("protocol not")
             else "protocol_unverified" if r.startswith("no engine startup") else "other")
        if k not in kinds:
            kinds.append(k)
    return kinds


def summarize(run_dir: Path) -> dict:
    m = DIR_RE.match(run_dir.name)
    if not m:
        raise SystemExit(f"not a private run directory name: {run_dir.name!r}")
    date, suite = m.groups()
    if not SUITE_RE.match(suite):
        raise SystemExit("invalid suite name")
    measure = _load(run_dir / f"{suite}.measure.json") or {}
    thermal = _load(run_dir / f"{suite}.thermal.json")
    wrapper = _load(run_dir / f"{suite}.wrapper.json") or {}
    guard = _load(run_dir / f"{suite}.guard.json")
    pm, cg = measure.get("process_memory") or {}, (measure.get("cgroup") or {}).get("after") or {}
    gib = lambda b: round(b / 2 ** 30, 2) if isinstance(b, int) and not isinstance(b, bool) else None
    t_exit = _int((thermal or {}).get("exit_code"))
    outcome = ((thermal or {}).get("stop") or {}).get("outcome")
    kinds = memory_guard_kinds(guard)
    rc, wexit = _int(wrapper.get("command_rc")), _int(wrapper.get("wrapper_exit"))
    if wexit == 3 or t_exit == 3:
        result = "refused"
    elif (thermal or {}).get("intervention"):
        result = "stopped_by_thermal_guard"
    elif (guard or {}).get("stopped_by_guard"):
        result = "stopped_by_memory_guard"
    elif wexit == 74:
        result = "records_incomplete"
    elif wexit == 0 and rc == 0:
        result = "completed"
    else:
        result = "failed"
    return {
        "schema": SCHEMA,
        "suite": suite,
        "date": date,
        "result": result,
        "duration_s": _num(measure.get("wall_s"), 1),
        "command_exit_code": rc,
        "records_complete": wrapper.get("records_ok") is True,
        "thermal": {
            "max_c": _num((thermal or {}).get("max_c"), 1),
            "samples": _int((thermal or {}).get("samples")),
            "warn_samples": _int((thermal or {}).get("warn_samples")),
            "guard_result": GUARD_EXIT.get(t_exit, "unknown"),
            "stop_reason": stop_reason(thermal),
            "stop_result": outcome if outcome in STOP_OUTCOMES else ("none" if outcome is None else "unknown"),
        },
        "memory_gib": {
            "system_ram_used_peak": _num((measure.get("ram_used_gib") or {}).get("peak")),
            "system_swap_growth": _num(measure.get("swap_growth_gib")),
            "cgroup_memory_peak": gib(cg.get("memory_peak")),
            "cgroup_swap_peak": gib(cg.get("memory_swap_peak")),
            "engine_rss_peak": _num((pm.get("single_gib") or {}).get("rss"), 3),
            "engine_pss_peak": _num((pm.get("single_gib") or {}).get("pss"), 3),
            "engine_swap_pss_peak": _num((pm.get("single_gib") or {}).get("swap_pss"), 3),
        },
        "memory_guard": {
            "stopped": bool((guard or {}).get("stopped_by_guard")),
            "violation_kinds": kinds,
            "min_mem_available_gib": _num((guard or {}).get("min_mem_available_gib")),
        },
    }


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    if not a or len(a) not in (1, 3) or (len(a) == 3 and a[1] != "--out"):
        print(__doc__.strip().splitlines()[-1], file=sys.stderr)
        return 2
    text = json.dumps(summarize(Path(a[0])), indent=1) + "\n"
    if len(a) == 3:
        fd = os.open(a[2], os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)
        with os.fdopen(fd, "w") as f:
            f.write(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
