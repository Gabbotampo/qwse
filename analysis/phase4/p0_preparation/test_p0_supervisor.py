"""Synthetic tests of p0_supervisor.py. Synthetic executables, simulated sensors (millidegree files read by the FROZEN
guard's read_celsius), temporary private directories, a fake monotonic clock where time matters. No model, no Janas,
no network, no load. Two integration tests (marked INTEGRATION) use the real, unchanged rr1_guarded_scope.sh and
thermal_guard.py in their own test-sensor mode (qwse-tgtest-* units, harmless commands), as the guard's E2E validation
did; they never touch the real sensor.

  QWSE_TEST_TMP=<private scratch dir> python -I -B test_p0_supervisor.py -v
"""
from __future__ import annotations

import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import textwrap
import threading
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p0_supervisor as ps  # noqa: E402

tg = ps.tg
ROOT = ps.ROOT
PY = sys.executable
TMP = os.environ.get("QWSE_TEST_TMP") or None
WRAPPER = ROOT / "scripts/rr1_guarded_scope.sh"


class Clock:
    """Fake monotonic clock: sleep() advances it, with a tiny real sleep so real children progress."""

    def __init__(self, step_real=0.003):
        self.t, self.step_real = 5000.0, step_real

    def __call__(self):
        return self.t

    def sleep(self, s):
        self.t += s
        time.sleep(self.step_real)


def alive(pid):
    return ps.proc_stat(pid) is not None


def wait_until(cond, timeout=10.0):
    t0 = time.monotonic()
    while time.monotonic() - t0 < timeout:
        if cond():
            return True
        time.sleep(0.02)
    return cond()


def repo_files_newer(marker):
    out = []
    for dp, dn, fn in os.walk(ROOT):
        if "/.git" in dp:
            continue
        for f in fn:
            p = Path(dp) / f
            try:
                if p.stat().st_mtime > marker:
                    out.append(str(p))
            except OSError:
                pass
    return out


class Base(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(dir=TMP)
        self.d = Path(self.t.name)
        os.chmod(self.d, 0o700)
        self.out, self.work = self.d / "out", self.d / "work"
        self.out.mkdir(mode=0o700)
        self.work.mkdir(mode=0o700)
        self.sensor = self.d / "sensor"
        self.sensor.write_text("50000\n")
        self.foreign = subprocess.Popen([PY, "-c", "import time; time.sleep(120)"], start_new_session=True)
        self.marker = time.time()

    def tearDown(self):
        self.assertTrue(alive(self.foreign.pid), "a process foreign to P0 was terminated")
        self.foreign.kill()
        self.foreign.wait()
        time.sleep(0.1)
        mine = {p: s for p, s in ps.descendants(os.getpid()).items() if p != self.foreign.pid}
        self.assertEqual(sorted(mine), [], f"synthetic processes left behind: {mine}")      # scenario 14
        self.t.cleanup()

    def sup(self, cmd, **kw):
        kw.setdefault("sensor_file", self.sensor)
        kw.setdefault("cpu", lambda: 1234)
        kw.setdefault("gpu", lambda: 45.0)
        return ps.Supervisor(cmd, self.out, self.work, **kw)

    def rec(self):
        return json.loads((self.out / "supervisor.json").read_text())

    def rows(self):
        lines = (self.out / "thermal.csv").read_text().splitlines()
        self.assertEqual(lines[0] + "\n", ps.CSV_HEADER)
        return [dict(zip(lines[0].split(","), l.split(","))) for l in lines[1:]]


class Tests(Base):
    def test_01_synthetic_process_starts_and_completes(self):
        rc = self.sup([PY, "-c", "print('hello')"]).run()
        self.assertEqual(rc, 0)
        r = self.rec()
        self.assertEqual((r["outcome"], r["child_exit"]), ("completed", 0))
        self.assertEqual((self.out / "command.log").read_text().strip(), "hello")
        self.assertGreaterEqual(r["samples"], 1)
        self.assertEqual(r["processes_left"], [])
        self.assertEqual(len(r["artefacts"]["thermal.csv"]), 64)

    def test_02_timeout_at_20_simulated_minutes(self):
        clk = Clock()
        rc = self.sup([PY, "-c", "import time; time.sleep(120)"], clock=clk, sleep=clk.sleep).run()
        r = self.rec()
        self.assertEqual((rc, r["outcome"]), (124, "timeout"))
        term = [e for e in r["events"] if e["event"] == "signal" and e["signal"] == "SIGTERM"][0]
        self.assertGreaterEqual(term["t_mono"], ps.MAX_TOTAL_S - ps.GRACE_S - ps.MARGIN_S)
        self.assertLessEqual(r["elapsed_s"], ps.MAX_TOTAL_S)             # never beyond the absolute limit
        self.assertEqual(r["max_seconds"], 1200.0)

    def test_03_orderly_stop_at_timeout(self):
        clk = Clock()
        script = "import signal, sys, time\nsignal.signal(signal.SIGTERM, lambda *a: sys.exit(7))\ntime.sleep(120)"
        rc = self.sup([PY, "-c", script], clock=clk, sleep=clk.sleep).run()
        r = self.rec()
        self.assertEqual((rc, r["child_exit"]), (124, 7))                 # the command handled SIGTERM itself
        self.assertFalse([e for e in r["events"] if e.get("signal") == "SIGKILL"])

    def test_03b_sigterm_ignored_is_killed_by_the_limit(self):
        clk = Clock()
        script = "import signal, time\nsignal.signal(signal.SIGTERM, signal.SIG_IGN)\ntime.sleep(120)"
        rc = self.sup([PY, "-c", script], clock=clk, sleep=clk.sleep).run()
        r = self.rec()
        self.assertEqual(rc, 124)
        kill = [e for e in r["events"] if e.get("signal") == "SIGKILL"][0]
        self.assertLessEqual(kill["t_mono"], ps.MAX_TOTAL_S + ps.POLL_S)
        self.assertEqual(r["child_exit"], -signal.SIGKILL)

    def test_04_children_are_terminated(self):
        pidfile = self.d / "kids.json"
        script = textwrap.dedent(f"""
            import json, subprocess, sys, time
            a = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
            b = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"], start_new_session=True)
            c = subprocess.Popen([sys.executable, "-c", "import signal,time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(120)"])
            open({str(pidfile)!r}, "w").write(json.dumps([a.pid, b.pid, c.pid]))
            time.sleep(120)
        """)
        self.sup([PY, "-c", script], max_seconds=8, grace=2).run()
        kids = json.loads(pidfile.read_text())
        self.assertTrue(wait_until(lambda: not any(alive(p) for p in kids)))
        r = self.rec()
        self.assertEqual(r["outcome"], "timeout")
        self.assertEqual(r["processes_left"], [])
        targets = [t for e in r["events"] if e["event"] == "signal" for t in e["targets"]]
        self.assertIn(["pid", kids[1]], targets)                          # the setsid grandchild, by verified descent

    def test_04b_descendant_outliving_the_command_is_stopped(self):
        pidfile = self.d / "orphan.txt"
        script = textwrap.dedent(f"""
            import subprocess, sys
            p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"], start_new_session=True)
            open({str(pidfile)!r}, "w").write(str(p.pid))
            import time; time.sleep(2.5)
        """)
        self.sup([PY, "-c", script]).run()
        orphan = int(pidfile.read_text())
        self.assertTrue(wait_until(lambda: not alive(orphan)))
        self.assertIn("leftover_descendants", [e["event"] for e in self.rec()["events"]])

    def test_05_foreign_process_protected(self):
        self.sup([PY, "-c", "import time; time.sleep(120)"], max_seconds=6, grace=1).run()
        targets = [t[1] for e in self.rec()["events"] if e["event"] == "signal" for t in e["targets"]]
        self.assertNotIn(self.foreign.pid, targets)                       # tearDown also checks it is alive

    def test_06_supervisor_error_stops_the_command(self):
        def fault(el):
            if el > 1.0:
                raise RuntimeError("injected supervisor fault")
        clk = Clock()
        rc = self.sup([PY, "-c", "import time; time.sleep(120)"], clock=clk, sleep=clk.sleep, fault=fault).run()
        r = self.rec()
        self.assertEqual(rc, 125)
        self.assertTrue(r["outcome"].startswith("supervisor_error:RuntimeError"))
        self.assertEqual(r["processes_left"], [])

    def test_06b_supervisor_killed_the_command_dies_with_it(self):
        pidfile = self.d / "child.txt"
        drv = self.d / "drv.py"
        drv.write_text(textwrap.dedent(f"""
            import sys
            sys.path.insert(0, {str(HERE)!r})
            import p0_supervisor as ps
            s = ps.Supervisor([sys.executable, "-c", "import os,time; open({str(pidfile)!r},'w').write(str(os.getpid())); time.sleep(120)"],
                              {str(self.out)!r}, {str(self.work)!r}, sensor_file={str(self.sensor)!r})
            raise SystemExit(s.run())
        """))
        p = subprocess.Popen([PY, "-I", "-B", str(drv)])
        self.assertTrue(wait_until(lambda: pidfile.exists() and pidfile.read_text().strip(), 20))
        child = int(pidfile.read_text())
        p.send_signal(signal.SIGKILL)                                     # crash: no handler runs
        p.wait()
        self.assertTrue(wait_until(lambda: not alive(child)), "command survived its supervisor (PDEATHSIG)")

    def test_06c_external_sigterm_forwarded(self):
        drv = self.d / "drv.py"
        drv.write_text(textwrap.dedent(f"""
            import sys
            sys.path.insert(0, {str(HERE)!r})
            import p0_supervisor as ps
            s = ps.Supervisor([sys.executable, "-c", "import time; time.sleep(120)"],
                              {str(self.out)!r}, {str(self.work)!r}, sensor_file={str(self.sensor)!r}, grace=2)
            raise SystemExit(s.run())
        """))
        p = subprocess.Popen([PY, "-I", "-B", str(drv)])
        self.assertTrue(wait_until(lambda: (self.out / "command.log").exists(), 20))
        time.sleep(0.5)
        p.send_signal(signal.SIGTERM)
        self.assertEqual(p.wait(30), 128 + signal.SIGTERM)
        self.assertEqual(self.rec()["outcome"], "external_signal:SIGTERM")

    def test_07_non_numeric_sensor_recorded_not_replaced(self):
        self.sensor.write_text("abc\n")
        self.sup([PY, "-c", "import time; time.sleep(0.6)"]).run()
        rows = self.rows()
        self.assertTrue(rows and all(r["status"] == "error" and r["tctl_c"] == "" for r in rows))
        self.assertIn("not numeric", rows[0]["detail"])
        self.assertEqual(self.rec()["outcome"], "completed")              # the recorder never stops anything

    def test_07b_out_of_range_sensor(self):
        for raw in ("0\n", "130000\n", "nan\n"):
            with self.subTest(raw=raw.strip()):
                shutil.rmtree(self.out)
                self.out.mkdir(mode=0o700)
                self.sensor.write_text(raw)
                self.sup([PY, "-c", "pass"]).run()
                self.assertEqual(self.rows()[0]["status"], "error")

    def test_08_stuck_sensor_detected(self):
        clk = Clock()
        self.sensor.write_text("60000\n")
        self.sup([PY, "-c", "import time; time.sleep(120)"], clock=clk, sleep=clk.sleep, max_seconds=100, grace=10).run()
        rows = self.rows()
        stale = [r for r in rows if r["status"] == "stale"]
        self.assertTrue(stale)
        self.assertGreaterEqual(float(stale[0]["mono_s"]), tg.STALE_S)    # the frozen guard's 60 s rule

    def test_09_samples_every_2_simulated_seconds(self):
        clk = Clock()
        vals = iter(range(50000, 99999, 125))

        def bump(el):
            self.sensor.write_text(f"{next(vals)}\n")
        self.sup([PY, "-c", "import time; time.sleep(120)"], clock=clk, sleep=clk.sleep, max_seconds=60, grace=5,
                 fault=bump).run()
        rows = [r for r in self.rows() if r["status"] == "ok"]
        t = [float(r["mono_s"]) for r in rows]
        gaps = {round(b - a, 2) for a, b in zip(t, t[1:])}
        self.assertTrue(gaps <= {2.0, 2.25}, gaps)                        # 2 s, quantised by the 0.25 s poll
        self.assertTrue(all(r["tctl_c"] and r["cpu_mhz_mean"] == "1234" and r["gpu_edge_c"] == "45.0" for r in rows))

    def test_10_missing_samples_marked(self):
        clk = Clock()
        jumped = []

        def slow_sleep(s):
            if not jumped and clk() - 5000 > 4:      # once: the loop is stalled for 7 s (e.g. a slow sensor read)
                jumped.append(1)
                clk.sleep(7.0)
            else:
                clk.sleep(s)
        self.sup([PY, "-c", "import time; time.sleep(120)"], clock=clk, sleep=slow_sleep, max_seconds=30, grace=3).run()
        rows = self.rows()
        missed = [r for r in rows if r["status"] == "missed"]
        self.assertTrue(missed)
        self.assertTrue(all(r["tctl_c"] == "" for r in missed))           # never filled in
        self.assertEqual(self.rec()["missed_samples"], len(missed))

    def test_12_reports_stay_out_of_the_repository(self):
        script = "open('janas-bench-20990101-000000.txt','w').write('report')"   # janas-bench writes to its cwd
        self.sup([PY, "-c", script]).run()
        self.assertTrue((self.work / "janas-bench-20990101-000000.txt").exists())
        self.assertFalse((ROOT / "janas-bench-20990101-000000.txt").exists())
        with self.assertRaises(Exception):                                # an output directory inside the repo is refused
            ps.Supervisor([PY, "-c", "pass"], ROOT / "analysis", self.work, sensor_file=self.sensor).run()

    def test_13_no_files_outside_the_test_directory(self):
        self.sup([PY, "-c", "print(1)"]).run()
        self.assertEqual(repo_files_newer(self.marker), [])

    def test_17_supervisor_load_is_light(self):
        drv = self.d / "drv.py"
        drv.write_text(textwrap.dedent(f"""
            import sys
            sys.path.insert(0, {str(HERE)!r})
            import p0_supervisor as ps
            s = ps.Supervisor([sys.executable, "-c", "import time; time.sleep(30)"],
                              {str(self.out)!r}, {str(self.work)!r}, sensor_file={str(self.sensor)!r}, max_seconds=12, grace=2)
            raise SystemExit(s.run())
        """))
        t0 = time.monotonic()
        p = subprocess.Popen([PY, "-I", "-B", str(drv)])
        ticks = 0
        while p.poll() is None:
            try:
                v = Path(f"/proc/{p.pid}/stat").read_text().rsplit(")", 1)[1].split()
                ticks = int(v[11]) + int(v[12])
            except (OSError, IndexError, ValueError):
                pass
            time.sleep(0.2)
        wall = time.monotonic() - t0
        cpu_s = ticks / os.sysconf("SC_CLK_TCK")
        print(f"\n    supervisor CPU {cpu_s:.2f} s over {wall:.1f} s wall ({100 * cpu_s / wall:.1f} % of one core)", file=sys.stderr)
        self.assertLess(cpu_s / wall, 0.10)                               # well below a tenth of one core

    def test_25_ram_and_swap_recorded_separately(self):
        self.sup([PY, "-c", "import time; time.sleep(0.5)"], mem=lambda: ("1048576", "4096")).run()
        rows = [r for r in self.rows() if r["status"] == "ok"]
        self.assertTrue(rows and all(r["ram_current_b"] == "1048576" and r["swap_current_b"] == "4096" for r in rows))
        m = self.rec()["memory"]
        self.assertEqual(set(m), {"ram", "swap", "note"})
        self.assertIn("limit_memory.max", m["ram"])
        self.assertIn("limit_memory.swap.max", m["swap"])                 # kept apart from the RAM limit (P0-D6)
        self.assertIn("RAM only", m["note"])

    def test_26_external_stop_near_the_limit_never_extends_it(self):
        """An external stop (e.g. the guard) just before the supervisor's own SIGTERM point: the forced end still falls
        within the limit. (term_at = limit - grace - margin, so signal + grace <= limit; the cap is a second guard.)"""
        clk = Clock()
        sup = None
        limit, grace = 100.0, 30.0
        term_at = limit - grace - ps.MARGIN_S

        def late_signal(el):
            if el >= term_at - 0.5 and not sup.signalled:
                sup._on_signal(signal.SIGTERM, None)
        script = "import signal, time\nsignal.signal(signal.SIGTERM, signal.SIG_IGN)\ntime.sleep(120)"
        sup = self.sup([PY, "-c", script], clock=clk, sleep=clk.sleep, fault=late_signal, max_seconds=limit, grace=grace)
        sup.run()
        r = self.rec()
        self.assertEqual(r["outcome"], "external_signal:SIGTERM")
        kill = [e for e in r["events"] if e.get("signal") == "SIGKILL"][0]
        self.assertLessEqual(kill["t_mono"], limit + ps.POLL_S)            # never beyond the limit (P0-D7)
        self.assertLessEqual(r["elapsed_s"], limit + ps.POLL_S)

    def test_15_limit_cannot_exceed_20_minutes(self):
        with self.assertRaises(SystemExit):
            ps.main(["--out", str(self.out), "--workdir", str(self.work), "--max-seconds", "1500", "--", PY, "-c", "pass"])
        with self.assertRaises(ValueError):
            ps.Supervisor([PY], self.out, self.work, max_seconds=10, grace=9)


def _unit_gone(unit):
    return subprocess.run(["systemctl", "--user", "is-active", "--quiet", unit]).returncode != 0


class Integration(Base):
    """INTEGRATION: the real rr1_guarded_scope.sh and frozen thermal_guard.py in their own test-sensor mode."""

    def _wrapper(self, run_id, unit, props, cmd, sensor):
        env = dict(os.environ, QWSE_THERMAL_TEST_SENSOR=str(sensor))
        return subprocess.Popen(["bash", str(WRAPPER), run_id, unit, str(self.d / "guard"), *props, "--", *cmd],
                                env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    def test_11_threshold_stop_is_governed_by_the_frozen_guard(self):
        (self.d / "guard").mkdir(mode=0o700)
        run_id = f"p0syn{os.getpid()}"
        unit = f"qwse-tgtest-{run_id}"
        stop = threading.Event()

        def writer():                                                     # a changing, cool sensor for the preflight
            v = 50000
            while not stop.is_set():
                if not (self.d / "hot").exists():
                    v = 50125 if v == 50000 else 50000
                    self.sensor.write_text(f"{v}\n")
                time.sleep(0.2)
        th = threading.Thread(target=writer, daemon=True)
        th.start()
        cmd = [PY, "-I", "-B", str(HERE / "p0_supervisor.py"), "--out", str(self.out), "--workdir", str(self.work),
               "--sensor-file", str(self.sensor), "--max-seconds", "300", "--grace", "5", "--",
               PY, "-c", "import time; time.sleep(240)"]
        p = self._wrapper(run_id, unit, [], cmd, self.sensor)
        thermal = self.d / "guard" / f"{run_id}.thermal.json"
        def attached():
            try:
                return json.loads(thermal.read_text()).get("attached") is True
            except (OSError, ValueError):
                return False
        self.assertTrue(wait_until(attached, 60))
        time.sleep(3)
        (self.d / "hot").touch()
        self.sensor.write_text("101000\n")                                # >= 100 C: the guard's immediate stop
        out, _ = p.communicate(timeout=120)
        stop.set()
        th.join()
        g = json.loads(thermal.read_text())
        self.assertEqual(p.returncode, 75, out)                           # guard intervened
        self.assertIn("100", g["intervention"]["reason"])
        self.assertIn(g["stop"]["outcome"], ("orderly_completed", "forced_completed"))
        self.assertTrue(g["test_mode"])
        r = self.rec()
        self.assertEqual(r["outcome"], "external_signal:SIGTERM")         # systemd's SIGTERM reached the supervisor
        self.assertEqual(r["processes_left"], [])
        self.assertEqual(g["max_c"], 101.0)                               # the guard saw the hot reading ...
        self.assertTrue(any(row["status"] == "ok" for row in self.rows()))   # ... the recorder sampled meanwhile
        # (the recorder may or may not have sampled the hot value before the guard's stop: both sample every 2 s)
        self.assertTrue(wait_until(lambda: _unit_gone(f"{unit}.scope") and _unit_gone(f"qwse-thermal-{run_id}.service")))

    def test_16_systemd_runtime_limit_as_backstop(self):
        (self.d / "guard").mkdir(mode=0o700)
        run_id = f"p0rt{os.getpid()}"
        unit = f"qwse-tgtest-{run_id}"
        stop = threading.Event()

        def writer():
            v = 50000
            while not stop.is_set():
                v = 50125 if v == 50000 else 50000
                self.sensor.write_text(f"{v}\n")
                time.sleep(0.2)
        th = threading.Thread(target=writer, daemon=True)
        th.start()
        t0 = time.monotonic()
        p = self._wrapper(run_id, unit, ["-p", "RuntimeMaxSec=8"], [PY, "-c", "import time; time.sleep(240)"], self.sensor)
        out, _ = p.communicate(timeout=120)
        stop.set()
        th.join()
        g = json.loads((self.d / "guard" / f"{run_id}.thermal.json").read_text())
        el = time.monotonic() - t0
        self.assertTrue(g.get("attached"), out)                           # the command really ran under the guard
        self.assertGreaterEqual(el, 8, out)                               # it ran until the limit ...
        self.assertLess(el, 60, out)                                      # ... and not to its own end (240 s)
        self.assertIsNone(g.get("intervention"))                          # stopped by systemd's limit, not by the guard
        self.assertTrue(wait_until(lambda: _unit_gone(f"{unit}.scope")))


import hashlib  # noqa: E402
import p0_layout  # noqa: E402

APPROVED = ["--prompt", "4096", "--gen", "64", "--ctx", "8192", "--rounds", "1", "--no-npu", "--cache", "6.1"]   # P0-D1
JANAS = Path.home() / "janas"
JANAS_COMMIT = "71f65eab89f411223baf644ab81dccaa8f84cb5c"


def _seed(d):
    s = d / "seed"
    (s / "janas").mkdir(parents=True)
    (s / "janas" / "tune.conf").write_text("x=1\n")
    (s / "janas" / "attn.txt").write_text("a\n")
    lines = [f"{hashlib.sha256((s / 'janas' / n).read_bytes()).hexdigest()}  ./{n}" for n in ("attn.txt", "tune.conf")]
    (s / "SEED_MANIFEST.sha256").write_text("\n".join(lines) + "\n")
    return s


class FinalChecks(Base):
    """Checks added for the owner's decisions P0-D1 to P0-D5 (2026-11-24)."""

    def _run_dir(self):
        r = self.d / "rr1-runs-like" / "2026-11-24_p0-syn"
        r.mkdir(parents=True, mode=0o700)
        os.chmod(r.parent, 0o700)
        return r

    def test_20_private_layout_0700_and_seed_verified(self):
        r = self._run_dir()
        seed = _seed(self.d)
        for f in (seed / "janas").iterdir():                              # read-only like the real seed (0500/0400)
            f.chmod(0o400)
        (seed / "janas").chmod(0o500)
        seed_before = p0_layout.tree_state(seed / "janas")
        try:
            info = p0_layout.prepare(r, seed)
        finally:
            seed_after = p0_layout.tree_state(seed / "janas")
            (seed / "janas").chmod(0o700)                                 # so that the test directory can be removed
        self.assertEqual(seed_after, seed_before)                         # the seed itself is unchanged
        self.assertEqual((info["seed_files_verified"], info["seed_unchanged"]), (2, True))
        for sub in p0_layout.SUBDIRS:
            self.assertEqual(oct((r / sub).stat().st_mode & 0o777), "0o700", sub)
        copy = r / "janas_state" / "janas"
        self.assertEqual(oct(copy.stat().st_mode & 0o777), "0o700")      # the copy's root too (the P0 defect)
        for f in copy.iterdir():
            self.assertEqual(oct(f.stat().st_mode & 0o777), "0o600")
        (copy / "new_state_file").write_text("janas can create files here\n")
        with self.assertRaises(Exception):                                # a run directory is used once
            p0_layout.prepare(r, _seed(self.d / "x"))
        r2 = self.d / "other"
        r2.mkdir(mode=0o700)
        bad = _seed(self.d / "y")
        (bad / "janas" / "attn.txt").write_text("tampered\n")
        with self.assertRaises(Exception):                                # a seed copy that differs is refused
            p0_layout.prepare(r2, bad)

    def test_21_approved_command_matches_the_janas_cli_and_is_passed_unchanged(self):
        src = subprocess.run(["git", "-C", str(JANAS), "show", f"{JANAS_COMMIT}:src/bench/main.c"],
                             capture_output=True, text=True, check=True).stdout
        opts = src[src.index("static const char *const options[]"):src.index("};", src.index("static const char *const options[]"))]
        for flag in ("--prompt", "--gen", "--ctx", "--rounds", "--no-npu", "--cache"):
            self.assertIn(f'"{flag}"', opts, flag)
        self.assertLessEqual(4096 + 2 * 64 + 64, 8192)                    # janas-bench's own ctx constraint
        fake = self.d / "fake-janas-bench"
        fake.write_text("#!/usr/bin/env python3\nimport json, sys\nopen('argv.json', 'w').write(json.dumps(sys.argv[1:]))\n")
        fake.chmod(0o700)
        model = "/abs/path/model.jns"
        self.sup([str(fake), model, *APPROVED]).run()
        self.assertEqual(json.loads((self.work / "argv.json").read_text()), [model, *APPROVED])

    def test_24_manifest_with_hashes_and_nothing_outside(self):
        r = self._run_dir()
        p0_layout.prepare(r, _seed(self.d))
        script = "open('janas-bench-20991231-000000.txt','w').write('report'); print('done')"
        ps.Supervisor([PY, "-c", script], r / "sup", r / "work", sensor_file=self.sensor,
                      cpu=lambda: 1, gpu=lambda: 1.0).run()
        cmd = {"argv": ["janas-bench", "<abs>/model.jns", *APPROVED]}
        mp = p0_layout.manifest(r, cmd)
        m = json.loads(Path(mp).read_text())
        for rel in ("sup/supervisor.json", "sup/thermal.csv", "sup/command.log", "work/janas-bench-20991231-000000.txt"):
            self.assertEqual(m["files"][rel]["sha256"], hashlib.sha256((r / rel).read_bytes()).hexdigest(), rel)
        self.assertFalse(any(k.startswith("janas_state") for k in m["files"]))
        self.assertEqual(m["command"], cmd)
        self.assertEqual(oct(Path(mp).stat().st_mode & 0o777), "0o600")
        with self.assertRaises(Exception):                                # written once
            p0_layout.manifest(r, cmd)
        self.assertEqual(repo_files_newer(self.marker), [])


class FinalIntegration(Base):
    """INTEGRATION (frozen wrapper and guard, test-sensor mode, harmless commands) for P0-D3 and P0-D4."""

    _wrapper = Integration._wrapper

    def _start(self, run_id, props, child, hot_after=None):
        (self.d / "guard").mkdir(mode=0o700, exist_ok=True)
        self.stop = threading.Event()

        def writer():
            v = 50000
            while not self.stop.is_set():
                v = 50125 if v == 50000 else 50000
                self.sensor.write_text(f"{v}\n")
                time.sleep(0.2)
        self.th = threading.Thread(target=writer, daemon=True)
        self.th.start()
        cmd = [PY, "-I", "-B", str(HERE / "p0_supervisor.py"), "--out", str(self.out), "--workdir", str(self.work),
               "--sensor-file", str(self.sensor), "--max-seconds", "1200", "--grace", "30", "--", PY, "-c", child]
        return self._wrapper(run_id, f"qwse-tgtest-{run_id}", props, cmd, self.sensor)

    def _end(self, p):
        out, _ = p.communicate(timeout=180)
        self.stop.set()
        self.th.join()
        return out

    def test_22_runtimemaxsec_1200_and_memorymax_11g_applied(self):
        run_id = f"p0prop{os.getpid()}"
        unit = f"qwse-tgtest-{run_id}.scope"
        p = self._start(run_id, ["-p", "MemoryMax=11G", "-p", "RuntimeMaxSec=1200"], "import time; time.sleep(12)")
        self.assertTrue(wait_until(lambda: not _unit_gone(unit), 60))
        props = subprocess.run(["systemctl", "--user", "show", unit, "-p", "MemoryMax", "-p", "RuntimeMaxUSec"],
                               capture_output=True, text=True).stdout
        out = self._end(p)
        self.assertIn("MemoryMax=11811160064", props)                     # 11 GiB
        self.assertIn("RuntimeMaxUSec=20min", props)                      # 1200 s
        self.assertEqual(p.returncode, 0, out)
        r = self.rec()
        self.assertEqual(r["outcome"], "completed")
        self.assertEqual(r["cgroup_memory_start"]["memory.max"], "11811160064")   # seen from inside the scope
        self.assertEqual(r["memory"]["ram"]["limit_memory.max"], "11811160064")     # P0-D6: RAM limit ...
        self.assertEqual(r["memory"]["swap"]["limit_memory.swap.max"], "max")       # ... no MemorySwapMax set
        self.assertIsNotNone(r["memory"]["swap"]["peak"])
        ok = [row for row in self.rows() if row["status"] == "ok"]
        self.assertTrue(ok and all(row["ram_current_b"].isdigit() and row["swap_current_b"].isdigit() for row in ok))
        self.assertEqual(r["max_seconds"], 1200.0)

    def test_23_memory_limit_reached_is_recorded(self):
        run_id = f"p0oom{os.getpid()}"
        child = "b = bytearray(400 * 2**20); import time; time.sleep(30)"
        p = self._start(run_id, ["-p", "MemoryMax=96M", "-p", "MemorySwapMax=0"], child)   # small limit: test only
        out = self._end(p)
        r = self.rec()
        self.assertEqual(r["child_exit"], -signal.SIGKILL, out)          # the kernel's OOM killer, inside the scope
        self.assertGreaterEqual(r["memory_limit_event"]["oom_kill"], 1)
        self.assertEqual(r["memory_limit_event"]["memory.max"], str(96 * 2**20))
        self.assertEqual(r["processes_left"], [])


if __name__ == "__main__":
    unittest.main()
