"""Tests of scripts/qwse_broker.py (external task broker restoring the frozen per-program limits). HARMLESS processes
only (echo, sleep, cat); limits are checked on the cgroup files of the program units, never by provoking OOM.
Synthetic repository / state / workspace; the frozen bench_quality.run_sandboxed is used verbatim (a byte copy in
the synthetic workspace, with a stub `common`) so the client receives exactly the frozen argv.

  cd phase4 && python -m unittest tests.test_task_broker -v
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import secrets
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "scripts"
sys.path.insert(0, str(S))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


qb = load("qwse_broker", S / "qwse_broker.py")
qs = load("qwse_sandbox", S / "qwse_sandbox.py")
HOME = str(Path.home())


def sc(*a):
    return subprocess.run(["systemctl", "--user", *a], capture_output=True, text=True)


def active(u):
    return sc("is-active", "--quiet", u).returncode == 0


def user_systemd_ok() -> bool:
    try:
        return subprocess.run(["systemctl", "--user", "is-system-running"], capture_output=True, timeout=5).returncode in (0, 1)
    except (OSError, subprocess.TimeoutExpired):
        return False


class Validate(unittest.TestCase):
    def setUp(self):
        self.ws = Path(tempfile.mkdtemp(prefix="qb-ws-"))
        (self.ws / "tmp/w1").mkdir(parents=True)
        self.w = str(self.ws / "tmp/w1")
        self.addCleanup(shutil.rmtree, self.ws, True)

    def good(self, cmd="echo hi"):
        return qb.FROZEN_PREFIX + qb.frozen_inner(self.w, cmd, HOME)

    def test_frozen_argv_matches_the_harness_source(self):
        src = (ROOT / "benchmarks/harness/bench_quality.py").read_text()
        for tok in ('"MemoryMax=1500M"', '"MemorySwapMax=0"', '"TasksMax=256"', '"systemd-run", "--user", "--scope", "--quiet"',
                    '"--unshare-all"', '"--die-with-parent"', '"--new-session"', '"--unsetenv", "LD_LIBRARY_PATH", "bash", "-c", cmd'):
            self.assertIn(tok, src)
        self.assertEqual(qb.validate(self.good(), str(self.ws), HOME), (os.path.realpath(self.w), "echo hi"))

    def test_refusals(self):
        g = self.good()
        bad = {
            "memory": [x if x != "MemoryMax=1500M" else "MemoryMax=4G" for x in g],
            "tasks": [x if x != "TasksMax=256" else "TasksMax=10000" for x in g],
            "swap": [x if x != "MemorySwapMax=0" else "MemorySwapMax=1G" for x in g],
            "unit": g[:4] + ["--unit=evil"] + g[4:],
            "slice": g[:4] + ["--slice=-.slice"] + g[4:],
            "property": g[:9] + ["-p", "Delegate=yes"] + g[9:],
            "executable": [x if x != "bwrap" else "/tmp/evil" for x in g],
            "extra_arg": g + ["extra"],
            "fewer_args": g[:-1],
            "option_changed": [x if x != "--unshare-all" else "--share-net" for x in g],
            "env_injection": [x if x != "LD_LIBRARY_PATH" else "PATH" for x in g],
            "workdir_outside": qb.FROZEN_PREFIX + qb.frozen_inner("/tmp", "echo", HOME),
            "workdir_dotdot": qb.FROZEN_PREFIX + qb.frozen_inner(self.w + "/../../..", "echo", HOME),
            "not_list": "systemd-run --user",
            "non_string": g[:-1] + [5],
        }
        for name, argv in bad.items():
            with self.assertRaises((qb.Refused, OSError), msg=name):
                qb.validate(argv, str(self.ws), HOME)
        os.symlink("/tmp", self.ws / "tmp/link")
        with self.assertRaises(qb.Refused):
            qb.validate(qb.FROZEN_PREFIX + qb.frozen_inner(str(self.ws / "tmp/link"), "echo", HOME), str(self.ws), HOME)


DRIVER = r'''
import json, os, socket, sys, threading, time, secrets
sys.path.insert(0, os.path.join(os.getcwd(), "harness"))
import bench_quality                                      # byte copy of the frozen harness module
from bench_quality import run_sandboxed
c = json.loads(sys.argv[1])
res = {}
ws = c["ws"]
def wd(name):
    p = os.path.join(ws, "tmp", name); os.makedirs(p, exist_ok=True); return p
res["authorized"] = run_sandboxed(wd("a"), "echo hello")
open(os.path.join(ws, "marker_limits"), "w").write("1")
res["limits_run"] = run_sandboxed(wd("b"), "sleep 4")
res["program_writes_repo"] = run_sandboxed(wd("c"), f"echo x > {c['repo']}/results/prog.txt")
open(os.path.join(ws, "marker_timeout"), "w").write("1")
res["timeout"] = run_sandboxed(wd("d"), "sleep 30", timeout=2)
time.sleep(1)
res["leftover_child"] = run_sandboxed(wd("e"), "(sleep 100 &) ; echo started")
def raw(req, keep_open=0):
    s = socket.socket(socket.AF_UNIX); s.connect(os.environ["QWSE_BROKER_SOCKET"])
    s.sendall(((req if isinstance(req, str) else json.dumps(req)) + "\n").encode())
    if keep_open:
        time.sleep(keep_open); s.close(); return None
    b = b""
    while not b.endswith(b"\n"):
        x = s.recv(1 << 20)
        if not x: break
        b += x
    return json.loads(b) if b else None
def req(argv, **over):
    r = {"v": 1, "run_id": os.environ["QWSE_BROKER_RUN_ID"], "token": os.environ["QWSE_BROKER_TOKEN"],
         "req_id": secrets.token_hex(16), "op": "run_scored", "argv": argv}
    r.update(over); return r
import qwse_broker_frozen as F
good = F.FROZEN_PREFIX + F.frozen_inner(wd("f"), "echo ok", os.environ["HOME"])
res["raw_ok"] = raw(req(good))["status"]
res["wrong_run_id"] = raw(req(good, run_id="other"))["reason"]
res["wrong_token"] = raw(req(good, token="0" * 64))["reason"]
res["unknown_op"] = raw(req(good, op="start_unit"))["reason"]
res["malformed"] = raw("{not json")["reason"]
res["extra_field"] = raw({**req(good), "properties": {"MemoryMax": "8G"}})["reason"]
res["memorymax_custom"] = raw(req([x if x != "MemoryMax=1500M" else "MemoryMax=8G" for x in good]))["reason"]
res["tasksmax_custom"] = raw(req([x if x != "TasksMax=256" else "TasksMax=4096" for x in good]))["reason"]
res["arbitrary_unit"] = raw(req(good[:4] + ["--unit=evil"] + good[4:]))["reason"]
res["exe_outside"] = raw(req([x if x != "bwrap" else "/usr/bin/sh" for x in good]))["reason"]
res["extra_args"] = raw(req(good + ["more"]))["reason"]
dup = req(good)
raw(dup)
res["duplicate"] = raw(dup)["reason"]
long = req(F.FROZEN_PREFIX + F.frozen_inner(wd("g"), "sleep 3", os.environ["HOME"]))
t = threading.Thread(target=lambda: res.__setitem__("long", raw(long)["status"])); t.start(); time.sleep(1)
res["concurrent"] = raw(req(F.FROZEN_PREFIX + F.frozen_inner(wd("h"), "echo x", os.environ["HOME"])))["reason"]
t.join()
os.environ["QWSE_BROKER_SOCKET"] = "/nonexistent/broker.sock"
res["socket_missing"] = run_sandboxed(wd("i"), "echo never")
if c.get("hang"):
    open(os.path.join(ws, "marker_hang"), "w").write("1")
    os.environ["QWSE_BROKER_SOCKET"] = c["sock"]
    run_sandboxed(wd("j"), "sleep 120", timeout=200)
print(json.dumps(res))
'''


@unittest.skipUnless(user_systemd_ok(), "user systemd manager not reachable")
class Live(unittest.TestCase):
    n = 0

    def setUp(self):
        Live.n += 1
        self.t = Path(tempfile.mkdtemp(prefix="qb-live-"))
        self.repo = self.t / "repo"
        (self.repo / "results").mkdir(parents=True)
        (self.repo / "results/old.txt").write_text("keep")
        self.state = self.t / "state"
        self.ws = self.state / "harness/runs/r/workspace"
        for d in ("harness", "tmp", "cache"):
            (self.ws / d).mkdir(parents=True)
        shutil.copy2(ROOT / "benchmarks/harness/bench_quality.py", self.ws / "harness/bench_quality.py")
        self.assertEqual(hashlib.sha256((self.ws / "harness/bench_quality.py").read_bytes()).hexdigest(),
                         hashlib.sha256((ROOT / "benchmarks/harness/bench_quality.py").read_bytes()).hexdigest())
        (self.ws / "harness/common.py").write_text("ROOT = None\nLlamaServer = chatml = environment_info = "
                                                   "system_snapshot = write_json = None\n")
        shutil.copy2(S / "qwse_broker.py", self.ws / "harness/qwse_broker_frozen.py")
        self.bdir = self.state / "rr1-runs/r/broker"
        self.bdir.mkdir(parents=True, mode=0o700)
        os.chmod(self.bdir, 0o700)
        tag = f"{os.getpid()}x{Live.n}"
        self.run_unit, self.guard, self.slice = f"qwse-tgtest-qb{tag}", f"qwse-tgtest-qbguard{tag}", f"qwsepriv_qbtest{tag}.slice"
        subprocess.run(["systemd-run", "--user", f"--unit={self.guard}", "--collect", "-q", "sleep", "600"], check=True)
        self.prefix = qs.bwrap_args(self.ws, repo=self.repo, state_root=self.state)
        (self.bdir / "sandbox.json").write_text(json.dumps({"prefix": self.prefix}))
        self.sentinel = subprocess.Popen(["sleep", "900"], start_new_session=True)

    def tearDown(self):
        self.assertIsNone(self.sentinel.poll(), "a foreign process was terminated")
        self.sentinel.terminate()
        self.sentinel.wait()
        for u in (f"{self.run_unit}.scope", f"{self.guard}.service", self.slice):
            sc("stop", u)
        for dp, dns, fns in os.walk(self.t):
            os.chmod(dp, 0o700)
        shutil.rmtree(self.t, ignore_errors=True)

    def start(self, hang=False):
        inside = f"/run/user/{os.getuid()}/qwse-broker"
        bw = qs.bwrap_args(self.ws, repo=self.repo, state_root=self.state, runtime_binds=[(self.bdir, inside)])
        qb.install_client(self.ws / "cache/brokerbin")
        token = secrets.token_hex(32)
        env = qs.sandbox_env(dict(os.environ))
        env.pop("LD_LIBRARY_PATH", None)
        env.pop("PYTHONPATH", None)
        env.update(PATH=f"{self.ws}/cache/brokerbin:/usr/bin:/bin", XDG_RUNTIME_DIR=inside,
                   QWSE_BROKER_SOCKET=f"{inside}/broker.sock", QWSE_BROKER_TOKEN=token, QWSE_BROKER_RUN_ID="r")
        cfg = {"ws": str(self.ws), "repo": str(self.repo), "hang": hang, "sock": f"{inside}/broker.sock"}
        payload = [*bw, "env", "-i", *[f"{k}={v}" for k, v in env.items()], "/usr/bin/python3", "-S", "-c", DRIVER, json.dumps(cfg)]
        cmd = ["systemd-run", "--user", "--scope", "-q", f"--unit={self.run_unit}", f"--slice={self.slice}",
               "-p", "MemoryMax=11G", "-p", f"BindsTo={self.guard}.service",
               "/usr/bin/python3", str(S / "qwse_broker.py"), "serve", "--run-id", "r", "--slice", self.slice,
               "--run-unit", f"{self.run_unit}.scope", "--guard-unit", f"{self.guard}.service", "--workspace", str(self.ws),
               "--sock-dir", str(self.bdir), "--sandbox-json", str(self.bdir / "sandbox.json"), "--", *payload]
        return subprocess.Popen(cmd, env={**os.environ, "QWSE_BROKER_TOKEN": token, "PYTHONPATH": ""},
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    def prog_units(self):
        r = sc("list-units", "--all", "--no-legend", "--plain", "qwse-prog-r-*.scope")
        return [l.split()[0] for l in r.stdout.splitlines() if l.split() and sc("is-active", "--quiet", l.split()[0]).returncode == 0]

    def cg_values(self, unit):
        cg = sc("show", "-p", "ControlGroup", "--value", unit).stdout.strip()
        return cg, {f: Path(f"/sys/fs/cgroup{cg}/{f}").read_text().strip() for f in ("memory.max", "memory.swap.max", "pids.max")}

    def test_protocol_limits_hierarchy_cleanup(self):
        seen = {}

        def watch():
            t0 = time.time()
            while time.time() - t0 < 120:
                for u in self.prog_units():
                    if u not in seen:
                        try:
                            seen[u] = self.cg_values(u)
                        except OSError:
                            pass
                time.sleep(0.1)
        th = threading.Thread(target=watch, daemon=True)
        th.start()
        p = self.start()
        out, err = p.communicate(timeout=180)
        self.assertEqual(p.returncode, 0, err[-800:])
        res = json.loads(out.strip().splitlines()[-1])
        self.assertEqual((res["authorized"]["returncode"], res["authorized"]["output"].strip()), (0, "hello"))
        self.assertTrue(res["limits_run"]["passed"])
        # exact frozen per-program cgroup limits, every program unit inside the run's slice
        self.assertTrue(seen, "no program unit observed")
        slice_cg = sc("show", "-p", "ControlGroup", "--value", self.slice).stdout.strip()
        for u, (cg, v) in seen.items():
            self.assertEqual(v, {"memory.max": "1572864000", "memory.swap.max": "0", "pids.max": "256"}, u)
            self.assertTrue(cg.startswith(slice_cg + "/"), cg)
        self.assertNotEqual(res["program_writes_repo"]["returncode"], 0)     # program sandbox: repository hidden
        self.assertEqual((self.repo / "results").iterdir().__next__().name, "old.txt")
        self.assertEqual(sorted(p.name for p in (self.repo / "results").iterdir()), ["old.txt"])
        self.assertEqual(res["timeout"]["returncode"], -9)                     # frozen timeout path
        self.assertIn("started", res["leftover_child"]["output"])
        self.assertEqual(res["raw_ok"], "ok")
        expect = {"wrong_run_id": "run identity", "wrong_token": "run identity", "unknown_op": "unknown operation",
                  "malformed": "malformed", "extra_field": "unexpected request fields", "memorymax_custom": "not the frozen",
                  "tasksmax_custom": "not the frozen", "arbitrary_unit": "not the frozen", "exe_outside": "not the frozen",
                  "extra_args": "unexpected number", "duplicate": "duplicate", "concurrent": "another program"}
        for k, frag in expect.items():
            self.assertIn(frag, res[k] or "", k)
        self.assertEqual(res["long"], "ok")
        self.assertEqual(res["socket_missing"]["returncode"], 125)
        time.sleep(1)
        self.assertEqual(self.prog_units(), [])                                # no program unit left (incl. leftover child)
        log = [json.loads(x) for x in (self.bdir / "broker.log").read_text().splitlines()]
        self.assertTrue(any(e["event"] == "client_gone" for e in log))         # the timed-out client's unit was stopped
        self.assertFalse((self.bdir / "broker.sock").exists())                 # socket removed at exit
        slice_mem = Path(f"/sys/fs/cgroup{slice_cg}/memory.max").read_text().strip() if Path(f"/sys/fs/cgroup{slice_cg}").exists() else None
        self.assertIn(slice_mem, ("11811160064", None))

    def wait_prog(self, timeout=60):
        t0 = time.time()
        while time.time() - t0 < timeout:
            if (self.ws / "marker_hang").exists() and self.prog_units():
                return self.prog_units()
            time.sleep(0.2)
        self.fail("long program never started")

    def test_slice_limit_and_broker_death(self):
        p = self.start(hang=True)
        units = self.wait_prog()
        slice_cg = sc("show", "-p", "ControlGroup", "--value", self.slice).stdout.strip()
        self.assertEqual(Path(f"/sys/fs/cgroup{slice_cg}/memory.max").read_text().strip(), "11811160064")
        run_cg = sc("show", "-p", "ControlGroup", "--value", f"{self.run_unit}.scope").stdout.strip()
        self.assertTrue(run_cg.startswith(slice_cg + "/"))
        broker = [int(x) for x in Path(f"/sys/fs/cgroup{run_cg}/cgroup.procs").read_text().split()
                  if "qwse_broker.py" in Path(f"/proc/{x}/cmdline").read_bytes().decode(errors="replace")]
        self.assertEqual(len(broker), 1)
        os.kill(broker[0], signal.SIGKILL)                                     # only this test's own broker process
        p.communicate(timeout=60)
        t0 = time.time()
        while time.time() - t0 < 30 and (self.prog_units() or active(f"{self.run_unit}.scope")):
            time.sleep(0.3)
        self.assertEqual(self.prog_units(), [], units)
        self.assertFalse(active(f"{self.run_unit}.scope"))

    def test_guard_death_stops_programs(self):
        p = self.start(hang=True)
        units = self.wait_prog()
        sc("stop", f"{self.guard}.service")                                    # the (dummy) guard dies
        p.communicate(timeout=60)
        t0 = time.time()
        while time.time() - t0 < 30 and self.prog_units():
            time.sleep(0.3)
        self.assertEqual(self.prog_units(), [], units)
        self.assertFalse(active(f"{self.run_unit}.scope"))


if __name__ == "__main__":
    unittest.main()


THERMAL_FIXTURE = r'''
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from frozen_bq import run_sandboxed            # byte copy of the frozen bench_quality.py
ROOT = Path(__file__).resolve().parents[2]
w = ROOT / "tmp" / "work1"
w.mkdir(parents=True)
(ROOT / "tmp" / "started").write_text("1")
r = run_sandboxed(w, "sleep 90", timeout=200)
sys.exit(0)
'''


@unittest.skipUnless(user_systemd_ok(), "user systemd manager not reachable")
class ThermalThroughOrchestrator(unittest.TestCase):
    """The real thermal guard (simulated sensor) stops a program the broker started for the frozen run_sandboxed."""

    def test_guard_stop_reaches_broker_programs(self):
        from unittest import mock
        qh = load("qwse_harness", S / "qwse_harness.py")
        home = Path(tempfile.mkdtemp(prefix="qb-th-home-"))
        src = Path(tempfile.mkdtemp(prefix="qb-th-src-"))
        pub = Path(tempfile.mkdtemp(prefix="qb-th-pub-"))
        try:
            with mock.patch.dict(os.environ, {"HOME": str(home)}):
                files = {"benchmarks/harness/fixture_harness.py": THERMAL_FIXTURE,
                         "benchmarks/harness/frozen_bq.py": (ROOT / "benchmarks/harness/bench_quality.py").read_text(),
                         "benchmarks/harness/common.py": "ROOT = None\nLlamaServer = chatml = environment_info = "
                                                         "system_snapshot = write_json = None\n"}
                items = []
                for rel, text in files.items():
                    f = src / rel
                    f.parent.mkdir(parents=True, exist_ok=True)
                    f.write_text(text)
                    items.append({"path": rel, "sha256": qh.sha(f), "size": f.stat().st_size, "exec": False,
                                  "sets": ["fixture"], "authority": "test-fixture", "src": f})
                snap = qh.snapshot(items, {"local": {"benchmarks/harness": ["common"]}, "third_party": [],
                                           "third_party_all": []})
            sensor = home / "sensor"
            sensor.write_text("50000")
            rid = f"qbth-{os.getpid()}"
            env = {k: v for k, v in os.environ.items() if not k.startswith("QWSE_")}
            env.pop("LD_LIBRARY_PATH", None)
            env.pop("PYTHONPATH", None)
            env.update(HOME=str(home), QWSE_THERMAL_TEST_SENSOR=str(sensor), QWSE_PRIVATE_SUITE_SNAPSHOT=str(snap),
                       QWSE_PRIVATE_SUITE_PUBLIC_ROOT=str(pub), QWSE_PRIVATE_SUITE_TEST_BROKER="1")
            p = subprocess.Popen(["/usr/bin/python3", str(S / "rr1_private_suite.py"),
                                  "fixture", rid, "th_tag", "--"], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 text=True)
            t0 = time.time()
            progs = []
            while time.time() - t0 < 90 and not progs:
                r = sc("list-units", "--all", "--no-legend", "--plain", f"qwse-prog-{rid.replace('-', '')}-*.scope")
                progs = [l.split()[0] for l in r.stdout.splitlines() if l.split() and active(l.split()[0])]
                time.sleep(0.3)
            self.assertTrue(progs, "broker program never started")
            sensor.write_text("100000")
            out, err = p.communicate(timeout=120)
            self.assertEqual(p.returncode, 24, err[-800:])
            for u in progs:
                self.assertFalse(active(u), u)
            rd = next((home / ".local/state/qwse/rr1-runs").glob(f"*_{rid}"))
            th = json.loads((rd / f"{rid}.thermal.json").read_text())
            self.assertIn("immediate", th["intervention"]["reason"])
            rec = json.loads((rd / f"{rid}.pipeline.json").read_text())
            self.assertTrue(rec["steps"]["command"]["broker"])
            self.assertEqual(rec["steps"]["broker"]["processes_left"], 0)
            self.assertFalse(active(rec["steps"]["broker"]["slice"]))
        finally:
            for d in (home, src, pub):
                for dp, dns, fns in os.walk(d):
                    os.chmod(dp, 0o700)
                shutil.rmtree(d, ignore_errors=True)
