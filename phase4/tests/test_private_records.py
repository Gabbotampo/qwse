"""Tests of the private rr1 run records (scripts/qwse_private.py, the record writers in thermal_guard.py,
rr1_guarded_scope.sh, rr1_guard.py, rr1_thermal_log.sh, run_rr1_regression.sh) and of the allowlisted public summary
(scripts/rr1_public_summary.py). ARTIFICIAL fixtures only: temporary HOME directories, simulated temperatures,
harmless `sleep` scopes. No model, benchmark or load. scripts/export_public.py is only read, never changed.

  cd phase4 && python -m unittest tests.test_private_records -v
"""
from __future__ import annotations

import errno
import hashlib
import importlib.util
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from argparse import Namespace
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "scripts"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


qp = load("qwse_private_t", S / "qwse_private.py")
tg = load("thermal_guard_pr", S / "thermal_guard.py")
summ = load("rr1_public_summary_t", S / "rr1_public_summary.py")
RAW_NAMES = (".thermal.json", ".thermal.events.jsonl", ".wrapper.json", ".scope_exit", ".thermal.tmp")


def mode(p) -> int:
    return stat.S_IMODE(os.lstat(p).st_mode)


def user_systemd_ok() -> bool:
    try:
        return subprocess.run(["systemctl", "--user", "is-system-running"], capture_output=True, timeout=5).returncode in (0, 1)
    except (OSError, subprocess.TimeoutExpired):
        return False


class HomeCase(unittest.TestCase):
    """Each test gets its own artificial HOME."""

    def setUp(self):
        self.home = Path(tempfile.mkdtemp(prefix="qwse-home-"))
        p = mock.patch.dict(os.environ, {"HOME": str(self.home)})
        p.start()
        self.addCleanup(p.stop)
        self.addCleanup(self._rm)

    def _rm(self):
        for dp, dn, fn in os.walk(self.home):
            for x in dn:
                try:
                    os.chmod(os.path.join(dp, x), 0o700)
                except OSError:
                    pass
        shutil.rmtree(self.home, ignore_errors=True)


# ------------------------------------------------------------------ 1-9: directory, permissions, integrity
class PrivateDirs(HomeCase):
    def test_01_02_root_created_0700(self):
        root = qp.ensure_root()
        self.assertEqual(root, self.home / ".local/state/qwse/rr1-runs")
        self.assertEqual(mode(root), 0o700)
        self.assertEqual(mode(root.parent), 0o700)                 # qwse/ created by us
        self.assertEqual(os.lstat(root).st_uid, os.getuid())

    def test_02_03_04_run_dirs_and_files(self):
        a, b = qp.new_run_dir("suite_a", day="2026-11-20"), qp.new_run_dir("suite_b", day="2026-11-20")
        self.assertNotEqual(a, b)
        self.assertEqual((a.name, b.name), ("2026-11-20_suite_a", "2026-11-20_suite_b"))
        self.assertEqual((mode(a), mode(b)), (0o700, 0o700))
        f = qp.write_record(a, "suite_a.env.txt", b"x\n")
        self.assertEqual(mode(f), 0o600)
        self.assertEqual(f.read_bytes(), b"x\n")
        self.assertEqual(sorted(p.name for p in a.iterdir()), ["suite_a.env.txt"])   # no temporary left

    def test_02_insecure_existing_root_reported_not_changed(self):
        root = self.home / ".local/state/qwse/rr1-runs"
        root.mkdir(parents=True)
        root.chmod(0o755)
        with self.assertRaisesRegex(qp.RecordError, "insecure permissions"):
            qp.ensure_root()
        self.assertEqual(mode(root), 0o755)                          # reported, never changed

    def test_05_symlinks_refused(self):
        elsewhere = Path(tempfile.mkdtemp(prefix="qwse-elsewhere-"))
        self.addCleanup(shutil.rmtree, elsewhere, True)
        (self.home / ".local/state/qwse").mkdir(parents=True, mode=0o700)
        os.symlink(elsewhere, self.home / ".local/state/qwse/rr1-runs")
        with self.assertRaisesRegex(qp.RecordError, "symbolic link"):
            qp.ensure_root()
        with self.assertRaisesRegex(qp.RecordError, "symbolic link"):
            qp.check_dir(self.home / ".local/state/qwse/rr1-runs")
        self.assertEqual(list(elsewhere.iterdir()), [])

    def test_05_symlink_record_name_and_directory(self):
        d = qp.new_run_dir("s", day="2026-11-20")
        target = self.home / "target.txt"
        target.write_text("keep")
        os.symlink(target, d / "s.wrapper.json")
        with self.assertRaisesRegex(qp.RecordError, "exists: not overwritten"):
            qp.write_record(d, "s.wrapper.json", b"new")
        self.assertEqual(target.read_text(), "keep")
        link = self.home / "linkdir"
        os.symlink(d, link)
        with self.assertRaises(qp.RecordError):
            qp.write_record(link, "x.txt", b"x")                  # O_NOFOLLOW on the directory
        with self.assertRaisesRegex(qp.RecordError, "symbolic link"):
            qp.check_dir(link)

    def test_06_collision_refused(self):
        d = qp.new_run_dir("same", day="2026-11-20")
        qp.write_record(d, "same.env.txt", b"first")
        with self.assertRaisesRegex(qp.RecordError, "already used"):
            qp.new_run_dir("same", day="2026-11-20")
        self.assertEqual((d / "same.env.txt").read_bytes(), b"first")
        with self.assertRaisesRegex(qp.RecordError, "invalid run id"):
            qp.new_run_dir("../escape")

    def test_07_no_overwrite(self):
        d = qp.new_run_dir("s", day="2026-11-20")
        qp.write_record(d, "s.inputs.sha256", b"original")
        with self.assertRaisesRegex(qp.RecordError, "not overwritten"):
            qp.write_record(d, "s.inputs.sha256", b"other")
        self.assertEqual((d / "s.inputs.sha256").read_bytes(), b"original")

    def test_08_no_space(self):
        d = qp.new_run_dir("s", day="2026-11-20")
        qp.write_record(d, "earlier.txt", b"earlier")

        def full(fd, data):
            raise OSError(errno.ENOSPC, "No space left on device")
        with mock.patch.object(qp.os, "write", full):
            with self.assertRaisesRegex(qp.RecordError, "ENOSPC"):
                qp.write_record(d, "s.measure.json", b"{}")
        self.assertEqual(sorted(p.name for p in d.iterdir()), ["earlier.txt"])   # nothing partial, earlier intact
        self.assertEqual((d / "earlier.txt").read_bytes(), b"earlier")

    def test_09_write_error_read_only(self):
        d = qp.new_run_dir("s", day="2026-11-20")
        d.chmod(0o500)
        self.addCleanup(d.chmod, 0o700)
        if os.access(d, os.W_OK):
            self.skipTest("running as root")
        with self.assertRaisesRegex(qp.RecordError, "EACCES"):
            qp.write_record(d, "s.env.txt", b"x")

    def test_inside_repository_refused(self):
        with self.assertRaisesRegex(qp.RecordError, "inside the repository"):
            qp.check_dir(ROOT / "results")
        with mock.patch.object(qp, "export_dest", lambda h=None: self.home / "pub"):
            (self.home / "pub" / "r").mkdir(parents=True, mode=0o700)
            (self.home / "pub").chmod(0o700)
            with self.assertRaisesRegex(qp.RecordError, "export destination"):
                qp.check_dir(self.home / "pub" / "r")

    def test_cli(self):
        env = {**os.environ, "HOME": str(self.home)}
        r = subprocess.run([sys.executable, str(S / "qwse_private.py"), "newrun", "cli_run"], capture_output=True,
                           text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        d = Path(r.stdout.strip())
        r = subprocess.run([sys.executable, str(S / "qwse_private.py"), "write", str(d), "cli_run.env.txt"],
                           input="data", capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(mode(d / "cli_run.env.txt"), 0o600)
        r = subprocess.run([sys.executable, str(S / "qwse_private.py"), "write", str(d), "cli_run.env.txt"],
                           input="again", capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 1)
        self.assertIn("not overwritten", r.stderr)


# ------------------------------------------------------------------ guard record writing under errors (unit level)
class GuardRecords(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.d, True)
        self.g = tg.Guard(Namespace(run_id="R", unit="qwse-tgtest-x.scope", out=str(self.d),
                                    test_sensor=str(self.d / "t"), stale_s=None, stop_timeout=None,
                                    appear_timeout=None, interval=None))

    def test_08_guard_no_space_is_reported_not_fatal(self):
        def full(fd, data):
            raise OSError(errno.ENOSPC, "No space left on device")
        with mock.patch.object(tg.os, "write", full):
            self.assertFalse(self.g.save())
            self.g.event("warn", celsius=91.0)
        self.assertEqual(len(self.g.s["record_errors"]), 2)
        self.assertIn("No space left", self.g.s["record_errors"][0])
        self.g.finish("scope ended", 0)
        self.assertIs(self.g.s["records_ok"], False)                # not reported as completely recorded

    def test_03_guard_files_0600(self):
        old = os.umask(0o022)                                       # even with a permissive umask
        try:
            self.assertTrue(self.g.save())
            self.g.event("start")
        finally:
            os.umask(old)
        self.assertEqual(mode(self.d / "R.thermal.json"), 0o600)
        self.assertEqual(mode(self.d / "R.thermal.events.jsonl"), 0o600)


# ------------------------------------------------------------------ 10-13: export and publication
class Export(HomeCase):
    def test_10_export_public_unchanged(self):
        seals = sorted(ROOT.glob("FROZEN_export-v*.sha256"), key=lambda q: int(q.stem.rsplit("-v", 1)[1]))
        seal = seals[-1] if seals else ROOT / "FROZEN_phase4-plan.sha256"   # newest export seal (2026-12-04)
        line = next(x for x in seal.read_text().splitlines()
                    if x.endswith("scripts/export_public.py") and not x.startswith("#"))
        self.assertEqual(hashlib.sha256((S / "export_public.py").read_bytes()).hexdigest(), line.split()[0])

    def test_12_synthetic_export_never_reaches_private_records(self):
        ex = load("export_public_ro", S / "export_public.py")      # read-only use of its own rules
        tree = Path(tempfile.mkdtemp(prefix="qwse-tree-"))
        self.addCleanup(shutil.rmtree, tree, True)
        pub = tree / "results/rr1_synthetic"
        pub.mkdir(parents=True)
        (pub / "suite_a.public.json").write_text("{}")
        (pub / "old_style.thermal.json").write_text("{}")          # what a record inside the repository would do
        d = qp.new_run_dir("suite_a", day="2026-11-20")
        qp.write_record(d, "suite_a.thermal.json", b'{"secret": "PRIVATE-MARKER"}')
        selected = set()
        for pat in ex.INCLUDE:
            for src in tree.glob(pat):
                rel = src.relative_to(tree).as_posix()
                if src.is_file() and not ex.matches(rel, ex.EXCLUDE):
                    selected.add(rel)
        self.assertIn("results/rr1_synthetic/suite_a.public.json", selected)
        self.assertIn("results/rr1_synthetic/old_style.thermal.json", selected)   # the reason records live outside
        self.assertFalse(any("PRIVATE-MARKER" in (tree / s).read_text() for s in selected))
        self.assertFalse(str(d).startswith(str(tree)))
        # the real exporter's source is the repository; the private root is outside it and outside its destination
        self.assertFalse(qp._inside(Path(os.path.realpath(qp.private_root())), ROOT))
        self.assertEqual(ex.ROOT.resolve(), ROOT.resolve())

    def test_11_no_new_style_raw_records_in_repository(self):
        found = [p for sub in ("results", "scripts", "docs", "phase4", "logs") if (ROOT / sub).exists()
                 for p in (ROOT / sub).rglob("*") if p.name.endswith(RAW_NAMES)]
        self.assertEqual(found, [])

    def fixture_run(self) -> Path:
        d = qp.new_run_dir("he_dev", day="2026-11-20")
        rec = lambda n, o: qp.write_record(d, f"he_dev.{n}", json.dumps(o).encode())
        rec("measure.json", {"name": "he_dev", "command": ["python", "/home/alice/secret/bench.py", "--model", "/x/model.jns"],
                             "wall_s": 1794.93, "ram_used_gib": {"peak": 13.44}, "swap_growth_gib": 0.12,
                             "process_memory": {"single_gib": {"rss": 8.634, "pss": 8.629, "swap_pss": 0.004},
                                                "processes": [{"pid": 4242, "comm": "janas-server"}]},
                             "cgroup": {"after": {"path": "/user.slice/user-1000.slice/x.scope", "memory_peak": 9316081664,
                                                  "memory_swap_peak": 4194304}}})
        rec("thermal.json", {"exit_code": 10, "max_c": 100.25, "samples": 812, "warn_samples": 40,
                             "intervention": {"reason": "Tctl 100.2 C >= 100 C: immediate stop",
                                              "sensor": "/sys/class/hwmon/hwmon4/temp1_input"},
                             "stop": {"outcome": "orderly_completed", "remaining_pids": [4242]},
                             "scope": {"control_group": "/user.slice/user-1000.slice/x.scope", "invocation_id": "abc123",
                                       "pids_at_attach": [4242]}, "guard_pid": 777, "guard_cgroup": "/user.slice/y"})
        rec("wrapper.json", {"command_rc": 143, "wrapper_exit": 75, "records_ok": True, "unit": "qwse-rr1-he_dev.scope"})
        rec("guard.json", {"stopped_by_guard": False, "min_mem_available_gib": 1.55,
                           "violations": [{"reason": "contaminated: foreign application running: librewolf"}],
                           "server_starts": [{"file": "/home/alice/x/server.log"}]})
        return d

    def test_13_only_allowlisted_fields(self):
        out = summ.summarize(self.fixture_run())
        allowed = {"schema", "suite", "date", "result", "duration_s", "command_exit_code", "records_complete",
                   "thermal", "memory_gib", "memory_guard"}
        self.assertEqual(set(out), allowed)
        self.assertEqual(set(out["thermal"]), {"max_c", "samples", "warn_samples", "guard_result", "stop_reason",
                                               "stop_result"})
        self.assertEqual(set(out["memory_gib"]), {"system_ram_used_peak", "system_swap_growth", "cgroup_memory_peak",
                                                  "cgroup_swap_peak", "engine_rss_peak", "engine_pss_peak",
                                                  "engine_swap_pss_peak"})
        self.assertEqual(set(out["memory_guard"]), {"stopped", "violation_kinds", "min_mem_available_gib"})
        text = json.dumps(out)
        for bad in ("4242", "777", "alice", "/home", "/user.slice", "/sys/", "abc123", "librewolf", "qwse-rr1",
                    "janas-server", "model.jns", "Tctl 100.2", "hwmon"):
            self.assertNotIn(bad, text, bad)
        self.assertEqual((out["suite"], out["date"], out["result"]), ("he_dev", "2026-11-20", "stopped_by_thermal_guard"))
        self.assertEqual(out["thermal"]["stop_reason"], "thermal_immediate_100c")
        self.assertEqual(out["thermal"]["guard_result"], "thermal_stop")
        self.assertEqual(out["memory_guard"]["violation_kinds"], ["contaminated"])
        self.assertEqual(out["memory_gib"]["cgroup_memory_peak"], 8.68)
        self.assertEqual(out["duration_s"], 1794.9)

    def test_13_cli_exclusive_output(self):
        d = self.fixture_run()
        target = self.home / "pub.json"
        r = subprocess.run([sys.executable, str(S / "rr1_public_summary.py"), str(d), "--out", str(target)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        r = subprocess.run([sys.executable, str(S / "rr1_public_summary.py"), str(d), "--out", str(target)],
                           capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)                      # never overwrites a published summary


# ------------------------------------------------------------------ producers end to end (artificial, harmless)
@unittest.skipUnless(user_systemd_ok(), "user systemd manager not reachable")
class Producers(HomeCase):
    def setUp(self):
        super().setUp()
        self.t = Path(tempfile.mkdtemp(prefix="qwse-sensor-"))
        self.addCleanup(shutil.rmtree, self.t, True)
        self.sensor = self.t / "temp"
        self.set_temp(50000)
        self.rid = f"pr{os.getpid()}x{int(time.time() * 1000) % 100000}"
        self.unit = f"qwse-tgtest-p{self.rid}"
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("QWSE_THERMAL_TEST_")}
        self.env.pop("LD_LIBRARY_PATH", None)
        self.env.update(HOME=str(self.home), QWSE_THERMAL_TEST_SENSOR=str(self.sensor))
        self.sentinel = subprocess.Popen(["sleep", "600"], start_new_session=True)

    def tearDown(self):
        self.assertIsNone(self.sentinel.poll(), "a foreign process was terminated")
        self.sentinel.terminate()
        self.sentinel.wait()
        for u in (f"{self.unit}.scope", f"qwse-thermal-{self.rid}.service"):
            subprocess.run(["systemctl", "--user", "stop", u], capture_output=True)

    def set_temp(self, raw):
        tmp = self.sensor.with_suffix(".tmp")
        tmp.write_text(str(raw))
        os.replace(tmp, self.sensor)

    def wrap(self, out, *cmd, env=None):
        return subprocess.Popen(["bash", str(S / "rr1_guarded_scope.sh"), self.rid, self.unit, str(out), "--", *cmd],
                                env=env or self.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    def test_03_04_11_wrapper_records_private_and_0600(self):
        d = qp.new_run_dir(self.rid)
        t0 = time.time()
        p = self.wrap(d, "sleep", "3")
        out, _ = p.communicate(timeout=120)
        self.assertEqual(p.returncode, 0, out)
        names = sorted(x.name for x in d.iterdir())
        for n in ("thermal.json", "thermal.events.jsonl", "wrapper.json", "scope_exit"):
            self.assertIn(f"{self.rid}.{n}", names)
            self.assertEqual(mode(d / f"{self.rid}.{n}"), 0o600, n)
        self.assertEqual(mode(d), 0o700)
        w = json.loads((d / f"{self.rid}.wrapper.json").read_text())
        self.assertIs(w["records_ok"], True)
        self.assertIn("records ok", out)
        new = [p for sub in ("results", "scripts", "docs", "phase4") for p in (ROOT / sub).rglob("*")
               if p.name.endswith(RAW_NAMES) and p.stat().st_mtime >= t0]
        self.assertEqual(new, [])

    def test_11_real_mode_refuses_directory_outside_private_root(self):
        env = {k: v for k, v in self.env.items() if k != "QWSE_THERMAL_TEST_SENSOR"}
        loose = Path(tempfile.mkdtemp(prefix="qwse-loose-"))
        self.addCleanup(shutil.rmtree, loose, True)
        r = subprocess.run(["bash", str(S / "rr1_guarded_scope.sh"), self.rid, f"qwse-rr1-x{self.rid}", str(loose),
                            "--", "touch", str(loose / "ran")], env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertIn("record directory refused", r.stdout)
        self.assertEqual(list(loose.iterdir()), [])

    def test_11_repository_directory_refused(self):
        inside = ROOT / "results" / f"_private_leak_test_{os.getpid()}"
        inside.mkdir(mode=0o700)
        self.addCleanup(inside.rmdir)
        r = subprocess.run(["bash", str(S / "rr1_guarded_scope.sh"), self.rid, self.unit, str(inside), "--", "true"],
                           env=self.env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertEqual(list(inside.iterdir()), [])
        r = subprocess.run([sys.executable, str(S / "rr1_guard.py"), "n", "qwse-rr1-n.scope", "6.1"],
                           env={**self.env, "QWSE_MEASURE_OUT": str(inside)}, capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("inside the repository", r.stderr)
        env = {k: v for k, v in self.env.items() if k != "QWSE_MEASURE_OUT"}
        r = subprocess.run([sys.executable, str(S / "rr1_guard.py"), "n", "qwse-rr1-n.scope", "6.1"], env=env,
                           capture_output=True, text=True)
        self.assertIn("QWSE_MEASURE_OUT must name", r.stderr)
        self.assertEqual(list(inside.iterdir()), [])

    def test_04_thermal_logger_private(self):
        r = subprocess.run(["bash", str(S / "rr1_thermal_log.sh")], env=self.env, capture_output=True, text=True,
                           timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        logs = list((self.home / ".local/state/qwse/rr1-runs").glob("*_thermal-log-*/thermal.log"))
        self.assertEqual(len(logs), 1)
        self.assertEqual((mode(logs[0]), mode(logs[0].parent)), (0o600, 0o700))
        r = subprocess.run(["bash", str(S / "rr1_thermal_log.sh")], env={**self.env, "RR1_THERMAL_LOG_DIR": str(ROOT / "results")},
                           capture_output=True, text=True, timeout=30)
        self.assertNotEqual(r.returncode, 0)

    def test_14_guard_keeps_protecting_when_records_fail(self):
        d = qp.new_run_dir(self.rid)
        p = self.wrap(d, "sleep", "120")
        t0 = time.time()
        while time.time() - t0 < 30:
            try:
                if json.loads((d / f"{self.rid}.thermal.json").read_text())["status"] == "watching":
                    break
            except (OSError, ValueError, KeyError):
                pass
            time.sleep(0.2)
        d.chmod(0o500)                                     # every later record write fails
        self.addCleanup(d.chmod, 0o700)
        time.sleep(7)                                      # several failed writes: the guard must still be running
        active = lambda u: subprocess.run(["systemctl", "--user", "is-active", "--quiet", u]).returncode == 0
        self.assertTrue(active(f"qwse-thermal-{self.rid}.service"), "a record error disabled the guard")
        self.assertTrue(active(f"{self.unit}.scope"))
        t1 = time.time()
        self.set_temp(100000)
        out, _ = p.communicate(timeout=120)
        self.assertLess(time.time() - t1, 20)               # the guard itself stopped it (immediate threshold)
        self.assertEqual(p.returncode, 74, out)             # not reported as correctly recorded
        self.assertIn("records INCOMPLETE", out)
        self.assertFalse(active(f"{self.unit}.scope"))
        self.assertFalse(active(f"qwse-thermal-{self.rid}.service"))
        j = subprocess.run(["journalctl", "--user", "-u", f"qwse-thermal-{self.rid}", "--no-pager", "-o", "cat"],
                           capture_output=True, text=True)
        if j.returncode == 0 and j.stdout.strip():
            self.assertIn("record write failed", j.stdout)
            self.assertIn("protection continues", j.stdout)


if __name__ == "__main__":
    unittest.main()
