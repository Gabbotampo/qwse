"""Synthetic tests of p5_thermal_watcher.py (v2): fake sensors, a fake clock, fake /proc for the readiness probes,
real short-lived child processes for the stop procedure, temporary state directories. The three real P5 activities
are never started; no network, no weight file, no artificial heat load.

  QWSE_TEST_TMP=<scratch dir> python -I -B test_p5_thermal_watcher.py -v
"""
from __future__ import annotations

import fcntl
import hashlib
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p5_thermal_watcher as w  # noqa: E402

tg = w.tg
TMP = os.environ.get("QWSE_TEST_TMP") or None
PY = sys.executable
RUNNER_SHA_AT_IMPORT = hashlib.sha256(w.RUNNER.read_bytes()).hexdigest()


class Seq:
    """Returns successive values, repeating the last one; an Exception value is raised."""

    def __init__(self, vals):
        self.vals, self.i = list(vals), 0

    def __call__(self):
        v = self.vals[min(self.i, len(self.vals) - 1)]
        self.i += 1
        if isinstance(v, BaseException):
            raise v
        return v


def varying(base, n):
    """n readings near `base`, never two equal in a row (a real Tctl moves)."""
    return [base + (0.125 if i % 2 else 0.0) for i in range(n)]


class Clock:
    """Fake monotonic clock: sleep() advances it, with a tiny real sleep so real children can progress."""

    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t

    def sleep(self, s):
        self.t += s
        time.sleep(min(s, 0.005))


def procs_factory(extra=None, hot=None):
    """Fake /proc: an idle process, optional extra (comm, cmd), optional hot process gaining 100 % CPU per call."""
    state = {"t": 0}

    def f():
        state["t"] += 1
        d = {11: ("bash", "bash", 10)}
        if extra:
            for i, (c, cmd) in enumerate(extra):
                d[100 + i] = (c, cmd, 5)
        if hot:
            d[200] = (hot, hot, state["t"] * 10_000)             # far above 50 % per interval
        return d
    return f


def env(tmp, tctl=None, procs=None, mem=8 * 2**30, load=0.5, swap=None, boot="boot-A",
        runner_text="AUTHORISED_SESSIONS: frozenset = frozenset()\n", pins=None):
    runner = Path(tempfile.mkdtemp(dir=tmp)) / "f2_run.py"                 # one runner file per environment
    runner.write_text(runner_text)
    clk = Clock()
    t = tctl if callable(tctl) else Seq(tctl if tctl is not None else varying(70.0, 5000))
    return w.Env(tctl=t, procs=procs or procs_factory(), meminfo=lambda: {"MemAvailable": mem},
                 swap_pages=swap or Seq([0]), load1=lambda: load, boot_id=lambda: boot, pins=pins or {},
                 runner=runner, clk_tck=100, clock=clk, sleep=clk.sleep)


def fake_phase(key, state, cmd, ok=True, report_dir=None, record=None):
    def verify(out, rc, log):
        if record is not None:
            record.append(key)
        return (ok and rc == 0), {"status": "completed" if rc == 0 else "aborted", "rc": rc}

    def report(out, info):
        p = Path(report_dir) / f"{key}.md"
        return f"# {key}\n{json.dumps(info)}\n", p
    return w.Phase(key, state, lambda out: cmd, verify, report, cwd=Path(report_dir))


def alive(pid):
    s = w.proc_stat(pid)
    if s is None:
        return False
    try:
        return Path(f"/proc/{pid}/stat").read_text().split(")")[1].split()[0] != "Z"
    except OSError:
        return False


def wait_until(cond, timeout=10.0):
    t0 = time.monotonic()
    while time.monotonic() - t0 < timeout:
        if cond():
            return True
        time.sleep(0.02)
    return cond()


class WatcherTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._gai = socket.getaddrinfo
        socket.getaddrinfo = lambda *a, **k: (_ for _ in ()).throw(OSError("no network in tests"))

    @classmethod
    def tearDownClass(cls):
        socket.getaddrinfo = cls._gai

    def setUp(self):
        self.t = tempfile.TemporaryDirectory(dir=TMP)
        self.d = Path(self.t.name)
        (self.d / "docs").mkdir()
        # a stand-in for a user's process (cmdline says "cargo build"): it must survive every scenario
        self.user = subprocess.Popen([PY, "-c", "import time; time.sleep(120)", "cargo", "build"], start_new_session=True)

    def tearDown(self):
        self.assertTrue(alive(self.user.pid), "a process foreign to QWSE was terminated")
        self.user.kill()
        self.user.wait()
        self.t.cleanup()

    def make(self, env_, phases, max_checks=40, **kw):
        reports = [self.d / "docs" / f"{p.key}.md" for p in phases] + [self.d / "docs/exec.md"]
        return w.Watcher(state_dir=self.d / "state", env=env_, phases=phases, interval=30.0, poll=2.0,
                         report_paths=reports, exec_report=self.d / "docs/exec.md", max_checks=max_checks, **kw)

    def three_ok_phases(self, record, cmd=None):
        cmd = cmd or [PY, "-c", "print('ok')"]
        return [fake_phase(k, s, cmd, report_dir=self.d / "docs", record=record) for k, s in
                (("census", "RUNNING_CENSUS"), ("gate_up", "RUNNING_GATE_UP"), ("synthetic_merger", "RUNNING_SYNTHETIC_MERGER"))]

    def long_census(self, rec, script="import time; time.sleep(60)"):
        ph = self.three_ok_phases(rec)
        ph[0] = fake_phase("census", "RUNNING_CENSUS", [PY, "-c", script], report_dir=self.d / "docs", record=rec)
        return ph

    def state(self):
        return json.loads((self.d / "state/state.json").read_text())

    def rows(self):
        return [json.loads(l) for l in (self.d / "state/checks.jsonl").read_text().splitlines()]

    def events(self, kind):
        return [r for r in self.rows() if r.get("event") == kind]

    # ---------------------------------------------------------------- scenario 1: normal temperature
    def test_01_normal_temperature_full_sequence_once_each(self):
        rec = []
        wt = self.make(env(self.d), self.three_ok_phases(rec))
        self.assertEqual(wt.run(), 0)
        s = self.state()
        self.assertEqual(s["state"], "COMPLETED")
        self.assertEqual(rec, ["census", "gate_up", "synthetic_merger"])
        self.assertTrue(all(v["status"] == "completed" and len(v["report_sha256"]) == 64 for v in s["phases"].values()))
        checks = [r for r in self.rows() if "event" not in r]
        self.assertEqual(len(checks), 3 * 4)                         # a fresh baseline + 3 good checks before each phase
        self.assertEqual(self.events("thermal_warning") + self.events("thermal_stop"), [])
        self.assertIn("Watcher run", (self.d / "docs/exec.md").read_text())
        self.assertEqual(self.make(env(self.d), self.three_ok_phases(rec)).run(), 2)      # never rerun
        self.assertEqual(rec, ["census", "gate_up", "synthetic_merger"])

    # ---------------------------------------------------------------- scenario 2: above 90 C
    def test_02a_90_while_waiting_is_an_explicit_warning(self):
        rec = []
        temps = [92.0, 92.125, 91.0, 85.0, 70.0] + varying(70.0, 5000)
        self.assertEqual(self.make(env(self.d, tctl=temps), self.three_ok_phases(rec)[:1]).run(), 0)
        ev = self.events("thermal_warning")
        self.assertEqual(len(ev), 1)                                  # edge-triggered: one event per episode
        self.assertEqual((ev[0]["context"], ev[0]["level"]), ("waiting", "warn"))
        self.assertIn("no QWSE activity", ev[0]["action"])
        self.assertEqual(self.state()["thermal_warnings"], 3)         # three checks at >= 90
        checks = [r for r in self.rows() if "event" not in r]
        self.assertEqual([r["thermal"] for r in checks[:4]], ["warn", "warn", "warn", "ok"])

    def test_02b_90_during_phase_warns_without_stopping(self):
        rec = []
        ph = self.long_census(rec, "import time; time.sleep(0.4)")
        temps = varying(70.0, 4) + varying(91.0, 5000)
        self.assertEqual(self.make(env(self.d, tctl=temps), ph[:1]).run(), 0)
        s = self.state()
        self.assertEqual(s["phases"]["census"]["status"], "completed")
        self.assertGreater(s["phases"]["census"]["thermal_warning_samples"], 0)
        ev = [e for e in self.events("thermal_warning") if e["context"] == "census"]
        self.assertEqual(len(ev), 1)
        self.assertEqual(self.events("thermal_stop"), [])

    # ---------------------------------------------------------------- scenarios 3-5: 95 C and 100 C
    def test_03_95_for_less_than_10_s_does_not_stop(self):
        rec = []
        ph = self.long_census(rec, "import time; time.sleep(0.5)")
        temps = varying(70.0, 4) + [96.0, 96.125, 96.0, 96.125] + varying(85.0, 5000)   # 4 samples x 2 s = 8 s
        self.assertEqual(self.make(env(self.d, tctl=temps), ph[:1]).run(), 0)
        self.assertEqual(self.state()["phases"]["census"]["status"], "completed")
        self.assertEqual(self.events("thermal_stop"), [])

    def test_04_95_for_10_s_stops_orderly_and_no_next_phase(self):
        rec = []
        ph = self.long_census(rec)
        temps = varying(70.0, 4) + varying(96.0, 5000)
        t0 = time.monotonic()
        self.assertEqual(self.make(env(self.d, tctl=temps), ph).run(), 1)
        self.assertLess(time.monotonic() - t0, 20)
        s = self.state()
        self.assertEqual((s["state"], s["phases"]["census"]["status"], s["phases"]["gate_up"]["status"]),
                         ("PAUSED_THERMAL", "stopped_thermal", "pending"))
        self.assertEqual(s["phases"]["census"]["stop_kind"], "persistent")
        self.assertIn("95", s["phases"]["census"]["reason"])
        stop = self.events("stop")[0]
        self.assertEqual(stop["signalled"][0], ["SIGTERM", "group", s["phases"]["census"]["child_pid"]])
        self.assertFalse(alive(s["phases"]["census"]["child_pid"]))
        self.assertEqual(rec, [])
        # the stop needed exactly 10 s of readings at >= 95 C: 5 samples, 2 s apart, after the first
        samples = s["phases"]["census"]["tctl_samples"]
        self.assertEqual(samples, 6)

    def test_05_100_stops_immediately(self):
        rec = []
        temps = varying(70.0, 4) + [100.5] * 5000
        self.assertEqual(self.make(env(self.d, tctl=temps), self.long_census(rec)).run(), 1)
        s = self.state()
        self.assertEqual((s["phases"]["census"]["status"], s["phases"]["census"]["stop_kind"]), ("stopped_thermal", "immediate"))
        self.assertIn("100", s["phases"]["census"]["reason"])
        self.assertEqual(s["phases"]["census"]["tctl_samples"], 1)    # the first reading at >= 100 C stops

    # ---------------------------------------------------------------- scenarios 6-8: sensor faults
    def test_06_missing_sensor(self):
        for exc in (tg.SensorError("no k10temp hwmon with a Tctl label"), FileNotFoundError("/sys/class/hwmon/hwmon4/temp1_input")):
            with self.subTest(exc=type(exc).__name__):
                shutil.rmtree(self.d / "state", ignore_errors=True)
                rec = []
                self.assertEqual(self.make(env(self.d, tctl=[exc] * 100), self.three_ok_phases(rec), max_checks=5).run(), 1)
                self.assertTrue(all("Tctl unreadable" in r["reasons"] for r in self.rows() if "event" not in r))
                self.assertEqual(len(self.events("sensor_error")), 1)
                self.assertEqual(rec, [])
                shutil.rmtree(self.d / "state")
                rec = []
                self.assertEqual(self.make(env(self.d, tctl=varying(70.0, 4) + [exc] * 100), self.long_census(rec)).run(), 1)
                s = self.state()
                self.assertEqual((s["state"], s["phases"]["census"]["stop_kind"]), ("PAUSED_THERMAL", "sensor"))
                self.assertFalse(alive(s["phases"]["census"]["child_pid"]))

    def test_07_impossible_or_non_numeric_values(self):
        for bad in (float("nan"), float("inf"), -5.0, 0.0, 125.0, 300.0, "abc", None, True, [70]):
            with self.subTest(bad=repr(bad)):
                shutil.rmtree(self.d / "state", ignore_errors=True)
                rec = []
                self.assertEqual(self.make(env(self.d, tctl=[bad] * 100), self.three_ok_phases(rec), max_checks=4).run(), 1)
                self.assertEqual(rec, [])
                shutil.rmtree(self.d / "state")
                self.assertEqual(self.make(env(self.d, tctl=varying(70.0, 4) + [bad] * 100), self.long_census(rec)).run(), 1)
                self.assertEqual(self.state()["phases"]["census"]["stop_kind"], "sensor")
        # a sensor that stops updating during a phase (same value for >= 60 s) is a sensor fault
        shutil.rmtree(self.d / "state")
        rec = []
        self.assertEqual(self.make(env(self.d, tctl=varying(70.0, 4) + [70.0] * 5000), self.long_census(rec)).run(), 1)
        s = self.state()
        self.assertEqual(s["phases"]["census"]["stop_kind"], "sensor")
        self.assertIn("not updating", s["phases"]["census"]["reason"])

    def test_08_temporary_sensor_error(self):
        rec = []
        temps = [70.0, OSError("EIO"), 70.125, 70.0, 70.125] + varying(70.0, 5000)
        self.assertEqual(self.make(env(self.d, tctl=temps), self.three_ok_phases(rec)[:1]).run(), 0)
        checks = [r for r in self.rows() if "event" not in r]
        self.assertEqual([r["consecutive_ok"] for r in checks[:5]], [0, 0, 1, 2, 3])   # baseline, error resets, then 3 OK
        self.assertEqual(rec, ["census"])
        # during a phase even one failed reading stops the activity (no heavy work without thermal control)
        shutil.rmtree(self.d / "state")
        rec = []
        temps = varying(70.0, 4) + [70.0, OSError("EIO")] + varying(70.0, 5000)
        self.assertEqual(self.make(env(self.d, tctl=temps), self.long_census(rec)).run(), 1)
        self.assertEqual(self.state()["phases"]["census"]["stop_kind"], "sensor")

    # ---------------------------------------------------------------- scenario 9: children of the QWSE process
    def test_09_children_of_the_activity_are_stopped_too(self):
        pidfile = self.d / "kids.json"
        script = textwrap.dedent(f"""
            import json, subprocess, sys, time
            a = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])                        # same group
            b = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"], start_new_session=True)  # own session
            c = subprocess.Popen([sys.executable, "-c", "import signal, time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(60)"])
            open({str(pidfile)!r}, "w").write(json.dumps([a.pid, b.pid, c.pid]))
            time.sleep(60)
        """)
        rec = []
        temps = varying(70.0, 4) + varying(70.0, 400) + [101.0] * 5000
        ph = self.long_census(rec, script)
        self.assertEqual(self.make(env(self.d, tctl=temps), ph).run(), 1)
        kids = json.loads(pidfile.read_text())
        s = self.state()
        self.assertTrue(wait_until(lambda: not any(alive(p) for p in kids + [s["phases"]["census"]["child_pid"]])))
        sig = self.events("stop")[0]["signalled"]
        self.assertIn(["SIGTERM", "pid", kids[1]], sig)              # the setsid grandchild, by verified descent
        self.assertTrue(any(x[0] == "SIGKILL" for x in sig))          # the SIGTERM-ignoring grandchild needed SIGKILL
        self.assertNotIn(self.user.pid, [x[2] for x in sig])

    # ---------------------------------------------------------------- scenario 10: concurrent user compilation
    def test_10_user_compilation_blocks_and_is_never_touched(self):
        for e in (env(self.d, procs=procs_factory(extra=[("rustc", "rustc --crate-name x")])),
                  env(self.d, procs=procs_factory(extra=[("bash", "/bin/bash buildslot.sh cargo test -p horizon")])),
                  env(self.d, procs=procs_factory(extra=[("cargo", "cargo test")])),
                  env(self.d, procs=procs_factory(extra=[("horizon_native_", "horizon_native_java")])),
                  env(self.d, procs=procs_factory(hot="java")),
                  env(self.d, load=4.0), env(self.d, mem=3 * 2**30),
                  env(self.d, swap=Seq(list(range(0, 10**7, 10**5))))):
            with self.subTest():
                rec = []
                shutil.rmtree(self.d / "state", ignore_errors=True)
                self.assertEqual(self.make(e, self.three_ok_phases(rec), max_checks=8).run(), 1)
                self.assertEqual(rec, [])
                self.assertEqual(self.state()["state"], "FAILED")      # test bound reached, never READY
        # a compilation that starts while a phase runs: the phase is stopped at 100 C, the compiler is not touched
        shutil.rmtree(self.d / "state")
        rec = []
        self.assertEqual(self.make(env(self.d, tctl=varying(70.0, 4) + [100.0] * 50), self.long_census(rec)).run(), 1)
        self.assertNotIn(self.user.pid, [x[2] for x in self.events("stop")[0]["signalled"]])

    # ---------------------------------------------------------------- scenarios 11-14: crash, reboot, corrupt state, double start
    def _driver(self, phase_script):
        drv = self.d / "driver.py"
        drv.write_text(textwrap.dedent(f"""
            import sys
            sys.path.insert(0, {str(HERE)!r}); sys.path.insert(0, {str(Path(__file__).resolve().parent)!r})
            import p5_thermal_watcher as w, test_p5_thermal_watcher as T
            from pathlib import Path
            d = Path({str(self.d)!r})
            e = T.env(d)
            ph = [T.fake_phase("census", "RUNNING_CENSUS", [sys.executable, "-c", {phase_script!r}], report_dir=d / "docs")]
            wt = w.Watcher(state_dir=d / "state", env=e, phases=ph, interval=30.0, poll=2.0,
                           report_paths=[d / "docs/census.md", d / "docs/exec.md"], exec_report=d / "docs/exec.md", max_checks=40)
            raise SystemExit(wt.run())
        """))
        return subprocess.Popen([PY, "-I", "-B", str(drv)], env=dict(os.environ, QWSE_TEST_TMP=str(self.d)))

    def _child_from_state(self):
        def get():
            try:
                return self.state()["phases"]["census"].get("child_pid")
            except (OSError, ValueError, KeyError):
                return None
        self.assertTrue(wait_until(lambda: get() is not None and alive(get()), 20))
        return get()

    def test_11_watcher_crash_kills_the_child_and_never_restarts(self):
        drv = self._driver("import time; time.sleep(60)")
        child = self._child_from_state()
        drv.send_signal(signal.SIGKILL)                               # crash: no handler, no cleanup
        drv.wait()
        self.assertTrue(wait_until(lambda: not alive(child)), "child survived the watcher (PDEATHSIG)")
        self.assertEqual(self.state()["state"], "RUNNING_CENSUS")    # what a crash leaves behind
        rec = []
        self.assertEqual(self.make(env(self.d), self.three_ok_phases(rec)).run(), 2)
        s = self.state()
        self.assertEqual((s["state"], s["phases"]["census"]["status"]), ("FAILED", "interrupted"))
        self.assertIn("crash or kill", s["reason"])
        self.assertEqual(rec, [])

    def test_11b_watcher_terminated_stops_the_child_first(self):
        drv = self._driver("import time; time.sleep(60)")
        child = self._child_from_state()
        drv.send_signal(signal.SIGTERM)
        self.assertNotEqual(drv.wait(30), 0)
        self.assertFalse(alive(child))
        s = self.state()
        self.assertEqual((s["state"], s["phases"]["census"]["status"]), ("FAILED", "interrupted"))
        self.assertEqual(self.events("stop")[0]["signalled"][0][:2], ["SIGTERM", "group"])

    def test_12_reboot_is_detected_and_nothing_restarts(self):
        (self.d / "state").mkdir()
        (self.d / "state/state.json").write_text(json.dumps({"state": "RUNNING_GATE_UP", "pid": 4242, "boot_id": "boot-OLD",
                                                            "phases": {"census": {"status": "completed"}, "gate_up": {"status": "running"},
                                                                       "synthetic_merger": {"status": "pending"}}}))
        rec = []
        self.assertEqual(self.make(env(self.d, boot="boot-NEW"), self.three_ok_phases(rec)).run(), 2)
        s = self.state()
        self.assertEqual((s["state"], s["phases"]["gate_up"]["status"]), ("FAILED", "interrupted"))
        self.assertIn("reboot", s["reason"])
        self.assertEqual(self.make(env(self.d, boot="boot-NEW"), self.three_ok_phases(rec)).run(), 2)
        self.assertEqual(rec, [])

    def test_13_corrupt_state_is_refused(self):
        for text in ("{not json", "[]", json.dumps({"state": "WAITING_FOR_THERMAL"}),
                     json.dumps({"state": "WAITING_FOR_THERMAL", "phases": {"census": {"status": "half-done"}}}),
                     json.dumps({"state": "WAITING_FOR_THERMAL", "phases": {"census": "pending"}}), ""):
            with self.subTest(text=text[:30]):
                shutil.rmtree(self.d / "state", ignore_errors=True)
                (self.d / "state").mkdir()
                (self.d / "state/state.json").write_text(text)
                rec = []
                self.assertEqual(self.make(env(self.d), self.three_ok_phases(rec)).run(), 2)
                self.assertEqual(self.state()["state"], "FAILED")
                self.assertIn("corrupt", self.state()["reason"])
                self.assertEqual(rec, [])
        shutil.rmtree(self.d / "state")
        (self.d / "state/census_20260101T000000Z").mkdir(parents=True)                  # outputs but no state
        self.assertEqual(self.make(env(self.d), self.three_ok_phases([])).run(), 2)
        self.assertIn("state lost", self.state()["reason"])

    def test_14_double_start_is_refused(self):
        a = self.make(env(self.d), [])
        self.assertTrue(a.acquire())
        self.assertEqual(self.make(env(self.d), self.three_ok_phases([])).run(), 3)
        a.release()
        # a lock held by another process
        holder = subprocess.Popen([PY, "-c", textwrap.dedent(f"""
            import fcntl, os, sys, time
            fd = os.open({str(self.d / 'state/watcher.lock')!r}, os.O_RDWR | os.O_CREAT, 0o600)
            fcntl.flock(fd, fcntl.LOCK_EX); print("held", flush=True); time.sleep(30)
        """)], stdout=subprocess.PIPE, text=True)
        self.assertEqual(holder.stdout.readline().strip(), "held")
        rec = []
        self.assertEqual(self.make(env(self.d), self.three_ok_phases(rec)).run(), 3)
        self.assertEqual(rec, [])
        holder.kill()
        holder.wait()
        holder.stdout.close()

    # ---------------------------------------------------------------- readiness, integrity and scope
    def test_15_counter_resets_at_80(self):
        rec = []
        temps = [70.0, 70.125, 70.0, 80.0, 70.125, 70.0, 79.875] + varying(70.0, 100)
        self.assertEqual(self.make(env(self.d, tctl=temps), self.three_ok_phases(rec)[:1]).run(), 0)
        checks = [r for r in self.rows() if "event" not in r and "phase" not in r]
        self.assertEqual([r["consecutive_ok"] for r in checks[:7]], [0, 1, 2, 0, 1, 2, 3])

    def test_16_integrity_and_probe_errors_block(self):
        bad = self.d / "pinned.txt"
        bad.write_text("x")
        for e in (env(self.d, pins={bad: "0" * 64}), env(self.d, runner_text='AUTHORISED_SESSIONS: frozenset = frozenset({"C"})\n'),
                  env(self.d, procs=procs_factory(extra=[("python3", "python3 f2_run.py C /x")])),
                  env(self.d, procs=Seq([RuntimeError("proc")] * 100)), env(self.d, swap=Seq([OSError("vmstat")] * 100))):
            with self.subTest():
                shutil.rmtree(self.d / "state", ignore_errors=True)
                rec = []
                self.assertEqual(self.make(e, self.three_ok_phases(rec), max_checks=6).run(), 1)
                self.assertEqual(rec, [])

    def test_17_writes_are_confined_and_runner_untouched(self):
        wt = self.make(env(self.d), [])
        wt.dir.mkdir(parents=True)
        for p in (w.RUNNER, w.ROOT / "analysis/phase4/lineage_forensics/v2/range_client.py", w.TG_PATH, self.d / "elsewhere.txt", Path("/tmp/x")):
            with self.subTest(p=p), self.assertRaises(PermissionError):
                wt.write(p, "x")
        wt.write(wt.dir / "ok.txt", "x")
        self.assertTrue((wt.dir / "ok.txt").exists())
        self.assertEqual(hashlib.sha256(w.RUNNER.read_bytes()).hexdigest(), RUNNER_SHA_AT_IMPORT)
        self.assertEqual(RUNNER_SHA_AT_IMPORT, w.RUNNER_LOCKED_SHA)
        src = (HERE / "p5_thermal_watcher.py").read_text()
        for forbidden in ("AUTHORISED_SESSIONS = ", "write_text(", "write_bytes(", ".unlink(", "chmod(", "shutil"):
            self.assertNotIn(forbidden, src)

    def test_18_scope_phases_signals_and_thresholds(self):
        ph = w.production_phases()
        self.assertEqual([p.key for p in ph], ["census", "gate_up", "synthetic_merger"])
        out = Path("/nonexistent/out")
        cmds = [p.cmd(out) for p in ph]
        self.assertEqual([c[:5] for c in cmds], [w.NICE] * 3)
        self.assertEqual([Path(c[8]).name for c in cmds[:2]], ["census_run.py", "gateup_run.py"])
        self.assertEqual(Path(cmds[2][10]).name, "test_streaming_merger.py")
        src = (HERE / "p5_thermal_watcher.py").read_text()
        self.assertEqual(src.count("subprocess.Popen("), 1)          # one launch point, fed only by Phase.cmd
        self.assertEqual(src.count("os.killpg("), 1)                  # signals only inside stop_child
        self.assertEqual(src.count("os.kill("), 1)
        self.assertNotIn("pkill", src)
        self.assertNotIn("mergekit", src.lower())
        # thresholds are the frozen guard's, from the pinned file
        self.assertEqual(hashlib.sha256(w.TG_PATH.read_bytes()).hexdigest(), w.TG_SHA)
        self.assertEqual((tg.WARN_C, tg.PERSIST_C, tg.PERSIST_S, tg.IMMEDIATE_C, tg.INTERVAL_S), (90.0, 95.0, 10.0, 100.0, 2.0))
        self.assertEqual(w.PINS[w.RUNNER], w.RUNNER_LOCKED_SHA)
        for p in ("census_run.py", "gateup_run.py", "merger/test_streaming_merger.py", "merger/streaming_merger.py",
                  "census_plan.json", "gateup_slice_plan.json", "donor_manifests.json"):
            self.assertIn(w.PRE / p, w.PINS)
        kinds = [w.PIN_CODE, w.PIN_TESTS, w.PIN_MANIFESTS, w.PIN_ARTEFACTS]
        self.assertEqual(sum(len(k) for k in kinds), len(w.PINS))    # the four kinds do not overlap
        self.assertTrue(all(len(h) == 64 and int(h, 16) >= 0 for k in kinds for h in k.values()))

    def test_19_production_pins_match_the_files(self):
        bad = [str(p) for p, h in w.PINS.items() if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != h]
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
