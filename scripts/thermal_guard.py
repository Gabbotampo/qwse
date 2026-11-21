#!/usr/bin/env python3
"""Thermal guard for heavy QWSE sessions (Phase 4, 2026-11-20; spec: docs/phase4/PHASE4_THERMAL_GUARD_SPEC.md).

Read-only towards the hardware: it reads one verified CPU temperature sensor and talks to the USER systemd manager.
It never changes fans, power limits, governors, firmware or any global setting, never shuts down or reboots, and
never stops a process by name. It can stop exactly one transient scope: the one whose name, description and BindsTo
dependency prove that it belongs to the run this guard was started for.

  thermal_guard.py preflight [--wait-cool SECONDS] [--json]
      sensor discovery + validation; exit 0 only if the verified sensor works and reads below the warning level.
  thermal_guard.py watch --run-id ID --unit qwse-....scope --out DIR
      must run as its own transient user service (qwse-thermal-<ID>.service), outside the scope it watches; the
      scope is started with BindsTo= and After= on that service, so systemd stops the scope whenever the guard
      service ends for any reason, SIGKILL and crashes included (fail-safe).

Sensor: the k10temp driver's "Tctl" on the CPU models listed in EXPECTED_CPU (AMD Ryzen 7 4800H, family 17h
model 60h, Renoir). k10temp applies no offset to this model (it would then also expose "Tdie"), so Tctl is used as
the die temperature; if k10temp exposes "Tdie" the sensor's meaning differs and the guard refuses.

Thresholds (fixed; deliberately not configurable): >= 90 C warning, >= 95 C for >= 10 s orderly stop,
>= 100 C immediate orderly stop. Sampling every 2 s. Missing, stale, non-numeric or out-of-range readings are never
replaced by a value: they stop the session (or refuse its start).

Test mode (--test-sensor FILE) reads millidegrees from a file instead of sysfs and allows the test-only overrides
below; it is recorded in the output, and the real rr1 wrapper never uses it.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import qwse_private  # noqa: E402  (private run records: same directory)

WARN_C = 90.0
PERSIST_C = 95.0
PERSIST_S = 10.0
IMMEDIATE_C = 100.0
VALID_MIN_C = 1.0          # k10temp reports degrees above 0; 0 or below means a broken reading
VALID_MAX_C = 125.0        # above any physical value for this CPU (Tjmax 105 C): a broken reading
INTERVAL_S = 2.0
STALE_S = 60.0             # Tctl changes every ~0.1 s at 0.125 C resolution; 60 s unchanged = not updating
READ_TIMEOUT_S = 2
STOP_TIMEOUT_S = 60.0      # below systemd's own 90 s stop timeout
KILL_WAIT_S = 15.0
APPEAR_TIMEOUT_S = 180.0
SYSTEMD_FAILS_MAX = 3
EXPECTED_CPU = ("AMD Ryzen 7 4800H",)
UNIT_RE = re.compile(r"^qwse-[a-z0-9][a-z0-9_.-]{0,80}\.scope$")
RUN_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,80}$")
CGROOT = Path("/sys/fs/cgroup")

EXIT_OK, EXIT_REFUSED, EXIT_SYSTEMD, EXIT_SCOPE, EXIT_INTERRUPTED = 0, 3, 4, 5, 7
EXIT_THERMAL, EXIT_SENSOR = 10, 11


class SensorError(Exception):
    pass


class SystemdError(Exception):
    pass


def now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


# ---------------------------------------------------------------- sensor
def cpu_model() -> str:
    for line in Path("/proc/cpuinfo").read_text().splitlines():
        if line.startswith("model name"):
            return line.split(":", 1)[1].strip()
    raise SensorError("no 'model name' in /proc/cpuinfo")


def discover_sensor() -> dict:
    """The verified CPU sensor, or SensorError. Never falls back to another sensor."""
    model = cpu_model()
    if not any(model.startswith(m) for m in EXPECTED_CPU):
        raise SensorError(f"CPU '{model}' is not a verified model {EXPECTED_CPU}; sensor meaning not verified")
    for h in sorted(Path("/sys/class/hwmon").glob("hwmon*")):
        try:
            if (h / "name").read_text().strip() != "k10temp":
                continue
        except OSError:
            continue
        labels = {}
        for lab in h.glob("temp*_label"):
            try:
                labels[lab.read_text().strip()] = lab.with_name(lab.name.replace("_label", "_input"))
            except OSError:
                pass
        if "Tdie" in labels:
            raise SensorError("k10temp exposes Tdie: Tctl carries an offset on this CPU; thresholds not verified for it")
        if "Tctl" in labels:
            return {"driver": "k10temp", "label": "Tctl", "path": str(labels["Tctl"]), "hwmon": str(h),
                    "device": os.path.realpath(h / "device"), "cpu": model, "unit": "millidegree Celsius",
                    "meaning": "AMD control temperature; no k10temp offset for this model, used as die temperature"}
    raise SensorError("no k10temp hwmon with a Tctl label")


def _alarm(_s, _f):
    raise TimeoutError("sensor read timed out")


def read_celsius(path: str) -> float:
    """One reading in degrees C, or SensorError (missing, unreadable, hung, non-numeric, NaN, out of range)."""
    old = signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(READ_TIMEOUT_S)
    try:
        raw = Path(path).read_text().strip()
    except (OSError, TimeoutError) as e:
        raise SensorError(f"sensor unreadable: {e}") from None
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old)
    try:
        v = float(raw) / 1000.0
    except ValueError:
        raise SensorError(f"sensor value not numeric: {raw[:40]!r}") from None
    if not math.isfinite(v) or not (VALID_MIN_C < v < VALID_MAX_C):
        raise SensorError(f"sensor value out of range: {raw[:40]!r} ({v} C)")
    return v


class Freshness:
    """A sensor that keeps exactly the same value for stale_s is treated as no longer updating."""

    def __init__(self, stale_s: float):
        self.stale_s, self.last, self.since = stale_s, None, None

    def check(self, t: float, v: float) -> None:
        if v != self.last:
            self.last, self.since = v, t
        elif t - self.since >= self.stale_s:
            raise SensorError(f"sensor not updating: {v} C unchanged for {t - self.since:.0f} s")


class Evaluator:
    """Threshold logic. step() returns ('ok'|'warn'|'stop', reason)."""

    def __init__(self):
        self.persist_since = None

    def step(self, t: float, c: float) -> tuple[str, str | None]:
        if c >= IMMEDIATE_C:
            return "stop", f"Tctl {c:.1f} C >= {IMMEDIATE_C:.0f} C: immediate stop"
        if c >= PERSIST_C:
            if self.persist_since is None:
                self.persist_since = t
            if t - self.persist_since >= PERSIST_S:
                return "stop", f"Tctl >= {PERSIST_C:.0f} C for {t - self.persist_since:.0f} s (now {c:.1f} C)"
        else:
            self.persist_since = None
        if c >= WARN_C:
            return "warn", f"Tctl {c:.1f} C >= {WARN_C:.0f} C"
        return "ok", None


# ---------------------------------------------------------------- systemd / cgroup
class Systemd:
    def __init__(self, exe: str = "systemctl"):
        self.exe = exe

    def run(self, *args: str, timeout: float = 10) -> subprocess.CompletedProcess:
        try:
            return subprocess.run([self.exe, "--user", *args], capture_output=True, text=True, timeout=timeout)
        except (OSError, subprocess.TimeoutExpired) as e:
            raise SystemdError(f"systemctl {' '.join(args)}: {e}") from None

    def props(self, unit: str) -> dict:
        r = self.run("show", unit, "-p", "Id,LoadState,ActiveState,SubState,Description,InvocationID,ControlGroup,BindsTo")
        if r.returncode != 0:
            raise SystemdError(f"systemctl show {unit}: rc {r.returncode} {r.stderr.strip()[:200]}")
        p = dict(line.split("=", 1) for line in r.stdout.splitlines() if "=" in line)
        if "ActiveState" not in p:
            raise SystemdError(f"systemctl show {unit}: unparsable output")
        return p


def own_cgroup() -> str:
    for line in Path("/proc/self/cgroup").read_text().splitlines():
        if line.startswith("0::"):
            return line[3:]
    return ""


def cgroup_pids(cg: str) -> list[int] | None:
    """All PIDs in cgroup cg and its children: [] if it no longer exists or is empty, None if it cannot be read
    (unknown is never reported as empty)."""
    out, base = [], CGROOT / cg.lstrip("/")
    if not cg:
        return None
    if not base.exists():
        return out
    try:
        files = list(base.rglob("cgroup.procs"))
        if not files:
            return None
        for f in files:
            out += [int(x) for x in f.read_text().split()]
    except FileNotFoundError:
        return [] if not base.exists() else None     # removed while being read
    except (OSError, ValueError):
        return None
    return sorted(set(out))


def pid_in_cgroup(pid: int, cg: str) -> bool:
    try:
        for line in Path(f"/proc/{pid}/cgroup").read_text().splitlines():
            if line.startswith("0::"):
                p = line[3:]
                return p == cg or p.startswith(cg + "/")
    except OSError:
        return False
    return False


def pid_start(pid: int) -> int | None:
    try:
        return int(Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[19])
    except (OSError, IndexError, ValueError):
        return None


def pid_alive_state(pid: int, start0: int | None) -> bool | None:
    """True: the same process (PID and start time) still runs; False: gone or the PID was reused; None: unknown."""
    if not Path(f"/proc/{pid}").exists():
        return False
    s = pid_start(pid)
    if s is None or start0 is None:
        return None if Path(f"/proc/{pid}").exists() else False
    return s == start0


def ownership_problem(p: dict, unit: str, run_id: str, guard_unit: str, uid: int, mine: str) -> str | None:
    """None if the scope is the one started for this run; otherwise why it is refused."""
    if p.get("Id") != unit:
        return f"unit id {p.get('Id')!r} is not {unit!r}"
    if p.get("LoadState") != "loaded":
        return f"unit {unit} not loaded ({p.get('LoadState')})"
    if p.get("Description") != f"qwse run {run_id}":
        return f"description {p.get('Description')!r} does not name run {run_id!r}"
    if guard_unit not in p.get("BindsTo", "").split():
        return f"scope is not bound to this guard ({guard_unit}); BindsTo={p.get('BindsTo')!r}"
    cg = p.get("ControlGroup", "")
    if not cg.startswith(f"/user.slice/user-{uid}.slice/user@{uid}.service/"):
        return f"control group {cg!r} is not under this user's manager"
    if mine == cg or mine.startswith(cg + "/"):
        return "the guard runs inside the scope it should watch"
    return None


# ---------------------------------------------------------------- guard
class Guard:
    def __init__(self, a, sensor=None):
        self.a = a
        self.sensor = sensor                  # injected source (Python API only, see main); None = verified sysfs sensor
        self.test = a.test_sensor is not None
        self.sd = Systemd(os.environ.get("THERMAL_GUARD_SYSTEMCTL", "systemctl") if self.test else "systemctl")
        self.stale_s = a.stale_s if self.test and a.stale_s else STALE_S
        self.stop_timeout = a.stop_timeout if self.test and a.stop_timeout else STOP_TIMEOUT_S
        self.appear_timeout = a.appear_timeout if self.test and a.appear_timeout else APPEAR_TIMEOUT_S
        self.interval = a.interval if self.test and a.interval else INTERVAL_S
        out = Path(a.out)                     # verified private record directory (main() checks it first)
        self.state_path = out / f"{a.run_id}.thermal.json"
        self.events_path = out / f"{a.run_id}.thermal.events.jsonl"
        self.exit_marker = out / f"{a.run_id}.scope_exit"          # written by the wrapper when its scope has ended
        self.signalled = None
        mine = own_cgroup()
        self.guard_unit = Path(mine).name
        self.s = {"schema": 1, "run_id": a.run_id, "unit": a.unit, "guard_unit": self.guard_unit, "guard_pid": os.getpid(),
                  "guard_cgroup": mine, "test_mode": self.test, "sensor_injected": sensor is not None,
                  "started": now(), "status": "starting",
                  "protection_active": False,
                  "thresholds_c": {"warn": WARN_C, "stop_persistent": PERSIST_C, "persist_s": PERSIST_S,
                                   "stop_immediate": IMMEDIATE_C},
                  "interval_s": self.interval, "stale_s": self.stale_s, "stop_timeout_s": self.stop_timeout,
                  "sensor": None, "scope": None, "attached": False, "samples": 0, "warn_samples": 0, "max_c": None, "max_at": None,
                  "first_warn_at": None, "intervention": None, "stop": None, "ended": None, "exit_code": None}

    # records: events are appended (and fsynced) at once; the state file is replaced atomically
    # A failed record write (no space, read-only, permissions) never stops the protection: it is reported on stderr
    # (the service's journal), counted in record_errors, and the run is not reported as completely recorded.
    def record_error(self, what: str, e: OSError) -> None:
        msg = f"{now()} record write failed ({what}): {e.strerror or e}"
        self.s.setdefault("record_errors", []).append(msg)
        print(f"thermal guard: {msg}; protection continues", file=sys.stderr, flush=True)

    def event(self, kind: str, **kw) -> None:
        try:
            fd = os.open(self.events_path, os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW, 0o600)
            try:
                os.write(fd, (json.dumps({"t": now(), "event": kind, **kw}) + "\n").encode())
                os.fsync(fd)
            finally:
                os.close(fd)
        except OSError as e:
            self.record_error(f"event {kind}", e)

    def save(self) -> bool:
        tmp = self.state_path.with_suffix(".tmp")
        try:
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
            try:
                os.write(fd, (json.dumps(self.s, indent=1) + "\n").encode())
                os.fsync(fd)
            finally:
                os.close(fd)
            os.replace(tmp, self.state_path)
            return True
        except OSError as e:
            self.record_error("state", e)
            return False

    def finish(self, status: str, code: int, **kw) -> int:
        self.s.update(status=status, exit_code=code, ended=now(), protection_active=False, **kw)
        self.event("end", status=status, exit_code=code)
        self.s["records_ok"] = not self.s.get("record_errors")
        self.save()
        return code

    def on_signal(self, signum, _f):
        self.signalled = signal.Signals(signum).name

    def read(self, fresh: Freshness, t: float) -> float:
        c = self.sensor.read() if self.sensor is not None else read_celsius(self.sensor_path)
        fresh.check(t, c)
        return c

    def run(self) -> int:
        if self.state_path.exists():
            print(f"{self.state_path} exists: a run id is used once", file=sys.stderr)
            return EXIT_REFUSED
        for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            signal.signal(sig, self.on_signal)
        if not self.save():          # cannot even record the start: the wrapper will not see the guard armed
            return EXIT_REFUSED
        self.event("start", unit=self.a.unit, guard_unit=self.guard_unit, test_mode=self.test)
        try:
            if self.sensor is not None:
                self.s["sensor"] = dict(self.sensor.describe())
            elif self.test:
                self.s["sensor"] = {"driver": "TEST", "label": "TEST", "path": self.a.test_sensor}
            else:
                self.s["sensor"] = discover_sensor()
            self.sensor_path = self.s["sensor"]["path"]
            fresh = Freshness(self.stale_s)
            self.sensor.read() if self.sensor is not None else read_celsius(self.sensor_path)
        except SensorError as e:
            return self.finish("refused: no reliable sensor", EXIT_REFUSED, reason=str(e))
        if not self.guard_unit.endswith(".service"):
            return self.finish("refused: guard not running as its own service", EXIT_REFUSED,
                               reason=f"guard cgroup {self.s['guard_cgroup']!r}")

        # 1. wait for the scope (sensor health is checked meanwhile)
        self.s["status"] = "waiting_for_scope"
        self.save()
        self.event("waiting_for_scope")
        t0, fails, p = time.monotonic(), 0, None
        while True:
            if self.signalled:
                return self.finish("guard interrupted before the scope started", EXIT_INTERRUPTED, reason=self.signalled)
            try:
                self.read(fresh, time.monotonic())
            except SensorError as e:
                return self.finish("refused: sensor failed before the scope started", EXIT_REFUSED, reason=str(e))
            try:
                p = self.sd.props(self.a.unit)
                fails = 0
            except SystemdError as e:
                fails += 1
                if fails >= SYSTEMD_FAILS_MAX:
                    return self.finish("refused: systemd communication failed", EXIT_SYSTEMD, reason=str(e))
                p = None
            if p and p.get("ActiveState") == "active":
                break
            if self.exit_marker.exists():   # the wrapper's scope already ended: it ran too briefly to be attached
                return self.finish("scope ended before the guard attached", EXIT_OK, attached=False,
                                   command_rc=self.exit_marker.read_text().strip())
            if time.monotonic() - t0 > self.appear_timeout:
                return self.finish("scope not found", EXIT_SCOPE,
                                   reason=f"{self.a.unit} did not become active within {self.appear_timeout:.0f} s")
            time.sleep(0.25)

        problem = ownership_problem(p, self.a.unit, self.a.run_id, self.guard_unit, os.getuid(), self.s["guard_cgroup"])
        if problem:   # never act on a scope that is not ours
            return self.finish("refused: scope does not belong to this run", EXIT_SCOPE, reason=problem)
        cg, inv = p["ControlGroup"], p["InvocationID"]
        pids = cgroup_pids(cg)
        self.s["scope"] = {"control_group": cg, "invocation_id": inv, "attached": now(), "pids_at_attach": pids}
        self.s.update(status="watching", protection_active=True, attached=True)
        self.save()
        self.event("watching", control_group=cg, invocation_id=inv, pids=pids)

        # 2. watch
        ev, fails, last_warn_ev = Evaluator(), 0, -1e9
        while True:
            t = time.monotonic()
            if self.signalled:
                return self.stop(cg, inv, f"guard interrupted ({self.signalled}): protection cannot continue",
                                 EXIT_INTERRUPTED, None)
            try:
                c = self.read(fresh, t)
            except SensorError as e:
                return self.stop(cg, inv, f"sensor failure: {e}", EXIT_SENSOR, None)
            self.s["samples"] += 1
            if self.s["max_c"] is None or c > self.s["max_c"]:
                self.s["max_c"], self.s["max_at"] = c, now()
            verdict, why = ev.step(t, c)
            if verdict == "stop":
                return self.stop(cg, inv, why, EXIT_THERMAL, c)
            if verdict == "warn":
                self.s["warn_samples"] += 1
                if self.s["first_warn_at"] is None:
                    self.s["first_warn_at"] = now()
                if t - last_warn_ev >= 60:
                    self.event("warn", celsius=c, reason=why)
                    last_warn_ev = t
            try:
                p = self.sd.props(self.a.unit)
                fails = 0
            except SystemdError as e:
                fails += 1
                self.event("systemd_error", error=str(e), consecutive=fails)
                if fails >= SYSTEMD_FAILS_MAX:
                    self.s["protection_active"] = False
                    return self.stop(cg, inv, f"systemd communication lost: {e}", EXIT_SYSTEMD, c)
                p = None
            if p is not None:
                if p.get("ActiveState") in ("inactive", "failed") or p.get("LoadState") == "not-found":
                    return self.finish("scope ended", EXIT_OK)
                if p.get("InvocationID") != inv:
                    return self.finish("protection lost: scope replaced", EXIT_SCOPE,
                                       reason=f"invocation {inv} became {p.get('InvocationID')}")
            if self.s["samples"] % 15 == 0:
                self.save()
            time.sleep(max(0.0, self.interval - (time.monotonic() - t)))

    def stop(self, cg: str, inv: str, reason: str, code: int, celsius: float | None) -> int:
        """Orderly stop of OUR scope only; SIGKILL to that unit only after the timeout and a cgroup check.

        stop.outcome: orderly_completed | forced_completed (termination verified after OUR accepted request) |
        terminated_request_failed (processes gone, but our request was not accepted) | scope_still_active |
        communication_error (request not delivered, processes still there) | requested_unverified (final state
        unknown). Only the first two count as a completed stop ("stopped: ..."). Unknown is never reported as done."""
        self.s["intervention"] = {"at": now(), "reason": reason, "celsius": celsius,
                                  "sensor": self.s["sensor"].get("path") if self.s["sensor"] else None}
        self.s["status"] = "stopping"
        self.save()
        self.event("intervention", reason=reason, celsius=celsius)
        listed = cgroup_pids(cg)
        before = {pid: pid_start(pid) for pid in (listed or [])}
        st = {"requested_at": now(), "stop_request_ok": False, "kill_request_ok": None, "orderly": False,
              "forced": False, "error": None, "comm_error": False, "remaining_pids": None, "all_terminated": None,
              "outcome": None, "pids_before_unknown": listed is None}
        errors = []
        try:
            r = self.sd.run("stop", "--no-block", self.a.unit)
            if r.returncode == 0:
                st["stop_request_ok"] = True
            else:
                errors.append(f"stop rc {r.returncode}: {r.stderr.strip()[:200]}")
        except SystemdError as e:
            errors.append(str(e))
            st["comm_error"] = True
        gone = self.wait_gone(cg, self.stop_timeout)
        if gone and st["stop_request_ok"]:
            st["orderly"] = True
        elif not gone and self.unreachable:
            st["comm_error"] = True
            errors.append("systemd unreachable while waiting: the guard exits so that systemd stops the scope "
                          "through BindsTo= if it can")
        elif not gone:
            now_pids = cgroup_pids(cg)
            alien = [pid for pid in (now_pids or []) if not pid_in_cgroup(pid, cg)]
            if now_pids is None:
                errors.append("the scope's cgroup listing cannot be read: membership not verifiable; not forced")
            elif alien:
                errors.append(f"processes outside the scope seen in its cgroup listing: {alien}; not forced")
            else:
                self.event("force", unit=self.a.unit, pids=now_pids)
                try:
                    r = self.sd.run("kill", "--signal=SIGKILL", self.a.unit)
                    st["kill_request_ok"] = r.returncode == 0
                    if r.returncode != 0:
                        errors.append(f"kill rc {r.returncode}: {r.stderr.strip()[:200]}")
                except SystemdError as e:
                    st["kill_request_ok"] = False
                    st["comm_error"] = True
                    errors.append(str(e))
                if st["kill_request_ok"]:
                    gone = self.wait_gone(cg, KILL_WAIT_S)
                    st["forced"] = gone
        # final state, from the kernel's view (cgroup listing, /proc), never assumed
        remaining = cgroup_pids(cg)
        alive = {pid: pid_alive_state(pid, s0) for pid, s0 in before.items()}
        unknown = remaining is None or listed is None or any(v is None for v in alive.values())
        left = sorted(set(remaining or []) | {pid for pid, v in alive.items() if v})
        st["remaining_pids"] = None if remaining is None else left
        if left:
            st["all_terminated"] = False
        elif not unknown:
            st["all_terminated"] = True
        if st["all_terminated"] is True:
            st["outcome"] = ("forced_completed" if st["forced"] else
                             "orderly_completed" if st["orderly"] else
                             "forced_completed" if st["kill_request_ok"] else
                             "orderly_completed" if st["stop_request_ok"] else "terminated_request_failed")
        elif st["all_terminated"] is False:
            st["outcome"] = "communication_error" if st["comm_error"] else "scope_still_active"
        else:
            st["outcome"] = "requested_unverified"
        st["error"] = "; ".join(errors) or None
        st["completed_at"] = now()
        self.s["stop"] = st
        label = {"orderly_completed": "stopped", "forced_completed": "stopped",
                 "terminated_request_failed": "terminated, stop request not accepted",
                 "scope_still_active": "stop failed, scope still active",
                 "communication_error": "stop failed, systemd communication error",
                 "requested_unverified": "stop requested, final state unknown"}[st["outcome"]]
        return self.finish(f"{label}: {reason}", code)

    def wait_gone(self, cg: str, timeout: float) -> bool:
        """True once the scope is inactive and its cgroup empty; False on timeout or if systemd stays unreachable."""
        t0, fails = time.monotonic(), 0
        self.unreachable = False
        while time.monotonic() - t0 < timeout:
            try:
                state = self.sd.props(self.a.unit).get("ActiveState")
                fails = 0
            except SystemdError:
                state, fails = None, fails + 1
                if fails >= SYSTEMD_FAILS_MAX:
                    self.unreachable = True
                    return False
            if state in ("inactive", "failed") and cgroup_pids(cg) == []:
                return True
            time.sleep(0.5)
        return False


# ---------------------------------------------------------------- preflight
def preflight(a, source=None) -> int:
    res = {"time": now(), "ok": False, "test_mode": a.test_sensor is not None, "sensor_injected": source is not None}
    try:
        if source is not None:
            sensor = dict(source.describe())
        else:
            sensor = {"driver": "TEST", "label": "TEST", "path": a.test_sensor} if a.test_sensor else discover_sensor()
        res["sensor"] = sensor
        read = source.read if source is not None else (lambda: read_celsius(sensor["path"]))
        vals, t0 = [], time.monotonic()
        while time.monotonic() - t0 < 3.0:
            vals.append(read())
            time.sleep(0.25)
        if len(set(vals)) < 2 and not a.test_sensor:
            raise SensorError(f"sensor did not change in 3 s ({vals[0]} C): not updating")
        deadline = time.monotonic() + (a.wait_cool or 0)
        c = read()
        while c >= WARN_C and time.monotonic() < deadline:
            time.sleep(INTERVAL_S)
            c = read()
        res["celsius"] = c
        if c >= WARN_C:
            raise SensorError(f"CPU at {c:.1f} C >= {WARN_C:.0f} C: too hot to start a heavy session")
        res["ok"] = True
    except SensorError as e:
        res["reason"] = str(e)
    print(json.dumps(res) if a.json else (f"thermal preflight OK: {res['sensor']['label']} {res['celsius']:.1f} C"
                                          if res["ok"] else f"thermal preflight REFUSED: {res['reason']}"))
    return EXIT_OK if res["ok"] else EXIT_REFUSED


def main(argv=None, *, sensor=None) -> int:
    """sensor: an object with describe() -> dict and read() -> float (degrees C, SensorError when unusable) that
    replaces the verified sysfs sensor. Python API only, for test harnesses: no command-line option or environment
    variable reaches it, so operational runs (the CLI) always read the verified k10temp Tctl. Thresholds, sampling,
    staleness, timeouts and the stop logic stay the production ones; the records carry sensor_injected."""
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    pf = sub.add_parser("preflight")
    pf.add_argument("--wait-cool", type=float, default=0)
    pf.add_argument("--json", action="store_true")
    pf.add_argument("--test-sensor")
    w = sub.add_parser("watch")
    w.add_argument("--run-id", required=True)
    w.add_argument("--unit", required=True)
    w.add_argument("--out", required=True)
    w.add_argument("--test-sensor")
    for opt in ("--stale-s", "--stop-timeout", "--appear-timeout", "--interval"):   # honoured in test mode only
        w.add_argument(opt, type=float)
    a = ap.parse_args(argv)
    if sensor is not None and a.test_sensor:
        print("an injected sensor cannot be combined with --test-sensor", file=sys.stderr)
        return EXIT_REFUSED
    if a.cmd == "preflight":
        return preflight(a, sensor)
    if not RUN_ID_RE.match(a.run_id) or not UNIT_RE.match(a.unit):
        print(f"invalid run id {a.run_id!r} or unit {a.unit!r}", file=sys.stderr)
        return EXIT_REFUSED
    if not a.test_sensor and a.unit.startswith("qwse-tgtest-"):
        print("qwse-tgtest-* units are for test mode only", file=sys.stderr)
        return EXIT_REFUSED
    if a.test_sensor and a.unit.startswith("qwse-rr1-"):
        print("test mode cannot watch a real rr1 unit", file=sys.stderr)
        return EXIT_REFUSED
    os.umask(0o077)                           # records: directories 0700, files 0600
    out = Path(a.out)
    try:
        if not out.exists() and not out.is_symlink():
            os.mkdir(out, 0o700)              # one level only, never parents
        qwse_private.check_dir(out)
    except (OSError, qwse_private.RecordError) as e:
        print(f"record directory refused: {e}", file=sys.stderr)
        return EXIT_REFUSED
    return Guard(a, sensor).run()


if __name__ == "__main__":
    sys.exit(main())
