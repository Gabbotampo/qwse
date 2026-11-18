"""Tests of qwse_p4.procmem and of the t0a_measure.py schema v2, with SYNTHETIC test processes only.

  cd phase4 && python -m unittest tests.test_procmem -v
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from qwse_p4 import procmem  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
MB = 2 ** 20
OLD_KEYS = {"name", "command", "exit_code", "wall_s", "waited_for_foreign_s", "start", "samples",
            "disk_free_gb_before", "disk_free_gb_after", "ram_used_gib", "swap_used_gib", "rss_gib", "swap_growth_gib"}


class ProcMemTest(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp(prefix="qwse_procmem_"))
        self.fake = self.d / "janas-server"                       # comm of the started process = this name
        os.symlink(sys.executable, self.fake)
        self.procs = []

    def tearDown(self):
        cmap = procmem.children_map()
        for p in self.procs:                                   # the whole tree, so no fake server outlives a test
            for q in reversed(procmem.descendants(p.pid, cmap)):
                try:
                    os.kill(q, 9)
                except ProcessLookupError:
                    pass
            p.wait()
        shutil.rmtree(self.d)

    def spawn(self, code: str, exe=None) -> subprocess.Popen:
        p = subprocess.Popen([str(exe or sys.executable), "-c", textwrap.dedent(code)])
        self.procs.append(p)
        return p

    def wait_for(self, pred, timeout=10.0):
        t = time.time()
        while time.time() - t < timeout:
            if pred():
                return True
            time.sleep(0.05)
        return False

    # a root (plain python) that starts a fake janas-server holding `mb` MB, which may fork a child sharing it
    def root_with_server(self, mb=60, fork_child=False, server_seconds=3.0):
        server = f"""
            import os, time
            buf = bytearray({mb} * 1024 * 1024)
            for i in range(0, len(buf), 4096): buf[i] = 1
            if {fork_child}:
                if os.fork() == 0:
                    time.sleep({server_seconds}); os._exit(0)
            time.sleep({server_seconds})
        """
        return self.spawn(f"""
            import subprocess, time
            p = subprocess.Popen([{str(self.fake)!r}, "-c", {textwrap.dedent(server)!r}])
            p.wait(); time.sleep(0.5)
        """)

    def test_single_group_and_tree_with_real_processes(self):
        root = self.root_with_server(mb=60, fork_child=True)
        s = procmem.ProcGroupSampler(root.pid, interval=0.1)
        self.assertTrue(self.wait_for(lambda: (s.sample_once() or True) and any(r["target"] for r in s.procs.values())
                                      and s.peaks["group"].get("processes_max", 0) >= 2))
        time.sleep(0.5)
        s.sample_once()
        out = s.summary()
        self.assertGreater(out["single_gib"]["rss"], 55 * MB / 2**30)          # the server's own pages
        if "status_without_smaps_rollup" not in out["fallbacks"]:
            self.assertIsNotNone(out["single_gib"]["pss"])
            # parent and forked child share ~60 MB copy-on-write: Rss counts it twice, Pss once
            self.assertGreater(out["group_gib"]["rss"], 1.6 * 60 * MB / 2**30)
            self.assertLess(out["group_gib"]["pss"], 1.35 * 60 * MB / 2**30)
            self.assertGreaterEqual(out["group_gib"]["processes_max"], 2)
        self.assertGreaterEqual(out["tree_gib"]["processes_max"], out["group_gib"]["processes_max"])
        self.assertTrue(out["group_gib"]["rss_sum_may_double_count_shared"])

    def test_processes_that_end_are_recorded_and_do_not_break_sampling(self):
        root = self.root_with_server(mb=10, server_seconds=0.6)
        s = procmem.ProcGroupSampler(root.pid, interval=0.05).start()
        root.wait()
        time.sleep(0.2)
        s.stop()
        out = s.summary()
        servers = [p for p in out["processes"] if p["target"]]
        self.assertTrue(servers and all(p["exited_during_run"] for p in servers))
        self.assertNotIn("sample_error", out["fallbacks"])
        self.assertGreater(out["samples"], 3)
        self.assertIsNotNone(out["monitor_seconds"])

    def test_children_created_during_the_run_are_included(self):
        root = self.spawn(f"""
            import subprocess, time
            time.sleep(0.6)                                   # the server appears after sampling has started
            subprocess.Popen([{str(self.fake)!r}, "-c", "import time; b = bytearray(20*2**20); time.sleep(1.5)"]).wait()
        """)
        s = procmem.ProcGroupSampler(root.pid, interval=0.1).start()
        root.wait()
        s.stop()
        self.assertTrue(any(p["target"] for p in s.summary()["processes"]))

    def test_fallback_when_smaps_rollup_is_unavailable(self):
        root = self.root_with_server(mb=10)

        def no_smaps(pid):
            raise PermissionError("smaps_rollup not readable")
        s = procmem.ProcGroupSampler(root.pid, interval=0.1, smaps_reader=no_smaps)
        self.assertTrue(self.wait_for(lambda: (s.sample_once() or True) and any(r["target"] for r in s.procs.values())))
        out = s.summary()
        self.assertIn("status_without_smaps_rollup", out["fallbacks"])
        self.assertIsNone(out["single_gib"]["pss"])                              # null, never 0
        self.assertIn("single.pss", out["missing"])
        self.assertIsNotNone(out["single_gib"]["rss"])                           # from VmRSS

    def test_foreign_processes_are_not_attributed(self):
        foreign = self.spawn("import time; b = bytearray(30*2**20); time.sleep(3)", exe=self.fake)  # outside the tree
        root = self.root_with_server(mb=10)
        s = procmem.ProcGroupSampler(root.pid, interval=0.1)
        self.assertTrue(self.wait_for(lambda: (s.sample_once() or True) and any(r["target"] for r in s.procs.values())))
        self.assertNotIn(foreign.pid, {r["pid"] for r in s.procs.values()})

    def test_recycled_pid_is_a_different_process(self):
        calls = {"n": 0}
        real_start = procmem.start_time

        def fake_start(pid):                                   # the same pid seen with two start times
            calls["n"] += 1
            return real_start(pid) + (1000 if calls["n"] > 1 and pid == os.getpid() else 0)
        try:
            procmem.start_time = fake_start
            s = procmem.ProcGroupSampler(os.getpid(), names=("nonexistent",), interval=0.1)
            s.sample_once()
            s.sample_once()
        finally:
            procmem.start_time = real_start
        mine = [k for k in s.procs if k[0] == os.getpid()]
        self.assertEqual(len(mine), 2)                                           # two identities for one pid

    def test_t0a_measure_schema_v2_is_backward_compatible(self):
        out = self.d / "out"
        helper = self.d / "helper.py"
        helper.write_text(textwrap.dedent(f"""
            import subprocess
            subprocess.Popen([{str(self.fake)!r}, "-c",
                              "import time; b = bytearray(30*2**20); [b.__setitem__(i, 1) for i in range(0, len(b), 4096)]; time.sleep(2)"]).wait()
        """))
        env = {k: v for k, v in os.environ.items() if k != "LD_LIBRARY_PATH"}
        env.update({"QWSE_MEASURE_OUT": str(out), "QWSE_MEASURE_PROC_INTERVAL": "0.2"})
        r = subprocess.run([sys.executable, str(ROOT / "scripts/t0a_measure.py"), "unit_test", "--", sys.executable,
                            str(helper)], env=env, capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        rec = json.loads((out / "unit_test.measure.json").read_text())
        self.assertTrue(OLD_KEYS <= set(rec), OLD_KEYS - set(rec))               # every earlier field is still there
        self.assertEqual(set(rec["ram_used_gib"]), {"peak", "mean"})
        self.assertIsInstance(rec["swap_growth_gib"], float)
        self.assertEqual(rec["schema_version"], 2)
        pm = rec["process_memory"]
        for k in ("method", "interval_s", "samples", "monitor_seconds", "single_gib", "group_gib", "tree_gib",
                  "processes", "fallbacks", "missing"):
            self.assertIn(k, pm)
        self.assertGreater(pm["single_gib"]["rss"], 25 * MB / 2**30)
        self.assertIn("after", rec["cgroup"])
        r2 = subprocess.run([sys.executable, str(ROOT / "scripts/t0a_measure.py"), "unit_test", "--", "true"],
                            env=env, capture_output=True, text=True, timeout=60)
        self.assertNotEqual(r2.returncode, 0)                                     # never overwrites a measurement


if __name__ == "__main__":
    unittest.main()
