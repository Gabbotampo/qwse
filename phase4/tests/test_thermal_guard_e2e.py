"""End-to-end validation of the thermal guard (2026-11-20): wrapper -> guard service -> scope, and the rr1 runner's
suite() path through a harness. SIMULATED temperatures and harmless commands only (sleep, a short python print,
true, exit codes); production thresholds, sampling interval and timeouts unless a test says otherwise.

Levels: `Outcome` = unit tests of the stop classification (mocked systemd / cgroup); `E2E` = the real wrapper with a
simulated sensor file and real transient units; `RunnerPath` = the production suite() function, extracted verbatim
from scripts/run_rr1_regression.sh and run in a scratch tree with harmless stand-ins for the suite command (real
wrapper, real guard, real rr1_guard.py; the real sensor read-only). No model, Janas, benchmark or load.

  cd phase4 && python -m unittest tests.test_thermal_guard_e2e -v
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import tempfile
import threading
import time
import unittest
from argparse import Namespace
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
GUARD = ROOT / "scripts" / "thermal_guard.py"
WRAP = ROOT / "scripts" / "rr1_guarded_scope.sh"
RUNNER = ROOT / "scripts" / "run_rr1_regression.sh"
RR1_GUARD = ROOT / "scripts" / "rr1_guard.py"
spec = importlib.util.spec_from_file_location("thermal_guard_e2e", GUARD)
tg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tg)


def stat_mode(p) -> int:
    return os.lstat(p).st_mode & 0o7777


def sc(*a) -> subprocess.CompletedProcess:
    return subprocess.run(["systemctl", "--user", *a], capture_output=True, text=True)


def active(unit) -> bool:
    return sc("is-active", "--quiet", unit).returncode == 0


def user_systemd_ok() -> bool:
    try:
        return subprocess.run(["systemctl", "--user", "is-system-running"], capture_output=True, timeout=5).returncode in (0, 1)
    except (OSError, subprocess.TimeoutExpired):
        return False


# ------------------------------------------------------------------ stop classification (unit level)
class FakeSd:
    """systemctl stand-in: per-verb return codes, or raise SystemdError; ActiveState from a callable."""

    def __init__(self, stop=0, kill=0, show="inactive", raise_on=()):
        self.rc, self.show, self.raise_on, self.calls = {"stop": stop, "kill": kill}, show, set(raise_on), []

    def run(self, *args, timeout=10):
        self.calls.append(args)
        if args[0] in self.raise_on:
            raise tg.SystemdError(f"systemctl {args[0]}: timed out")
        return subprocess.CompletedProcess(args, self.rc.get(args[0], 0), "", "Access denied" if self.rc.get(args[0]) else "")

    def props(self, unit):
        if "show" in self.raise_on:
            raise tg.SystemdError("Failed to connect to bus")
        st = self.show() if callable(self.show) else self.show
        return {"Id": unit, "ActiveState": st, "LoadState": "loaded"}


class Outcome(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        a = Namespace(run_id="R1", unit="qwse-tgtest-x.scope", out=str(self.d), test_sensor=str(self.d / "t"),
                      stale_s=None, stop_timeout=0.6, appear_timeout=None, interval=None)
        self.g = tg.Guard(a)
        self.g.s["sensor"] = {"path": str(self.d / "t")}
        self.cg = "/user.slice/user-1000.slice/user@1000.service/app.slice/qwse-tgtest-x.scope"
        p = mock.patch.object(tg, "KILL_WAIT_S", 0.6)
        p.start()
        self.addCleanup(p.stop)
        self.addCleanup(shutil.rmtree, self.d)

    def stop(self, sd, pids, start=lambda pid: None, in_cg=True):
        self.g.sd = sd
        with mock.patch.object(tg, "cgroup_pids", pids), mock.patch.object(tg, "pid_start", start), \
                mock.patch.object(tg, "pid_in_cgroup", lambda pid, cg: in_cg):
            code = self.g.stop(self.cg, "inv", "test reason", tg.EXIT_THERMAL, 100.0)
        return code, self.g.s

    def test_orderly_completed(self):
        _, s = self.stop(FakeSd(), lambda cg: [])
        self.assertEqual(s["stop"]["outcome"], "orderly_completed")
        self.assertIs(s["stop"]["all_terminated"], True)
        self.assertTrue(s["status"].startswith("stopped:"))

    def test_forced_completed(self):
        def pids(cg):           # the scope survives the orderly wait, then is gone after the kill
            return [] if any(c[0] == "kill" for c in sd.calls) else [999999999]
        sd = FakeSd(show=lambda: "inactive" if any(c[0] == "kill" for c in sd.calls) else "deactivating")
        _, s = self.stop(sd, pids)
        self.assertEqual(s["stop"]["outcome"], "forced_completed")
        self.assertTrue(s["stop"]["forced"])
        self.assertTrue(s["status"].startswith("stopped:"))

    def test_stop_denied_but_processes_ended_is_not_an_orderly_stop(self):
        # the stop request failed (permission), the command ended by itself: termination is real, the stop is not ours
        _, s = self.stop(FakeSd(stop=4), lambda cg: [])
        self.assertNotEqual(s["stop"]["outcome"], "orderly_completed")
        self.assertEqual(s["stop"]["outcome"], "terminated_request_failed")
        self.assertFalse(s["stop"]["orderly"])
        self.assertFalse(s["status"].startswith("stopped:"))

    def test_stop_and_kill_denied_scope_still_active(self):
        _, s = self.stop(FakeSd(stop=4, kill=4, show="active"), lambda cg: [999999999], start=lambda pid: 77)
        self.assertEqual(s["stop"]["outcome"], "scope_still_active")
        self.assertFalse(s["stop"]["forced"])
        self.assertIs(s["stop"]["all_terminated"], False)
        self.assertFalse(s["status"].startswith("stopped:"))

    def test_systemd_unreachable_is_a_communication_error(self):
        _, s = self.stop(FakeSd(raise_on=("stop", "kill", "show")), lambda cg: [999999999], start=lambda pid: 77)
        self.assertEqual(s["stop"]["outcome"], "communication_error")
        self.assertFalse(s["stop"]["forced"])
        self.assertFalse(s["status"].startswith("stopped:"))

    def test_stop_command_timeout_recorded(self):
        _, s = self.stop(FakeSd(raise_on=("stop",)), lambda cg: [])
        self.assertIn("timed out", s["stop"]["error"])
        self.assertEqual(s["stop"]["outcome"], "terminated_request_failed")

    def test_unreadable_cgroup_is_unknown_not_terminated(self):
        # real cgroup_pids on a cgroup whose listing cannot be read must not report "no processes"
        root = self.d / "cg"
        sub = root / self.cg.lstrip("/")
        sub.mkdir(parents=True)
        (sub / "cgroup.procs").write_text("999999999\n")
        (sub / "cgroup.procs").chmod(0)
        self.addCleanup((sub / "cgroup.procs").chmod, 0o644)
        if os.access(sub / "cgroup.procs", os.R_OK):
            self.skipTest("running as root: cannot make the file unreadable")
        with mock.patch.object(tg, "CGROOT", root):
            self.assertIsNone(tg.cgroup_pids(self.cg))
            self.g.sd = FakeSd(show="inactive")
            with mock.patch.object(tg, "pid_start", lambda pid: None):
                self.g.stop(self.cg, "inv", "test reason", tg.EXIT_THERMAL, 100.0)
        s = self.g.s
        self.assertIsNone(s["stop"]["all_terminated"])
        self.assertEqual(s["stop"]["outcome"], "requested_unverified")
        self.assertFalse(s["status"].startswith("stopped:"))

    def test_live_pid_with_unreadable_start_is_unknown(self):
        # a noted PID still present in /proc whose start time cannot be read: state unknown, not terminated
        pid = os.getpid()
        self.g.sd = FakeSd()
        calls = {"n": 0}

        def pids(cg):
            calls["n"] += 1
            return [pid] if calls["n"] == 1 else []
        with mock.patch.object(tg, "cgroup_pids", pids), mock.patch.object(tg, "pid_start", lambda p: 5), \
                mock.patch.object(tg, "pid_alive_state", lambda p, s0: None):
            self.g.stop(self.cg, "inv", "test reason", tg.EXIT_THERMAL, 100.0)
        self.assertIsNone(self.g.s["stop"]["all_terminated"])
        self.assertEqual(self.g.s["stop"]["outcome"], "requested_unverified")


# ------------------------------------------------------------------ wrapper -> guard -> scope
@unittest.skipUnless(user_systemd_ok(), "user systemd manager not reachable")
class E2E(unittest.TestCase):
    n = 0

    def setUp(self):
        E2E.n += 1
        self.d = Path(tempfile.mkdtemp(prefix="tge2e-"))
        self.sensor = self.d / "temp"
        self.set_temp(50000)
        self.rid = f"e2e{os.getpid()}x{E2E.n}"
        self.unit = f"qwse-tgtest-e{os.getpid()}-{E2E.n}"
        self.sentinel = subprocess.Popen(["sleep", "900"], start_new_session=True)
        # production interval and timeouts unless a test sets them
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("QWSE_THERMAL_TEST_")}
        self.env.pop("LD_LIBRARY_PATH", None)
        self.env["QWSE_THERMAL_TEST_SENSOR"] = str(self.sensor)

    def tearDown(self):
        self.assertIsNone(self.sentinel.poll(), "a foreign process was terminated")
        self.sentinel.terminate()
        self.sentinel.wait()
        for u in (f"{self.unit}.scope", f"qwse-thermal-{self.rid}.service", f"{self.unit}-other.scope"):
            sc("stop", u)
        shutil.rmtree(self.d, ignore_errors=True)

    def set_temp(self, raw):
        tmp = self.sensor.with_suffix(".tmp")
        tmp.write_text(str(raw))
        os.replace(tmp, self.sensor)

    def jitter(self):
        """Cycle 50.000 / 50.125 / 50.250 C every 0.7 s, out of phase with the 2 s sampling (a constant value is,
        correctly, a stale sensor after 60 s)."""
        import threading
        ev = threading.Event()

        def run():
            i = 0
            while not ev.is_set():
                self.set_temp(50000 + 125 * (i % 3))
                i += 1
                ev.wait(0.7)
        threading.Thread(target=run, daemon=True).start()
        return ev.set

    def out(self, name) -> Path:
        return self.d / "out" / f"{self.rid}.{name}"

    def state(self) -> dict:
        try:
            return json.loads(self.out("thermal.json").read_text())
        except (OSError, ValueError):
            return {}

    def wrapper_record(self) -> dict:
        return json.loads(self.out("wrapper.json").read_text())

    def start(self, *cmd, env=None, unit=None):
        return subprocess.Popen(["bash", str(WRAP), self.rid, unit or self.unit, str(self.d / "out"), "--", *cmd],
                                env=env or self.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    def wait_status(self, status, timeout=30):
        t0 = time.time()
        while time.time() - t0 < timeout:
            if self.state().get("status") == status:
                return self.state()
            time.sleep(0.2)
        self.fail(f"status {status!r} not reached; state {self.state().get('status')!r}")

    def finish(self, p, timeout=200):
        out, _ = p.communicate(timeout=timeout)
        return p.returncode, out

    def assert_no_orphans(self):
        s = self.state()
        self.assertFalse(active(f"{self.unit}.scope"))
        self.assertFalse(active(f"qwse-thermal-{self.rid}.service"))
        cg = (s.get("scope") or {}).get("control_group")
        if cg:
            self.assertFalse((tg.CGROOT / cg.lstrip("/")).exists(), "scope cgroup left behind")
            for pid in s["scope"]["pids_at_attach"]:
                self.assertFalse(Path(f"/proc/{pid}").exists() and tg.pid_in_cgroup(pid, cg))
        w = self.wrapper_record()
        self.assertFalse(w["scope_active_after"])
        self.assertFalse(w["guard_active_after"])
        self.assertIn(w["cgroup_after"], ("absent", "empty", "not attached"))

    # ---- §3.1 / scenario 1: normal start and completion
    def test_s01_normal_python_message(self):
        msg = self.d / "msg.txt"
        p = self.start("/usr/bin/python3", "-c", f"import time; open({str(msg)!r},'w').write('hello'); time.sleep(4)")
        s = self.wait_status("watching")
        self.assertTrue(s["protection_active"])
        self.assertEqual(s["interval_s"], 2.0)
        self.assertEqual(s["thresholds_c"], {"warn": 90.0, "stop_persistent": 95.0, "persist_s": 10.0, "stop_immediate": 100.0})
        rc, out = self.finish(p)
        self.assertEqual(rc, 0, out)
        self.assertEqual(msg.read_text(), "hello")
        s = self.state()
        self.assertEqual((s["status"], s["exit_code"], s["intervention"]), ("scope ended", 0, None))
        self.assertIn("preflight OK", out)
        self.assertIn("armed", out)
        self.assertEqual(self.wrapper_record()["wrapper_exit"], 0)
        self.assert_no_orphans()

    def test_s01b_immediate_command(self):
        t0 = time.time()
        rc, out = self.finish(self.start("true"))
        self.assertEqual(rc, 0, out)
        self.assertLess(time.time() - t0, 20)
        s = self.state()
        self.assertEqual((s["status"], s["exit_code"]), ("scope ended before the guard attached", 0))
        self.assertIsNone(s["intervention"])
        self.assert_no_orphans()

    def test_s01c_exit_code_propagated(self):
        rc, out = self.finish(self.start("bash", "-c", "sleep 3; exit 7"))
        self.assertEqual(rc, 7, out)
        self.assertEqual(self.state()["status"], "scope ended")
        self.assertEqual(self.wrapper_record()["command_rc"], 7)
        self.assert_no_orphans()

    def test_s01d_background_child_left_behind_is_cleaned(self):
        # the command exits but leaves a child in the scope: the scope stays active, the wrapper ends the guard after
        # its wait, the guard stops the scope; nothing is left and the run is not reported as clean
        stop = self.jitter()                          # a live simulated sensor for the wrapper's 90 s wait
        p = self.start("bash", "-c", "(sleep 300 &) ; sleep 1")
        rc, out = self.finish(p, timeout=300)
        stop()
        self.assertEqual(rc, 75, out)
        self.assertIn("guard interrupted", self.state()["intervention"]["reason"])
        self.assert_no_orphans()

    # ---- scenarios 2-7
    def test_s02_warn_90(self):
        p = self.start("sleep", "8")
        self.wait_status("watching")
        self.set_temp(90000)
        rc, out = self.finish(p)
        s = self.state()
        self.assertEqual(rc, 0, out)
        self.assertIsNone(s["intervention"])
        self.assertGreater(s["warn_samples"], 0)
        self.assertTrue(any(json.loads(x)["event"] == "warn" for x in self.out("thermal.events.jsonl").read_text().splitlines()))

    def test_s03_94_no_intervention(self):
        p = self.start("sleep", "12")
        self.wait_status("watching")
        self.set_temp(94000)
        rc, out = self.finish(p)
        self.assertEqual(rc, 0, out)
        self.assertIsNone(self.state()["intervention"])
        self.assertEqual(self.state()["max_c"], 94.0)

    def test_s04_95_short(self):
        p = self.start("sleep", "16")
        self.wait_status("watching")
        self.set_temp(95000)
        time.sleep(7)
        self.set_temp(50000)
        rc, out = self.finish(p)
        self.assertEqual(rc, 0, out)
        self.assertIsNone(self.state()["intervention"])

    def test_s05_95_persistent(self):
        p = self.start("sleep", "120")
        self.wait_status("watching")
        t0 = time.time()
        self.set_temp(95000)
        rc, out = self.finish(p)
        s = self.state()
        self.assertEqual(rc, 75, out)
        self.assertGreaterEqual(time.time() - t0, 10)
        self.assertIn(">= 95 C for", s["intervention"]["reason"])
        self.assertEqual(s["stop"]["outcome"], "orderly_completed")
        self.assert_no_orphans()

    def test_s06_100_single_sample(self):
        p = self.start("sleep", "120")
        self.wait_status("watching")
        self.set_temp(100000)
        time.sleep(2.5)                               # one 2-s sample window, then back to normal
        self.set_temp(50000)
        rc, out = self.finish(p)
        s = self.state()
        self.assertEqual(rc, 75, out)
        self.assertIn("immediate", s["intervention"]["reason"])
        self.assertEqual(s["stop"]["outcome"], "orderly_completed")
        self.assert_no_orphans()

    def test_s07_sensor_lost(self):
        p = self.start("sleep", "120")
        self.wait_status("watching")
        self.sensor.unlink()
        rc, out = self.finish(p)
        s = self.state()
        self.assertEqual((rc, s["exit_code"]), (75, tg.EXIT_SENSOR), out)
        self.assertIsNone(s["intervention"]["celsius"])
        self.assert_no_orphans()

    # ---- scenario 8: guard killed
    def test_s08_guard_sigkill(self):
        p = self.start("sleep", "120")
        s = self.wait_status("watching")
        sc("kill", "--signal=SIGKILL", f"qwse-thermal-{self.rid}.service")
        rc, out = self.finish(p)
        self.assertNotEqual(rc, 0, out)
        s = self.state()
        self.assertFalse(s["protection_active"], "a killed guard must not leave a record claiming protection")
        self.assertEqual(s["status"], "guard ended without a final record")
        w = self.wrapper_record()
        self.assertFalse(w["guard_final"])
        self.assert_no_orphans()

    # ---- scenario 10: forced stop with the production 60 s orderly timeout
    def test_s10_forced_stop_production_timeout(self):
        p = self.start("bash", "-c", "trap '' TERM; while :; do sleep 1; done")
        self.wait_status("watching")
        t0 = time.time()
        self.set_temp(100000)
        rc, out = self.finish(p, timeout=200)
        s = self.state()
        self.assertEqual(rc, 75, out)
        self.assertGreaterEqual(time.time() - t0, 60)
        self.assertEqual(s["stop_timeout_s"], 60.0)
        self.assertEqual(s["stop"]["outcome"], "forced_completed")
        self.assertFalse(s["stop"]["orderly"])
        ev = [json.loads(x) for x in self.out("thermal.events.jsonl").read_text().splitlines()]
        force = [e for e in ev if e["event"] == "force"]
        self.assertEqual(len(force), 1)
        self.assertEqual(force[0]["unit"], f"{self.unit}.scope")
        self.assert_no_orphans()

    # ---- §3.2 identity
    def guard_service(self, unit):
        subprocess.run(["systemd-run", "--user", f"--unit=qwse-thermal-{self.rid}", "--collect", "-q",
                        "/usr/bin/python3", str(GUARD), "watch", "--run-id", self.rid, "--unit", unit,
                        "--out", str(self.d / "out"), "--test-sensor", str(self.sensor)], check=True)
        t0 = time.time()
        while active(f"qwse-thermal-{self.rid}.service") and time.time() - t0 < 30:
            time.sleep(0.3)

    def foreign_scope(self, desc, binds=None):
        args = ["systemd-run", "--user", "--scope", f"--unit={self.unit}-other", f"--description={desc}", "-q"]
        if binds:
            args[4:4] = ["-p", f"BindsTo={binds}"]
        p = subprocess.Popen(args + ["sleep", "60"])
        for _ in range(50):
            if active(f"{self.unit}-other.scope"):
                break
            time.sleep(0.2)
        return p

    def test_id_wrong_unit_name(self):
        rc, out = self.finish(self.start("touch", str(self.d / "ran"), unit="not-qwse-x"))
        self.assertEqual(rc, 3, out)
        self.assertFalse((self.d / "ran").exists())

    def test_id_description_and_run_id_mismatch_untouched(self):
        other = self.foreign_scope("qwse run SOMEONE-ELSE")
        self.guard_service(f"{self.unit}-other.scope")
        s = self.state()
        self.assertEqual(s["status"], "refused: scope does not belong to this run")
        self.assertTrue(active(f"{self.unit}-other.scope"))
        sc("stop", f"{self.unit}-other.scope")
        other.wait(timeout=20)

    def test_id_right_description_but_other_session_untouched(self):
        # right name pattern and the right description, but bound to no guard (another session's scope)
        other = self.foreign_scope(f"qwse run {self.rid}")
        self.guard_service(f"{self.unit}-other.scope")
        s = self.state()
        self.assertEqual(s["status"], "refused: scope does not belong to this run")
        self.assertIn("not bound", s["reason"])
        self.assertIsNone(s["intervention"])
        self.assertTrue(active(f"{self.unit}-other.scope"))
        sc("stop", f"{self.unit}-other.scope")
        other.wait(timeout=20)

    def test_id_scope_missing(self):
        subprocess.run(["systemd-run", "--user", f"--unit=qwse-thermal-{self.rid}", "--collect", "-q",
                        "/usr/bin/python3", str(GUARD), "watch", "--run-id", self.rid, "--unit", f"{self.unit}.scope",
                        "--out", str(self.d / "out"), "--test-sensor", str(self.sensor), "--appear-timeout", "4"], check=True)
        time.sleep(7)
        self.assertEqual(self.state()["status"], "scope not found")
        self.assertFalse(self.state()["protection_active"])

    # ---- §3.3 service unavailable / systemd errors (test-only units and a fake systemctl for the guard)
    def test_svc_guard_name_taken_refuses(self):
        subprocess.run(["systemd-run", "--user", f"--unit=qwse-thermal-{self.rid}", "--collect", "-q", "sleep", "60"], check=True)
        rc, out = self.finish(self.start("touch", str(self.d / "ran")))
        self.assertEqual(rc, 3, out)
        self.assertFalse((self.d / "ran").exists())

    def fake_systemctl(self, script_body):
        f = self.d / "systemctl"
        f.write_text("#!/bin/bash\n" + script_body)
        f.chmod(0o755)
        return {**self.env, "THERMAL_GUARD_SYSTEMCTL": str(f)}

    def test_svc_guard_cannot_reach_systemd(self):
        env = self.fake_systemctl("echo 'Failed to connect to bus' >&2; exit 1\n")
        rc, out = self.finish(self.start("sleep", "60", env=env))
        s = self.state()
        self.assertNotEqual(rc, 0, out)
        self.assertEqual(s["status"], "refused: systemd communication failed")
        self.assertIsNone(s["intervention"])
        self.assertNotIn("stopped", s["status"])
        self.assert_no_orphans()

    def test_svc_stop_and_kill_denied(self):
        # stop and kill refused like missing permissions; show works: nothing verified is claimed, then the guard's
        # exit lets systemd stop the scope through BindsTo
        env = {**self.fake_systemctl('case " $* " in *" stop "*|*" kill "*) echo "Access denied" >&2; exit 4;; esac\n'
                                     'exec systemctl "$@"\n'), "QWSE_THERMAL_TEST_STOP_TIMEOUT": "3"}
        p = self.start("sleep", "120", env=env)
        self.wait_status("watching")
        self.set_temp(100000)
        rc, out = self.finish(p)
        s = self.state()
        self.assertEqual(rc, 75, out)
        self.assertEqual(s["stop"]["outcome"], "scope_still_active")
        self.assertFalse(s["status"].startswith("stopped:"))
        self.assertIn("Access denied", s["stop"]["error"])
        self.assert_no_orphans()

    def test_svc_stop_command_timeout(self):
        env = {**self.fake_systemctl('case " $* " in *" stop "*) sleep 15; exit 0;; esac\nexec systemctl "$@"\n'),
               "QWSE_THERMAL_TEST_STOP_TIMEOUT": "3"}
        p = self.start("sleep", "120", env=env)
        self.wait_status("watching")
        self.set_temp(100000)
        rc, out = self.finish(p)
        s = self.state()
        self.assertEqual(rc, 75, out)
        self.assertIn("timed out", s["stop"]["error"])
        self.assertEqual(s["stop"]["outcome"], "forced_completed")
        self.assert_no_orphans()


# ------------------------------------------------------------------ the rr1 runner's suite() path
STUB_GUARD = r'''#!/usr/bin/env python3
# harness stand-in for scripts/thermal_guard.py: runs the REAL guard module in-process (preflight and watch) with an
# injected synthetic sensor; preflight call N first follows HARNESS_PF<N> (ok | refuse | sleep:S). The verified sysfs
# sensor is never read: discover_sensor() is replaced by a function that records the attempt and fails.
import importlib.util, os, sys, time
real, h = "@REAL@", "@DIR@"          # written in at set-up: the guard service does not inherit the environment
spec = importlib.util.spec_from_file_location("thermal_guard_real", real)
tg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tg)


def _no_real_sensor():
    open(os.path.join(h, "real_sensor_touched"), "a").write(f"{time.time():.3f}\n")
    raise tg.SensorError("the real sensor must not be used in this test")


tg.discover_sensor = _no_real_sensor


class SyntheticSensor:
    # h/temp: millidegrees, validated by the production read_celsius (missing, non-numeric, out of range fail).
    # It "updates" like Tctl (0.125 C steps) unless h/frozen exists: then the value never changes (stale sensor).
    def __init__(self):
        self.path, self.n = os.path.join(h, "temp"), 0

    def describe(self):
        return {"driver": "SYNTHETIC", "label": "SYNTHETIC", "path": self.path}

    def read(self):
        c = tg.read_celsius(self.path)
        self.n += 1
        if not os.path.exists(os.path.join(h, "frozen")):
            c += 0.125 * (self.n % 2)
        with open(os.path.join(h, f"reads.{sys.argv[1]}"), "a") as f:
            f.write(f"{time.monotonic():.3f} {c}\n")
        return c


if sys.argv[1] == "preflight":
    cnt = os.path.join(h, "pf_count")
    n = int(open(cnt).read()) + 1 if os.path.exists(cnt) else 1
    open(cnt, "w").write(str(n))
    act = os.environ.get(f"HARNESS_PF{n}", "ok")
    with open(os.path.join(h, "timeline"), "a") as f:
        f.write(f"{time.time():.3f} preflight{n} start {act}\n")
    if act == "refuse":
        print("thermal preflight REFUSED: harness"); sys.exit(3)
    if act.startswith("sleep:"):
        time.sleep(float(act[6:]))
    r = tg.main(sys.argv[1:], sensor=SyntheticSensor())
    with open(os.path.join(h, "timeline"), "a") as f:
        f.write(f"{time.time():.3f} preflight{n} end rc={r}\n")
    sys.exit(r)
sys.exit(tg.main(sys.argv[1:], sensor=SyntheticSensor()))
'''
STUB_T0A = r'''#!/usr/bin/env python3
# harness stand-in for t0a_measure.py: records that it ran, then follows HARNESS_T0A (sleep:S | exit:N)
import os, sys, time
h = os.environ["HARNESS_DIR"]
open(os.path.join(h, "t0a_ran"), "w").write(" ".join(sys.argv[1:]))
act = os.environ.get("HARNESS_T0A", "sleep:8")
if act.startswith("sleep:"):
    time.sleep(float(act[6:])); sys.exit(0)
time.sleep(3); sys.exit(int(act[5:]))
'''
DRIVER = r'''set -uo pipefail
cd "$HARNESS_DIR"
log() { echo "[$(date '+%F %T')] $*"; }
wait_no_foreign() { :; }
env_record() { :; }
RUNS=$HARNESS_DIR/runs SEED=$HARNESS_DIR/seed CACHE=6.1 INPUTS="harness inputs"
export RR1_FOREIGN=qwse-harness-no-such-process
umask 077
set -o noclobber
mkdir -p "$RUNS"
eval "$(sed -n '/^suite() {/,/^}/p' "$HARNESS_RUNNER")"
suite "$HARNESS_NAME" "$HARNESS_DIR/no-server-log-*" -- harmless-placeholder
echo "suite returned $?"
'''


@unittest.skipUnless(user_systemd_ok(), "user systemd manager not reachable")
class RunnerPath(unittest.TestCase):
    """suite() of run_rr1_regression.sh, verbatim, with harmless stand-ins; real wrapper, guard and rr1_guard.py."""
    n = 0

    def setUp(self):
        RunnerPath.n += 1
        self.h = Path(tempfile.mkdtemp(prefix="tgrun-"))
        self.name = f"h{os.getpid()}r{RunnerPath.n}"
        sd = self.h / "scripts"
        sd.mkdir()
        shutil.copy2(WRAP, sd / "rr1_guarded_scope.sh")          # production wrapper, byte-identical
        shutil.copy2(RR1_GUARD, sd / "rr1_guard.py")             # production memory/contamination guard
        shutil.copy2(ROOT / "scripts" / "qwse_private.py", sd / "qwse_private.py")   # production private records
        (sd / "thermal_guard.py").write_text(STUB_GUARD.replace("@REAL@", str(GUARD)).replace("@DIR@", str(self.h)))
        (sd / "t0a_measure.py").write_text(STUB_T0A)
        (sd / "wait_idle.sh").write_text("#!/bin/bash\nexit 0\n")
        for f in sd.iterdir():
            f.chmod(0o755)
        (self.h / "seed" / "janas").mkdir(parents=True)
        (self.h / "seed" / "janas" / "a.txt").write_text("seed\n")
        digest = hashlib.sha256(b"seed\n").hexdigest()
        (self.h / "seed" / "SEED_MANIFEST.sha256").write_text(f"{digest}  a.txt\n")
        (self.h / "driver.sh").write_text(DRIVER)
        (self.h / "temp").write_text("50000")                     # synthetic Tctl, 50 C: the only thermal source
        self.sentinel = subprocess.Popen(["sleep", "900"], start_new_session=True)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("QWSE_THERMAL_TEST_", "HARNESS_"))}
        self.env.pop("LD_LIBRARY_PATH", None)
        self.home = Path(tempfile.mkdtemp(prefix="tgrun-home-"))   # artificial HOME, outside the scratch tree
        self.env.update(HARNESS_DIR=str(self.h), HARNESS_RUNNER=str(RUNNER), HARNESS_REAL_GUARD=str(GUARD),
                        HARNESS_NAME=self.name, HOME=str(self.home))
        self.assertEqual(hashlib.sha256((sd / "rr1_guarded_scope.sh").read_bytes()).hexdigest(),
                         hashlib.sha256(WRAP.read_bytes()).hexdigest())

    def tearDown(self):
        self.assertIsNone(self.sentinel.poll(), "a foreign process was terminated")
        self.sentinel.terminate()
        self.sentinel.wait()
        for u in (f"qwse-rr1-{self.name}.scope", f"qwse-thermal-{self.name}.service"):
            sc("stop", u)
        shutil.rmtree(self.h, ignore_errors=True)
        shutil.rmtree(self.home, ignore_errors=True)

    def run_suite(self, timeout=400, **env):
        t0 = time.time()
        r = subprocess.run(["bash", str(self.h / "driver.sh")], env={**self.env, **env}, capture_output=True,
                           text=True, timeout=timeout)
        self.took = time.time() - t0
        return r.returncode, r.stdout + r.stderr

    def run_dir(self):
        found = list((self.home / ".local/state/qwse/rr1-runs").glob(f"*_{self.name}"))
        return found[0] if found else None

    def j(self, suffix):
        d = self.run_dir()
        p = d / f"{self.name}.{suffix}" if d else None
        return json.loads(p.read_text()) if p and p.exists() else None

    def timeline(self):
        p = self.h / "timeline"
        return [ln.split() for ln in p.read_text().splitlines()] if p.exists() else []

    def assert_no_orphans(self):
        self.assertFalse(active(f"qwse-rr1-{self.name}.scope"))
        self.assertFalse(active(f"qwse-thermal-{self.name}.service"))
        self.assertFalse((self.h / "real_sensor_touched").exists(), "the real sensor was used")

    def set_temp(self, milli, frozen=False):
        (self.h / "temp.new").write_text(str(milli))
        os.replace(self.h / "temp.new", self.h / "temp")
        if frozen:
            (self.h / "frozen").touch()

    def when_watching(self, action, timeout=120):
        """Runs action() in a thread as soon as the guard service reports 'watching'."""
        def go():
            t0 = time.time()
            while time.time() - t0 < timeout:
                s = self.j("thermal.json")
                if s and s.get("status") == "watching":
                    action()
                    return
                time.sleep(0.5)
        th = threading.Thread(target=go, daemon=True)
        th.start()
        return th

    def assert_synthetic(self):
        s = self.j("thermal.json")
        self.assertEqual(s["sensor"]["driver"], "SYNTHETIC")
        self.assertTrue(s["sensor_injected"])
        self.assertFalse(s["test_mode"])                     # production timings and systemctl, not test mode
        self.assertEqual((s["thresholds_c"], s["interval_s"], s["stale_s"]),
                         ({"warn": 90.0, "stop_persistent": 95.0, "persist_s": 10.0, "stop_immediate": 100.0}, 2.0, 60.0))
        return s

    def test_r1_normal(self):
        rc, out = self.run_suite()
        self.assertEqual(rc, 0, out)
        self.assertIn("suite returned 0", out)
        self.assertIn(f"== {self.name} end rc=0", out)
        self.assertEqual(self.j("thermal.json")["status"], "scope ended")
        g = self.j("guard.json")
        self.assertIsNotNone(g["min_mem_available_gib"], "rr1_guard.py never saw the scope")
        self.assertTrue((self.h / "t0a_ran").exists())
        d = self.run_dir()                                   # every record in the private run directory, 0600
        self.assertEqual(stat_mode(d), 0o700)
        for n in ("inputs.sha256", "guard.json", "guard.out", "thermal.json", "thermal.events.jsonl", "wrapper.json",
                  "scope_exit"):
            self.assertEqual(stat_mode(d / f"{self.name}.{n}"), 0o600, n)
        self.assertEqual(self.j("wrapper.json")["records_ok"], True)
        s = self.assert_synthetic()
        self.assertIsNone(s["intervention"])
        ts = [float(x.split()[0]) for x in (self.h / "reads.watch").read_text().splitlines()]
        watch_gaps = [b - a for a, b in zip(ts, ts[1:]) if b - a > 1.0]     # waiting-for-scope checks are 0.25 s
        self.assertGreaterEqual(len(watch_gaps), 2, ts)
        self.assertTrue(all(1.5 < g < 3.5 for g in watch_gaps), watch_gaps)      # sampling every 2 s
        self.assert_no_orphans()

    def test_r2_runner_preflight_refused(self):
        rc, out = self.run_suite(HARNESS_PF1="refuse")
        self.assertEqual(rc, 3, out)
        self.assertIn("thermal preflight refused; runner ends", out)
        self.assertIsNone(self.j("guard.json"))            # rr1_guard.py never started
        self.assertIsNone(self.j("thermal.json"))          # guard never started
        self.assertFalse((self.h / "t0a_ran").exists())    # the command never ran
        self.assert_no_orphans()

    def test_r3_cooling_wait_before_rr1_guard(self):
        # scenario 9: the runner's preflight waits 75 s (> rr1_guard's 60 s scope window); production timeouts kept
        rc, out = self.run_suite(HARNESS_PF1="sleep:75")
        self.assertEqual(rc, 0, out)
        g = self.j("guard.json")
        tl = self.timeline()
        pf1_end = float(next(x for x in tl if x[1] == "preflight1" and x[2] == "end")[0])
        started = time.mktime(time.strptime(g["started"], "%Y-%m-%d %H:%M:%S"))
        self.assertGreaterEqual(started + 1, pf1_end, "rr1_guard.py started before the cooling wait ended")
        self.assertIsNotNone(g["min_mem_available_gib"], "rr1_guard.py never saw the scope")
        self.assertEqual(self.j("thermal.json")["status"], "scope ended")
        self.assert_no_orphans()

    def test_r4_wrapper_cooling_wait_after_rr1_guard_started(self):
        # the wrapper's own preflight (call 2) waits 70 s after rr1_guard.py has started: the memory guard must still
        # watch the suite (it used to give up after 60 s and leave the suite without memory protection)
        rc, out = self.run_suite(HARNESS_PF2="sleep:70")
        self.assertEqual(rc, 0, out)
        g = self.j("guard.json")
        self.assertIsNotNone(g["min_mem_available_gib"], "rr1_guard.py gave up before the scope started")
        self.assert_no_orphans()

    def test_r5_command_exit_code(self):
        rc, out = self.run_suite(HARNESS_T0A="exit:7")
        self.assertIn(f"== {self.name} end rc=7", out)
        self.assertIn("suite returned 0", out)               # a failing suite does not end the runner
        self.assert_no_orphans()

    def test_r6_wrapper_refused_after_rr1_guard_started(self):
        rc, out = self.run_suite(HARNESS_PF2="refuse")
        self.assertEqual(rc, 3, out)
        self.assertIn("runner ends", out)
        self.assertLess(self.took, 50, "the runner waited for rr1_guard.py's 60 s window instead of ending")
        self.assertFalse((self.h / "t0a_ran").exists())
        self.assert_no_orphans()

    def test_r7_thermal_stop_ends_runner(self):
        # the wrapper's thermal stop (exit 75, proven in E2E) must end the runner: a stand-in wrapper returns 75
        (self.h / "scripts" / "rr1_guarded_scope.sh").write_text('#!/bin/bash\necho 75 > "$3/$1.scope_exit"; exit 75\n')
        rc, out = self.run_suite()
        self.assertEqual(rc, 75, out)
        self.assertIn("runner ends", out)
        self.assertLess(self.took, 60, "rr1_guard.py kept waiting for a scope that never started")


    # ---- thresholds and sensor faults through the production runner path (synthetic temperatures only)
    def run_with(self, action, t0a="sleep:30", **env):
        self.when_watching(action)
        return self.run_suite(HARNESS_T0A=t0a, **env)

    def test_r8_warning_at_90(self):
        rc, out = self.run_with(lambda: self.set_temp(90000), t0a="sleep:16")
        self.assertEqual(rc, 0, out)
        s = self.assert_synthetic()
        self.assertGreater(s["warn_samples"], 0)
        self.assertIsNone(s["intervention"])
        self.assertEqual(s["status"], "scope ended")
        self.assert_no_orphans()

    def test_r9_94_warns_never_stops(self):
        rc, out = self.run_with(lambda: self.set_temp(94000), t0a="sleep:20")
        self.assertEqual(rc, 0, out)
        s = self.assert_synthetic()
        self.assertGreater(s["warn_samples"], 3)
        self.assertIsNone(s["intervention"])
        self.assert_no_orphans()

    def test_r10_95_for_less_than_10_s(self):
        def burst():
            self.set_temp(95000)
            time.sleep(6)
            self.set_temp(60000)
        rc, out = self.run_with(burst, t0a="sleep:22")
        self.assertEqual(rc, 0, out)
        s = self.assert_synthetic()
        self.assertGreaterEqual(s["max_c"], 95.0)
        self.assertIsNone(s["intervention"])
        self.assert_no_orphans()

    def test_r11_95_persistent_orderly_stop(self):
        rc, out = self.run_with(lambda: self.set_temp(95000), t0a="sleep:90")
        self.assertEqual(rc, 75, out)
        self.assertIn("runner ends", out)
        s = self.assert_synthetic()
        self.assertIn(">= 95 C for", s["intervention"]["reason"])
        self.assertTrue(s["status"].startswith("stopped:"), s["status"])
        self.assertIn(s["stop"]["outcome"], ("orderly_completed", "forced_completed"))
        self.assertLess(self.took, 80)
        self.assert_no_orphans()

    def test_r12_100_one_sample_immediate_stop(self):
        def spike():
            self.set_temp(100000)
            time.sleep(2.5)
            self.set_temp(50000)
        rc, out = self.run_with(spike, t0a="sleep:90")
        self.assertEqual(rc, 75, out)
        s = self.assert_synthetic()
        self.assertIn("immediate stop", s["intervention"]["reason"])
        self.assertTrue(s["status"].startswith("stopped:"), s["status"])
        self.assert_no_orphans()

    def test_r13_sensor_stops_updating(self):
        rc, out = self.run_with(lambda: self.set_temp(55000, frozen=True), t0a="sleep:150", timeout=400)
        self.assertEqual(rc, 75, out)
        s = self.assert_synthetic()
        self.assertIn("sensor not updating", s["intervention"]["reason"])
        self.assertTrue(s["status"].startswith("stopped:"), s["status"])
        self.assert_no_orphans()

    def test_r14_sensor_invalid(self):
        rc, out = self.run_with(lambda: self.set_temp("not-a-number"), t0a="sleep:90")
        self.assertEqual(rc, 75, out)
        s = self.assert_synthetic()
        self.assertIn("not numeric", s["intervention"]["reason"])
        self.assert_no_orphans()

    def test_r15_sensor_missing(self):
        rc, out = self.run_with(lambda: (self.h / "temp").unlink(), t0a="sleep:90")
        self.assertEqual(rc, 75, out)
        s = self.assert_synthetic()
        self.assertIn("unreadable", s["intervention"]["reason"])
        self.assert_no_orphans()

    def test_r16_guard_service_terminated(self):
        rc, out = self.run_with(lambda: sc("stop", f"qwse-thermal-{self.name}.service"), t0a="sleep:90")
        # the scope is BindsTo the guard and ends with it; the wrapper closes the guard record (E2E validation D2,
        # scenario 8) and its non-zero exit (74 records incomplete or 75) ends the runner
        self.assertIn(rc, (74, 75), out)
        self.assertIn("runner ends", out)
        s = self.j("thermal.json")
        self.assertFalse(s["protection_active"])
        self.assertLess(self.took, 80)
        self.assertTrue((self.h / "t0a_ran").exists())
        self.assert_no_orphans()

    def test_r17_scope_stopped(self):
        rc, out = self.run_with(lambda: (time.sleep(3), sc("stop", f"qwse-rr1-{self.name}.scope")), t0a="sleep:90")
        self.assertLess(self.took, 80)
        s = self.assert_synthetic()
        self.assertIsNone(s["intervention"])
        self.assertEqual(s["status"], "scope ended")
        self.assert_no_orphans()


if __name__ == "__main__":
    unittest.main()
