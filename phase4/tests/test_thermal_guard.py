"""Tests of scripts/thermal_guard.py and scripts/rr1_guarded_scope.sh with SIMULATED temperatures only.

No CPU load is generated: temperatures come from a test file, and every scope runs a harmless `sleep` (or a shell
that ignores SIGTERM and sleeps). Integration tests use the real USER systemd manager with qwse-tgtest-* units and
skip when it is not reachable.

  cd phase4 && python -m unittest tests.test_thermal_guard -v
"""
from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))
import _qwse_test_policy as _qwse_policy  # noqa: E402
_qwse_policy.module_gate(__file__, __name__)  # refuses before any other import (PHASE4_TEST_SAFETY_V2)

import contextlib
import io
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GUARD = ROOT / "scripts" / "thermal_guard.py"
WRAP = ROOT / "scripts" / "rr1_guarded_scope.sh"
spec = importlib.util.spec_from_file_location("thermal_guard", GUARD)
tg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tg)


def user_systemd_ok() -> bool:
    try:
        return subprocess.run(["systemctl", "--user", "is-system-running"], capture_output=True, timeout=5).returncode in (0, 1)
    except (OSError, subprocess.TimeoutExpired):
        return False


class Logic(unittest.TestCase):
    def run_series(self, series, dt=2.0):
        ev, out = tg.Evaluator(), []
        for i, c in enumerate(series):
            out.append(ev.step(i * dt, c)[0])
        return out

    def test_01_below_warn_no_action(self):
        self.assertEqual(set(self.run_series([45, 70, 89.9] * 20)), {"ok"})

    def test_02_warn_at_90(self):
        self.assertEqual(self.run_series([90.0]), ["warn"])

    def test_03_94_never_stops(self):
        self.assertEqual(set(self.run_series([94.9] * 100)), {"warn"})

    def test_04_95_shorter_than_10s_no_stop(self):
        # 95 C at t = 0..8 s (5 samples), then 94: no stop, and the persistence clock restarts
        r = self.run_series([95] * 5 + [94] + [95] * 5 + [80])
        self.assertNotIn("stop", r)

    def test_05_95_for_10s_stops(self):
        r = self.run_series([95] * 6)               # t = 0, 2, ..., 10 s
        self.assertEqual(r[:5], ["warn"] * 5)
        self.assertEqual(r[5], "stop")

    def test_06_100_immediate(self):
        self.assertEqual(self.run_series([60, 100.0]), ["ok", "stop"])
        self.assertIn("immediate", tg.Evaluator().step(0, 101)[1])

    def test_07_08_09_readings(self):
        d = Path(tempfile.mkdtemp())
        try:
            f = d / "t"
            with self.assertRaises(tg.SensorError):
                tg.read_celsius(str(d / "missing"))
            for raw in ("abc", "nan", "inf", "-5000", "0", "130000", ""):
                f.write_text(raw)
                with self.assertRaises(tg.SensorError, msg=raw):
                    tg.read_celsius(str(f))
            f.write_text("56875\n")
            self.assertEqual(tg.read_celsius(str(f)), 56.875)
            fr = tg.Freshness(60)
            fr.check(0, 50.0)
            fr.check(59, 50.0)
            with self.assertRaises(tg.SensorError):
                fr.check(60, 50.0)
            fr.check(61, 50.125)                       # a change resets it
        finally:
            shutil.rmtree(d)

    def test_ownership(self):
        uid, cg = os.getuid(), f"/user.slice/user-{os.getuid()}.slice/user@{os.getuid()}.service/app.slice/qwse-x.scope"
        good = {"Id": "qwse-x.scope", "LoadState": "loaded", "Description": "qwse run R1",
                "BindsTo": "qwse-thermal-R1.service", "ControlGroup": cg}
        f = lambda p, mine="/user.slice/x/qwse-thermal-R1.service": tg.ownership_problem(
            p, "qwse-x.scope", "R1", "qwse-thermal-R1.service", uid, mine)
        self.assertIsNone(f(good))
        self.assertIn("description", f({**good, "Description": "qwse run R2"}))
        self.assertIn("not bound", f({**good, "BindsTo": ""}))
        self.assertIn("not bound", f({**good, "BindsTo": "qwse-thermal-R2.service"}))
        self.assertIn("unit id", f({**good, "Id": "qwse-y.scope"}))
        self.assertIn("not under", f({**good, "ControlGroup": "/system.slice/qwse-x.scope"}))
        self.assertIn("inside", f(good, mine=cg))

    def test_real_sensor_discovery(self):
        if not tg.cpu_model().startswith(tg.EXPECTED_CPU):
            self.skipTest("not the verified CPU")
        s = tg.discover_sensor()
        self.assertEqual((s["driver"], s["label"]), ("k10temp", "Tctl"))
        c = tg.read_celsius(s["path"])
        self.assertTrue(1 < c < 125)

    def test_injected_sensor_api_only_and_production_logic(self):
        class Src:
            def __init__(self, vals):
                self.vals, self.i = vals, 0

            def describe(self):
                return {"driver": "SYNTHETIC", "label": "SYNTHETIC", "path": "synthetic"}

            def read(self):
                v = self.vals[min(self.i, len(self.vals) - 1)]
                self.i += 1
                if isinstance(v, Exception):
                    raise v
                return v

        def no_real():
            raise AssertionError("the real sensor was used")
        real = tg.discover_sensor
        tg.discover_sensor = no_real
        self.addCleanup(setattr, tg, "discover_sensor", real)
        quiet = contextlib.redirect_stdout(io.StringIO())
        with quiet:
            self.assertEqual(tg.main(["preflight"], sensor=Src([50.0, 50.125] * 20)), 0)
            self.assertEqual(tg.main(["preflight"], sensor=Src([50.0])), 3)              # not updating
            self.assertEqual(tg.main(["preflight"], sensor=Src([92.0, 92.125] * 20)), 3)  # >= 90 C: too hot
            self.assertEqual(tg.main(["preflight"], sensor=Src([tg.SensorError("sensor value not numeric")])), 3)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(tg.main(["preflight", "--test-sensor", "/x"], sensor=Src([50.0])), 3)
            with self.assertRaises(SystemExit):                      # no CLI option can inject a sensor
                tg.main(["preflight", "--sensor", "synthetic"])
        self.assertEqual((tg.WARN_C, tg.PERSIST_C, tg.PERSIST_S, tg.IMMEDIATE_C, tg.INTERVAL_S), (90.0, 95.0, 10.0, 100.0, 2.0))

    def test_cli_refusals(self):
        r = subprocess.run([sys.executable, str(GUARD), "watch", "--run-id", "x", "--unit", "qwse-tgtest-a.scope",
                            "--out", "/nonexistent"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 3)           # test units need test mode
        r = subprocess.run([sys.executable, str(GUARD), "watch", "--run-id", "x", "--unit", "qwse-rr1-a.scope",
                            "--out", "/nonexistent", "--test-sensor", "/x"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 3)           # test mode never watches a real rr1 unit
        r = subprocess.run([sys.executable, str(GUARD), "watch", "--run-id", "../x", "--unit", "qwse-a.scope",
                            "--out", "/nonexistent"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 3)


@unittest.skipUnless(user_systemd_ok(), "user systemd manager not reachable")
class Integration(unittest.TestCase):
    n = 0

    def setUp(self):
        Integration.n += 1
        self.d = Path(tempfile.mkdtemp(prefix="tgtest-"))
        self.sensor = self.d / "temp"
        self.set_temp(60000)
        self.rid = f"tg{os.getpid()}x{Integration.n}"
        self.unit = f"qwse-tgtest-{os.getpid()}-{Integration.n}"
        # a foreign process outside every test unit: it must survive every test
        self.sentinel = subprocess.Popen(["sleep", "600"], start_new_session=True)
        self.env = {**os.environ, "QWSE_THERMAL_TEST_SENSOR": str(self.sensor), "QWSE_THERMAL_TEST_INTERVAL": "0.5"}
        self.env.pop("LD_LIBRARY_PATH", None)

    def tearDown(self):
        self.assertIsNone(self.sentinel.poll(), "a foreign process was terminated")
        self.sentinel.terminate()
        self.sentinel.wait()
        for u in (f"{self.unit}.scope", f"qwse-thermal-{self.rid}.service", f"{self.unit}-other.scope",
                  f"{self.unit}-logger.service"):
            subprocess.run(["systemctl", "--user", "stop", u], capture_output=True)
        shutil.rmtree(self.d, ignore_errors=True)

    def set_temp(self, raw) -> None:
        tmp = self.sensor.with_suffix(".tmp")
        tmp.write_text(str(raw))
        os.replace(tmp, self.sensor)

    def start(self, *cmd, env=None):
        return subprocess.Popen(["bash", str(WRAP), self.rid, self.unit, str(self.d / "out"), "--", *cmd],
                                env=env or self.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    def state(self) -> dict:
        try:
            return json.loads((self.d / "out" / f"{self.rid}.thermal.json").read_text())
        except (OSError, ValueError):
            return {}

    def wait_status(self, status, timeout=20):
        t0 = time.time()
        while time.time() - t0 < timeout:
            if self.state().get("status") == status:
                return self.state()
            time.sleep(0.2)
        self.fail(f"status {status!r} not reached; state {self.state().get('status')!r}")

    def active(self, unit) -> bool:
        return subprocess.run(["systemctl", "--user", "is-active", "--quiet", unit]).returncode == 0

    def events(self) -> list[dict]:
        p = self.d / "out" / f"{self.rid}.thermal.events.jsonl"
        return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []

    def finish(self, p, timeout=60):
        out, _ = p.communicate(timeout=timeout)
        return p.returncode, out

    # ---- normal operation, warnings, persistence
    def test_i01_normal_run_and_independence(self):
        p = self.start("sleep", "4")
        s = self.wait_status("watching")
        self.assertTrue(s["protection_active"])
        self.assertTrue(s["guard_cgroup"].endswith(f"qwse-thermal-{self.rid}.service"))
        self.assertTrue(s["scope"]["control_group"].endswith(f"{self.unit}.scope"))
        self.assertNotEqual(s["guard_cgroup"], s["scope"]["control_group"])
        self.assertTrue(s["scope"]["pids_at_attach"])
        rc, out = self.finish(p)
        s = self.state()
        self.assertEqual(rc, 0, out)
        self.assertEqual((s["status"], s["exit_code"], s["intervention"]), ("scope ended", 0, None))
        self.assertGreater(s["samples"], 0)
        self.assertFalse(s["protection_active"])

    def test_i02_i03_i04_warn_94_and_short_95(self):
        p = self.start("sleep", "16")
        self.wait_status("watching")
        self.set_temp(90000)
        time.sleep(1.5)
        self.set_temp(94000)
        time.sleep(2)
        self.set_temp(95000)
        time.sleep(6)                                  # < 10 s
        self.set_temp(80000)
        rc, out = self.finish(p)
        s = self.state()
        self.assertEqual(rc, 0, out)
        self.assertIsNone(s["intervention"])
        self.assertGreater(s["warn_samples"], 0)
        self.assertIsNotNone(s["first_warn_at"])
        self.assertTrue(any(e["event"] == "warn" for e in self.events()))

    def test_i05_95_persistent_stops(self):
        p = self.start("sleep", "120")
        self.wait_status("watching")
        t0 = time.time()
        self.set_temp(95500)
        rc, out = self.finish(p)
        took = time.time() - t0
        s = self.state()
        self.assertEqual(rc, 75, out)
        self.assertIn("for 10 s", s["intervention"]["reason"])
        self.assertGreaterEqual(took, 10)
        self.assertLess(took, 30)
        self.assertTrue(s["stop"]["orderly"] and s["stop"]["all_terminated"])
        self.assertFalse(self.active(f"{self.unit}.scope"))

    def test_i06_i12_100_immediate_orderly_stop(self):
        p = self.start("sleep", "120")
        s = self.wait_status("watching")
        pids = s["scope"]["pids_at_attach"]
        t0 = time.time()
        self.set_temp(100000)
        rc, out = self.finish(p)
        s = self.state()
        self.assertEqual(rc, 75, out)
        self.assertLess(time.time() - t0, 10)
        self.assertIn("immediate", s["intervention"]["reason"])
        self.assertEqual(s["intervention"]["celsius"], 100.0)
        self.assertEqual(s["exit_code"], tg.EXIT_THERMAL)
        self.assertTrue(s["stop"]["orderly"])
        self.assertFalse(s["stop"]["forced"])
        self.assertEqual(s["stop"]["remaining_pids"], [])
        for pid in pids:
            self.assertFalse(Path(f"/proc/{pid}").exists() and tg.pid_in_cgroup(pid, s["scope"]["control_group"]))

    # ---- sensor failures
    def test_i07a_sensor_absent_at_start(self):
        self.sensor.unlink()
        rc, out = self.finish(self.start("sleep", "30"))
        self.assertEqual(rc, 3, out)
        self.assertIn("preflight refused", out)
        self.assertFalse(self.active(f"{self.unit}.scope"))
        self.assertEqual(self.state(), {})            # the guard was never started

    def test_i07b_sensor_disappears(self):
        p = self.start("sleep", "120")
        self.wait_status("watching")
        self.sensor.unlink()
        rc, out = self.finish(p)
        s = self.state()
        self.assertEqual((rc, s["exit_code"]), (75, tg.EXIT_SENSOR), out)
        self.assertIn("sensor failure", s["intervention"]["reason"])
        self.assertIsNone(s["intervention"]["celsius"])        # no value invented
        self.assertFalse(self.active(f"{self.unit}.scope"))

    def test_i08_sensor_stale(self):
        env = {**self.env, "QWSE_THERMAL_TEST_STALE_S": "4"}
        p = self.start("sleep", "120", env=env)
        self.wait_status("watching")
        rc, out = self.finish(p)
        s = self.state()
        self.assertEqual((rc, s["exit_code"]), (75, tg.EXIT_SENSOR), out)
        self.assertIn("not updating", s["intervention"]["reason"])

    def test_i09_non_numeric(self):
        p = self.start("sleep", "120")
        self.wait_status("watching")
        self.set_temp("garbage")
        rc, out = self.finish(p)
        s = self.state()
        self.assertEqual((rc, s["exit_code"]), (75, tg.EXIT_SENSOR), out)
        self.assertIn("not numeric", s["intervention"]["reason"])

    # ---- scope identity
    def guard_service(self, unit, extra=()):
        subprocess.run(["systemd-run", "--user", f"--unit=qwse-thermal-{self.rid}", "--collect", "-q",
                        "/usr/bin/python3", str(GUARD), "watch", "--run-id", self.rid, "--unit", unit,
                        "--out", str(self.d / "out"), "--test-sensor", str(self.sensor), "--interval", "0.5", *extra],
                       check=True)

    def wait_guard_end(self, timeout=30):
        t0 = time.time()
        while self.active(f"qwse-thermal-{self.rid}.service") and time.time() - t0 < timeout:
            time.sleep(0.3)
        self.assertFalse(self.active(f"qwse-thermal-{self.rid}.service"))

    def test_i10_scope_missing(self):
        self.guard_service(f"{self.unit}.scope", ("--appear-timeout", "3"))
        self.wait_guard_end()
        s = self.state()
        self.assertEqual((s["status"], s["exit_code"]), ("scope not found", tg.EXIT_SCOPE))
        self.assertFalse(s["protection_active"])

    def test_i11_scope_of_another_session_refused_and_untouched(self):
        other = subprocess.Popen(["systemd-run", "--user", "--scope", f"--unit={self.unit}-other",
                                  "--description=qwse run SOMEONE-ELSE", "-q", "sleep", "60"])
        for _ in range(40):
            if self.active(f"{self.unit}-other.scope"):
                break
            time.sleep(0.2)
        self.guard_service(f"{self.unit}-other.scope")
        self.wait_guard_end()
        s = self.state()
        self.assertEqual(s["status"], "refused: scope does not belong to this run")
        self.assertIn("description", s["reason"])
        self.assertIsNone(s["intervention"])
        self.assertTrue(self.active(f"{self.unit}-other.scope"), "the foreign scope was touched")
        subprocess.run(["systemctl", "--user", "stop", f"{self.unit}-other.scope"])
        other.wait(timeout=20)

    def test_i13_orderly_stop_timeout_then_forced(self):
        env = {**self.env, "QWSE_THERMAL_TEST_STOP_TIMEOUT": "3"}
        p = self.start("bash", "-c", "trap '' TERM; while :; do sleep 1; done", env=env)
        self.wait_status("watching")
        self.set_temp(100000)
        rc, out = self.finish(p)
        s = self.state()
        self.assertEqual(rc, 75, out)
        self.assertFalse(s["stop"]["orderly"])
        self.assertTrue(s["stop"]["forced"])
        self.assertTrue(s["stop"]["all_terminated"], s["stop"])
        self.assertTrue(any(e["event"] == "force" for e in self.events()))

    def test_i14_systemd_communication_error(self):
        cnt = self.d / "count"
        fake = self.d / "systemctl"
        # passes the first 6 calls through to systemctl, then fails like an unreachable manager
        fake.write_text(f"#!/bin/bash\nn=$(cat {cnt} 2>/dev/null || echo 0); echo $((n+1)) > {cnt}\n"
                        f"[ $n -lt 6 ] && exec systemctl \"$@\"\necho 'Failed to connect to bus' >&2; exit 1\n")
        fake.chmod(0o755)
        env = {**self.env, "THERMAL_GUARD_SYSTEMCTL": str(fake)}
        p = self.start("sleep", "120", env=env)
        rc, out = self.finish(p)
        s = self.state()
        self.assertEqual(s["exit_code"], tg.EXIT_SYSTEMD, out)
        self.assertIn("systemd communication lost", s["intervention"]["reason"])
        self.assertFalse(s["protection_active"])
        self.assertIsNotNone(s["stop"]["error"])               # the guard's own stop request could not be sent
        self.assertFalse(s["stop"]["forced"])                  # a failed kill request is not recorded as forced
        self.assertNotEqual(rc, 0)
        self.assertFalse(self.active(f"{self.unit}.scope"))    # the guard's exit stopped it through BindsTo

    def test_i15_logger_restart_does_not_affect_guard(self):
        log = f"{self.unit}-logger"
        subprocess.run(["systemd-run", "--user", f"--unit={log}", "--collect", "-q", "sleep", "60"], check=True)
        p = self.start("sleep", "8")
        self.wait_status("watching")
        subprocess.run(["systemctl", "--user", "stop", f"{log}.service"], check=True)
        subprocess.run(["systemd-run", "--user", f"--unit={log}", "--collect", "-q", "sleep", "60"], check=True)
        time.sleep(1)
        self.assertEqual(self.state()["status"], "watching")
        rc, out = self.finish(p)
        self.assertEqual((rc, self.state()["status"]), (0, "scope ended"), out)

    def test_i16a_guard_sigterm(self):
        p = self.start("sleep", "120")
        self.wait_status("watching")
        subprocess.run(["systemctl", "--user", "kill", "--signal=SIGTERM", f"qwse-thermal-{self.rid}.service"])
        rc, out = self.finish(p)
        s = self.state()
        self.assertEqual((rc, s["exit_code"]), (75, tg.EXIT_INTERRUPTED), out)
        self.assertIn("guard interrupted", s["intervention"]["reason"])
        self.assertFalse(self.active(f"{self.unit}.scope"))

    def test_i16b_guard_sigkill_stops_scope_via_bindsto(self):
        p = self.start("sleep", "120")
        s = self.wait_status("watching")
        pids = s["scope"]["pids_at_attach"]
        subprocess.run(["systemctl", "--user", "kill", "--signal=SIGKILL", f"qwse-thermal-{self.rid}.service"])
        rc, out = self.finish(p)
        self.assertNotEqual(rc, 0, out)
        self.assertFalse(self.active(f"{self.unit}.scope"))
        time.sleep(0.5)
        for pid in pids:
            self.assertFalse(Path(f"/proc/{pid}").exists() and tg.pid_in_cgroup(pid, s["scope"]["control_group"]))
        # killed: the guard wrote no final record; the wrapper closes it so it never keeps claiming protection
        self.assertEqual(self.state()["status"], "guard ended without a final record")
        self.assertFalse(self.state()["protection_active"])

    def test_no_guard_no_scope(self):
        r = subprocess.run(["systemd-run", "--user", "--scope", f"--unit={self.unit}",
                            f"-p", f"BindsTo=qwse-thermal-{self.rid}.service", f"-p", f"After=qwse-thermal-{self.rid}.service",
                            "-q", "touch", str(self.d / "ran")], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse((self.d / "ran").exists())

    def test_wrapper_refuses_test_mode_on_rr1_unit(self):
        r = subprocess.run(["bash", str(WRAP), self.rid, "qwse-rr1-x", str(self.d / "out"), "--", "touch",
                            str(self.d / "ran")], env=self.env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 3)
        self.assertFalse((self.d / "ran").exists())


if __name__ == "__main__":
    unittest.main()
