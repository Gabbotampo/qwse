"""Tests of the private frozen-harness architecture: scripts/qwse_harness.py (snapshots, workspaces, isolation checks)
and scripts/rr1_private_suite.py (orchestration: workspace -> guarded run -> raw summary -> sanitiser -> public
summary). SYNTHETIC fixtures only: an artificial HOME, a synthetic harness tree with a fixture harness that mimics the
frozen ones (root from __file__, results under <root>/results/<tag>/, a local `common` module, a vendored package),
simulated temperatures, harmless processes. No real harness, benchmark, model or inference.

  cd phase4 && python -m unittest tests.test_private_harness -v
"""
from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))
import _qwse_test_policy as _qwse_policy  # noqa: E402
_qwse_policy.module_gate(__file__, __name__)  # refuses before any other import (PHASE4_TEST_SAFETY_V2)

import copy
import getpass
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
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "scripts"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


sys.path.insert(0, str(S))
qh = load("qwse_harness", S / "qwse_harness.py")
ps = load("rr1_private_suite", S / "rr1_private_suite.py")
tg = load("thermal_guard_ph", S / "thermal_guard.py")
qp = qh.qwse_private
USER = getpass.getuser()

FIXTURE = r'''
import json, os, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))          # like the frozen harnesses
import common                                                      # local module (same name as the real one)
import fakepkg                                                     # vendored third-party stand-in
ROOT = Path(__file__).resolve().parents[2]                         # like common.py
a = sys.argv[1:]
tag = a[a.index("--tag") + 1]
mode = a[a.index("--mode") + 1] if "--mode" in a else "ok"
rc = int(a[a.index("--rc") + 1]) if "--rc" in a else 0
out = ROOT / "results" / tag / f"quality_{time.strftime('%Y%m%d-%H%M%S')}"
out.mkdir(parents=True)
rel = Path("results") / tag / "relative_marker.txt"                # relative to the cwd
rel.write_text("cwd-relative")
fd, tmpf = tempfile.mkstemp()
os.close(fd)
cache = Path(os.environ["XDG_CACHE_HOME"]) / "fixture.cache"
cache.write_text("c")
info = {"root": str(ROOT), "cwd": os.getcwd(), "tmp": tmpf, "cache": str(cache), "rel": str(rel.resolve()),
        "common": common.__file__, "fakepkg": fakepkg.__file__, "file_based": str(out)}
(out.parent / "paths.json").write_text(json.dumps(info))
if mode == "escape":
    (ROOT / "results" / ".." / ".." / "escaped.txt").write_text("x")
if mode == "symlink":
    os.symlink("/tmp", ROOT / "results" / tag / "link")
if mode == "slow":
    time.sleep(30)
if mode != "incomplete":
    s = json.loads((Path(__file__).resolve().parent / "fixture_summary.json").read_text())
    if mode == "unknown_schema":
        s["surprise"] = 1
    (out / "summary.json").write_text(json.dumps(s))
sys.exit(rc)
'''


def raw_summary() -> dict:
    home = f"/home/{USER}"
    t = [{"id": f"he_{i:03d}", "category": "humaneval", "kind": "exec", "lang": "python", "passed": i % 2 == 0,
          "score": 1.0 if i % 2 == 0 else 0.0, "gen_tokens": 100, "gen_tps": 8.0, "prompt_tokens": 200,
          "prompt_tps": 30.0, "stopped_by_limit": False, "seconds": 0.1, "returncode": 0,
          "output": f"{home}/secret 10.1.2.3 TRANSCRIPT-MARKER"} for i in range(4)]
    return {"tag": "fixture_tag", "task_set": "humaneval-dev-v1", "model": f"{home}/m/fam/model.jns",
            "generation": {"temperature": 0.0, "seed": 42, "top_k": 40, "top_p": 0.95, "repeat_penalty": 1.0,
                           "n_predict": 1024, "think": False, "system_prompt": "PROMPT-MARKER",
                           "server": {"ngl": "99", "ctx": 32768, "flash_attn": "on", "kv_cache": "q8_0", "extra": ""}},
            "env": {"kernel": "6.0", "ollama_version": "x", "llama_server_version": "see stderr", "cpu": "AMD Ryzen 7 4800H",
                    "python": "3.14.10"},
            "started": {"time": "2026-11-20 10:00:00", "mem_total": 1, "mem_available": 1, "swap_used": 1, "gtt_used": 1,
                        "vram_used": 1, "load_avg": [0.1, 0.1, 0.1], "cpu_freq_mhz": 1.0, "ac_online": 1, "governor": "x"},
            "tasks": t, "load_seconds": 1.0, "memory": {"rss": 2 ** 30, "uss": 2 ** 30, "swap": 0, "gtt_used": 0},
            "aggregate": {"exec_pass_rate": 0.5, "rubric_mean": 0.0, "overall_mean": 0.5, "total_gen_tokens": 400,
                          "mean_gen_tps": 8.0}}


def unlock_rm(p: Path):
    if not p.exists():
        return
    for dp, dns, fns in os.walk(p):
        os.chmod(dp, 0o700)
    shutil.rmtree(p, ignore_errors=True)


def user_systemd_ok() -> bool:
    try:
        return subprocess.run(["systemctl", "--user", "is-system-running"], capture_output=True, timeout=5).returncode in (0, 1)
    except (OSError, subprocess.TimeoutExpired):
        return False


class Base(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp(prefix="qwse-ph-home-"))
        self.src = Path(tempfile.mkdtemp(prefix="qwse-ph-src-"))
        p = mock.patch.dict(os.environ, {"HOME": str(self.home)})
        p.start()
        self.addCleanup(p.stop)
        self.addCleanup(unlock_rm, self.home)
        self.addCleanup(unlock_rm, self.src)
        files = {"benchmarks/harness/fixture_harness.py": FIXTURE,
                 "benchmarks/harness/common.py": "NAME = 'synthetic common'\n",
                 "benchmarks/harness/fixture_summary.json": json.dumps(raw_summary()),
                 "vendor/fakepkg/__init__.py": "VERSION = '1'\n",
                 "scripts/run_fixture.sh": "#!/bin/sh\nexit 0\n"}
        self.items = []
        for rel, text in files.items():
            f = self.src / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text)
            if rel.endswith(".sh"):
                f.chmod(0o755)
            self.items.append({"path": rel, "sha256": qh.sha(f), "size": f.stat().st_size,
                               "exec": rel.endswith(".sh"), "sets": ["fixture"], "authority": "test-fixture", "src": f})
        self.plan = {"local": {"benchmarks/harness": ["common"]}, "third_party": ["fakepkg"],
                     "third_party_all": ["fakepkg"]}

    def snap(self, items=None, plan=None) -> Path:
        return qh.snapshot(copy.deepcopy(items or self.items), plan or self.plan)

    def make_writable(self, p: Path):
        for dp, dns, fns in os.walk(p):
            os.chmod(dp, 0o700)
            for n in fns:
                os.chmod(os.path.join(dp, n), 0o600)


# ------------------------------------------------------------------ 8.1 snapshots
class Snapshots(Base):
    def test_byte_copy_hashes_sizes_inodes_permissions(self):
        d = self.snap()
        self.assertTrue(d.name.startswith("rr1h-"))
        self.assertEqual(stat.S_IMODE(os.lstat(d).st_mode), 0o500)
        for it in self.items:
            c = d / "source" / it["path"]
            self.assertEqual(c.read_bytes(), it["src"].read_bytes())
            self.assertEqual((qh.sha(c), c.stat().st_size), (it["sha256"], it["size"]))
            self.assertNotEqual(c.stat().st_ino, it["src"].stat().st_ino)
            self.assertEqual(c.stat().st_nlink, 1)
            self.assertEqual(stat.S_IMODE(c.stat().st_mode), 0o500 if it["exec"] else 0o400)
        self.assertEqual(len(qh.verify_snapshot(d)), len(self.items))
        for dp, _, _ in os.walk(d / "source"):
            self.assertEqual(stat.S_IMODE(os.lstat(dp).st_mode), 0o500)
        self.assertEqual(stat.S_IMODE(os.lstat(qh.root()).st_mode), 0o700)

    def test_existing_snapshot_verified_not_rewritten(self):
        d1 = self.snap()
        ino = (d1 / "manifest.sha256").stat().st_ino
        d2 = self.snap()
        self.assertEqual(d1, d2)
        self.assertEqual((d2 / "manifest.sha256").stat().st_ino, ino)

    def tamper(self, d: Path, fn):
        self.make_writable(d)
        fn(d / "source")
        for dp, dns, fns in os.walk(d / "source", topdown=False):
            for n in fns:
                if not os.path.islink(os.path.join(dp, n)):
                    os.chmod(os.path.join(dp, n), 0o400)
            os.chmod(dp, 0o500)
        os.chmod(d, 0o500)

    def test_missing_unexpected_modified_symlink_hardlink(self):
        cases = {
            "missing": lambda s: (s / "benchmarks/harness/common.py").unlink(),
            "unexpected": lambda s: (s / "benchmarks/harness/extra.py").write_text("x"),
            "modified": lambda s: (s / "benchmarks/harness/common.py").write_text("NAME = 'changed'\n"),
            "symlink": lambda s: os.symlink("/etc/hostname", s / "benchmarks/harness/link.py"),
            "hardlink": lambda s: os.link(s / "benchmarks/harness/common.py", s / "vendor/fakepkg/hl.py"),
        }
        for name, fn in cases.items():
            with self.subTest(name):
                unlock_rm(qh.root() / "snapshots")
                d = self.snap()
                self.tamper(d, fn)
                with self.assertRaises(qh.HarnessError):
                    qh.verify_snapshot(d)
                with self.assertRaises(qh.HarnessError):       # and no workspace from it
                    qh.workspace(d, f"run-{name}")

    def test_writable_snapshot_refused(self):
        d = self.snap()
        os.chmod(d, 0o700)
        with self.assertRaisesRegex(qh.HarnessError, "writable"):
            qh.verify_snapshot(d)

    def test_id_collision_refused(self):
        d = self.snap()
        other = copy.deepcopy(self.items)
        f = self.src / "benchmarks/harness/common.py"
        f.write_text("NAME = 'another'\n")
        other[1]["sha256"], other[1]["size"] = qh.sha(f), f.stat().st_size
        tm = qh.manifest_text(other)
        pj = json.dumps(self.plan, sort_keys=True, indent=1) + "\n"
        with mock.patch.object(qh, "snapshot_id", lambda m, p: d.name):   # forced collision on the id
            with self.assertRaises(qh.HarnessError):
                qh.snapshot(other, self.plan)

    def test_authority(self):
        idx = {"a.py": [("FROZEN_x.sha256", "1" * 64)]}
        self.assertEqual(qh.authority("a.py", "1" * 64, idx), "FROZEN_x.sha256")
        with self.assertRaisesRegex(qh.HarnessError, "differs"):
            qh.authority("a.py", "2" * 64, idx)
        with mock.patch.object(qh, "git_committed", lambda rel: "3" * 64):
            self.assertEqual(qh.authority("b.py", "3" * 64, idx), "published-commit")
            with self.assertRaisesRegex(qh.HarnessError, "not identical"):
                qh.authority("b.py", "4" * 64, idx)

    def test_real_inventory_is_authorised(self):
        items = qh.inventory()                                 # read-only: hashes and authorities, no copy
        self.assertTrue(all(it["authority"] for it in items))
        paths = {it["path"] for it in items}
        for excluded in ("benchmarks/sealed/", "benchmarks/tasks/code_hard_heldout.py", "models/", "results/"):
            self.assertFalse(any(p.startswith(excluded) for p in paths), excluded)
        self.assertIn("benchmarks/harness/bench_quality.py", paths)
        self.assertTrue(any(p.startswith("vendor/requests/") for p in paths))


# ------------------------------------------------------------------ 8.2 workspaces
class Workspaces(Base):
    def test_two_independent_workspaces(self):
        d = self.snap()
        w1, w2 = qh.workspace(d, "ws-one"), qh.workspace(d, "ws-two")
        inodes = lambda root: {os.stat(p).st_ino for p in root.rglob("*") if p.is_file()}
        s_in = inodes(d / "source")
        self.assertFalse(inodes(w1) & inodes(w2))
        self.assertFalse(inodes(w1) & s_in)
        (w1 / "results" / "out.txt").write_text("one")
        self.assertFalse((w2 / "results" / "out.txt").exists())
        with self.assertRaises(PermissionError):
            (w1 / "benchmarks/harness/common.py").write_text("x")     # code is read-only
        qh.verify_snapshot(d)                                         # snapshot unchanged
        qh.check(w1), qh.check(w2)
        with self.assertRaisesRegex(qh.HarnessError, "already used"):
            qh.workspace(d, "ws-one")

    def test_repository_untouched(self):
        t0 = time.time() - 1
        d = self.snap()
        qh.workspace(d, "ws-repo")
        self.assertEqual(ps.repo_snapshot(t0), [])

    def test_workspace_location_and_env(self):
        with self.assertRaises(qh.HarnessError):
            qh.check(ROOT / "results")
        env = qh.controlled_env(Path(tempfile.gettempdir()), {"PATH": f"{ROOT}/.venv/bin:/usr/bin", "PYTHONPATH": str(ROOT),
                                                                "QWSE_ROOT": str(ROOT), "HOME": str(self.home)})
        self.assertNotIn(str(ROOT), env["PATH"])
        self.assertNotIn(str(ROOT), env["PYTHONPATH"])
        self.assertNotIn("QWSE_ROOT", env)
        with self.assertRaisesRegex(qh.HarnessError, "points into the repository"):
            qh.controlled_env(Path("/tmp"), {"PATH": "/usr/bin", "SOME_DIR": f"{ROOT}/results"})


# ------------------------------------------------------------------ 8.3 paths and 8.4 imports (fixture run directly)
class PathsImports(Base):
    def run_fixture(self, ws: Path, mode="ok"):
        env = qh.controlled_env(ws)
        return subprocess.run(["env", "-i", *[f"{k}={v}" for k, v in env.items()], qh.PYTHON, "-S", "-s",
                               "benchmarks/harness/fixture_harness.py", "--tag", "t1", "--mode", mode],
                              cwd=ws, capture_output=True, text=True)

    def test_allowed_writes_stay_in_workspace(self):
        ws = qh.workspace(self.snap(), "paths-ok")
        r = self.run_fixture(ws)
        self.assertEqual(r.returncode, 0, r.stderr)
        info = json.loads((ws / "results/t1/paths.json").read_text())
        real = os.path.realpath(ws)
        for k in ("root", "cwd", "tmp", "cache", "rel", "common", "fakepkg", "file_based"):
            self.assertTrue(os.path.realpath(info[k]).startswith(real), k)
        self.assertTrue(info["common"].endswith("workspace/benchmarks/harness/common.py"))
        self.assertTrue(info["fakepkg"].endswith("workspace/vendor/fakepkg/__init__.py"))
        qh.check(ws)                                                   # still clean afterwards

    def test_symlink_in_results_refused(self):
        ws = qh.workspace(self.snap(), "paths-link")
        self.run_fixture(ws, "symlink")
        with self.assertRaisesRegex(qh.HarnessError, "symbolic link"):
            qh.check(ws)

    def test_traversal_lands_outside_workspace_and_is_detected(self):
        ws = qh.workspace(self.snap(), "paths-escape")
        self.run_fixture(ws, "escape")
        self.assertTrue((ws.parent / "escaped.txt").exists())          # private run directory, not the repo
        self.assertFalse((ROOT / "escaped.txt").exists())

    def test_repo_write_detection(self):
        fake = Path(tempfile.mkdtemp(prefix="qwse-fake-repo-"))
        self.addCleanup(shutil.rmtree, fake, True)
        (fake / "old.txt").write_text("x")
        t0 = time.time() + 0.5
        time.sleep(1)
        (fake / "results").mkdir()
        (fake / "results/new.json").write_text("{}")
        (fake / "__pycache__").mkdir()
        (fake / "__pycache__/m.cpython-314.pyc").write_text("")
        with mock.patch.object(ps, "REPO", fake):
            self.assertEqual(ps.repo_snapshot(t0), ["results/new.json"])

    def test_args(self):
        ws = qh.workspace(self.snap(), "paths-args")
        model = self.src / "m.jns"
        model.write_text("x")
        self.assertEqual(ps.check_args(["--model", str(model), "--n-predict", "1"], ws)[:2], ["--model", str(model)])
        for bad in (["--tag", "x"], ["--tasks", "/abs/t.py"], ["--tasks", "../t.py"], ["--model", "rel.jns"],
                    ["--model", str(self.src / "missing.jns")]):
            with self.assertRaises(ps.Fail, msg=str(bad)):
                ps.check_args(bad, ws)

    def test_imports(self):
        ws = qh.workspace(self.snap(), "imports-ok")
        out = qh.check(ws)["checks"]["imports"]
        self.assertEqual(out["resolved"]["benchmarks/harness:common"], "workspace")
        self.assertEqual(out["resolved"]["fakepkg"], "workspace")
        # a module that only the repository provides is refused
        plan = {"local": {"benchmarks/harness": ["common"]}, "third_party": ["qwse_private"], "third_party_all": []}
        real_env = qh.controlled_env
        with mock.patch.object(qh, "controlled_env", lambda w: {**real_env(w), "PYTHONPATH": f"{w}/vendor:{S}"}):
            with self.assertRaisesRegex(qh.HarnessError, "qwse_private -> REPOSITORY"):
                qh.workspace(self.snap(plan=plan), "imports-repo")
        # a missing module is an explicit error
        plan = {"local": {"benchmarks/harness": ["common", "not_there"]}, "third_party": [], "third_party_all": []}
        with self.assertRaisesRegex(qh.HarnessError, "not_there -> MISSING"):
            qh.workspace(self.snap(plan=plan), "imports-missing")


# ------------------------------------------------------------------ 8.5 pipeline and 8.7 guard (orchestrator, test mode)
@unittest.skipUnless(user_systemd_ok(), "user systemd manager not reachable")
class Pipeline(Base):
    n = 0

    def setUp(self):
        super().setUp()
        Pipeline.n += 1
        self.pub = Path(tempfile.mkdtemp(prefix="qwse-ph-pub-"))
        self.addCleanup(unlock_rm, self.pub)
        self.sensor = self.home / "sensor"
        self.sensor.write_text("50000")
        self.snapdir = self.snap()
        self.sentinel = subprocess.Popen(["sleep", "600"], start_new_session=True)
        self.addCleanup(lambda: (self.sentinel.terminate(), self.sentinel.wait()))

    def run_suite(self, run_id, *hargs, env_extra=None, suite="fixture"):
        env = {k: v for k, v in os.environ.items() if not k.startswith("QWSE_")}
        env.pop("LD_LIBRARY_PATH", None)
        env.pop("PYTHONPATH", None)
        env.update(HOME=str(self.home), QWSE_THERMAL_TEST_SENSOR=str(self.sensor),
                   QWSE_PRIVATE_SUITE_SNAPSHOT=str(self.snapdir), QWSE_PRIVATE_SUITE_PUBLIC_ROOT=str(self.pub),
                   **(env_extra or {}))
        r = subprocess.run([qh.PYTHON, str(S / "rr1_private_suite.py"), suite, run_id, "fixture_tag", "--", *hargs],
                           env=env, capture_output=True, text=True, timeout=300)
        self.assertIsNone(self.sentinel.poll(), "a foreign process was terminated")
        return r

    def rid(self, name):
        return f"{name}-{os.getpid()}-{Pipeline.n}"

    def ws(self, rid):
        return next((qh.root() / "runs").glob(f"*_{rid}")) / "workspace"

    def record(self, rid):
        d = next((self.home / ".local/state/qwse/rr1-runs").glob(f"*_{rid}"))
        return d, json.loads((d / f"{rid}.pipeline.json").read_text())

    def test_success_raw_private_public_sanitised(self):
        rid = self.rid("ok")
        t0 = time.time() - 1
        r = self.run_suite(rid, "--mode", "ok")
        self.assertEqual(r.returncode, 0, r.stderr)
        pub = self.pub / "fixture_tag" / rid / "summary.json"
        text = pub.read_text()
        for s in (f"/home/{USER}", "10.1.2.3", "TRANSCRIPT-MARKER", "PROMPT-MARKER"):
            self.assertNotIn(s, text)
        doc = json.loads(text)
        self.assertEqual((doc["source_schema"], doc["result"]["passed"], doc["result"]["total"]), ("bench_quality/1", 2, 4))
        raw = list((self.ws(rid) / "results/fixture_tag").glob("*/summary.json"))
        self.assertEqual(len(raw), 1)                                   # raw kept privately, unchanged
        self.assertIn("TRANSCRIPT-MARKER", raw[0].read_text())
        self.assertEqual(stat.S_IMODE(os.lstat(self.ws(rid) / "results").st_mode), 0o700)
        self.assertEqual(stat.S_IMODE(raw[0].stat().st_mode), 0o600)    # umask 077 inside the scope
        d, rec = self.record(rid)
        self.assertEqual(rec["exit"], 0)
        self.assertEqual(rec["steps"]["published"][0]["input_sha256"], qh.sha(raw[0]))
        self.assertEqual(rec["steps"]["published"][0]["output_sha256"], qh.sha(pub))
        self.assertEqual(stat.S_IMODE((d / f"{rid}.pipeline.json").stat().st_mode), 0o600)
        self.assertTrue((d / f"{rid}.thermal.json").exists())           # thermal guard records, private
        self.assertEqual(json.loads((d / f"{rid}.wrapper.json").read_text())["records_ok"], True)
        self.assertEqual(ps.repo_snapshot(t0), [])                      # nothing written in the repository

    def test_failures_publish_nothing(self):
        cases = [("rc", ["--mode", "ok", "--rc", "3"], 23), ("rc75", ["--mode", "ok", "--rc", "75"], 23),
                 ("rc74", ["--mode", "ok", "--rc", "74"], 23), ("incomplete", ["--mode", "incomplete"], 26),
                 ("unknown", ["--mode", "unknown_schema"], 27),
                 # since the sandbox (2026-11-21) the escaping write is PREVENTED: the harness fails (23), nothing lands
                 ("escape", ["--mode", "escape"], 23),
                 ("symlink", ["--mode", "symlink"], 29)]
        for name, hargs, code in cases:
            with self.subTest(name):
                rid = self.rid(name)
                r = self.run_suite(rid, *hargs)
                self.assertEqual(r.returncode, code, r.stderr)
                self.assertFalse((self.pub / "fixture_tag" / rid).exists())
                self.assertEqual([p.name for p in (self.pub / "fixture_tag").glob(f".{rid}*")], [])
                self.assertEqual(self.record(rid)[1]["exit"], code)
                self.assertFalse((self.ws(rid).parent / "escaped.txt").exists())

    def test_guard_refusal_without_sensor(self):
        rid = self.rid("nosensor")
        self.sensor.unlink()
        r = self.run_suite(rid, "--mode", "ok")
        self.assertEqual(r.returncode, 22, r.stderr)
        self.assertFalse((self.pub / "fixture_tag" / rid).exists())
        self.assertEqual(list((self.ws(rid) / "results").iterdir()), [])    # the harness never ran

    def test_existing_public_never_overwritten(self):
        rid = self.rid("exists")
        dest = self.pub / "fixture_tag" / rid
        dest.mkdir(parents=True)
        (dest / "summary.json").write_text("keep")
        r = self.run_suite(rid, "--mode", "ok")
        self.assertEqual(r.returncode, 28, r.stderr)
        self.assertEqual((dest / "summary.json").read_text(), "keep")

    def test_thermal_stop_publishes_nothing(self):
        rid = self.rid("hot")
        p = subprocess.Popen([qh.PYTHON, "-c", f"import time,os\ntime.sleep(8)\nopen({str(self.sensor)!r},'w').write('100000')"])
        r = self.run_suite(rid, "--mode", "slow")
        p.wait()
        self.assertEqual(r.returncode, 24, r.stderr)
        self.assertFalse((self.pub / "fixture_tag" / rid).exists())
        d, _ = self.record(rid)
        self.assertIn("immediate", json.loads((d / f"{rid}.thermal.json").read_text())["intervention"]["reason"])

    def test_blocked_and_real_mode_restrictions(self):
        r = self.run_suite(self.rid("blocked"), suite="reason_dev")
        self.assertEqual(r.returncode, 30)
        env = {k: v for k, v in os.environ.items() if not k.startswith("QWSE_")}
        env.update(HOME=str(self.home), QWSE_PRIVATE_SUITE_SNAPSHOT=str(self.snapdir))
        r = subprocess.run([qh.PYTHON, str(S / "rr1_private_suite.py"), "fixture", self.rid("real"), "t", "--"],
                           env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)                                # no fixture suite outside test mode
        r = subprocess.run([qh.PYTHON, str(S / "rr1_private_suite.py"), "he_dev", self.rid("real2"), "t", "--"],
                           env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 20)                               # no test snapshot outside test mode
        self.assertIn("test mode only", r.stderr)

    def test_guard_unchanged(self):
        self.assertEqual((tg.WARN_C, tg.PERSIST_C, tg.PERSIST_S, tg.IMMEDIATE_C, tg.INTERVAL_S),
                         (90.0, 95.0, 10.0, 100.0, 2.0))
        rid = self.rid("guard")
        self.assertEqual(self.run_suite(rid, "--mode", "ok").returncode, 0)
        d, _ = self.record(rid)
        th = json.loads((d / f"{rid}.thermal.json").read_text())
        self.assertEqual(th["thresholds_c"], {"warn": 90.0, "stop_persistent": 95.0, "persist_s": 10.0,
                                              "stop_immediate": 100.0})
        self.assertTrue(th["scope"]["control_group"].endswith(f"qwse-tgtest-{rid}.scope"))
        self.assertEqual(th["status"], "scope ended")


# ------------------------------------------------------------------ 8.6 exporter on a synthetic repository
class Export(Base):
    def test_export_contains_only_sanitised(self):
        ex = load("export_public_ph", S / "export_public.py")
        seals = sorted(ROOT.glob("FROZEN_export-v*.sha256"), key=lambda q: int(q.stem.rsplit("-v", 1)[1]))
        seal = seals[-1] if seals else ROOT / "FROZEN_phase4-plan.sha256"   # newest export seal (2026-12-04)
        frozen = next(x.split()[0] for x in seal.read_text().splitlines()
                      if x.endswith("scripts/export_public.py") and not x.startswith("#"))
        self.assertEqual(qh.sha(S / "export_public.py"), frozen)
        tree, out = Path(tempfile.mkdtemp(prefix="ph-tree-")), Path(tempfile.mkdtemp(prefix="ph-out-"))
        self.addCleanup(shutil.rmtree, tree, True)
        self.addCleanup(shutil.rmtree, out, True)
        (tree / "docs/paper/src").mkdir(parents=True)
        (tree / "docs/paper/build_pdf.sh").write_text("for lang in en it; do :; done\n")
        for src in ex.PAPER:
            (tree / src).parent.mkdir(parents=True, exist_ok=True)
            (tree / src).write_text("paper\n")
        (tree / "public").mkdir()
        (tree / "public/README.md").write_text("# readme @@HF_LINK@@\n")
        (tree / "docs/phase4").mkdir(parents=True)
        (tree / "docs/phase4/NOTE.md").write_text("public documentation\n")
        # private side, in the artificial HOME: snapshot, workspace with a raw summary, run records
        snap = self.snap()
        ws = qh.workspace(snap, "export-run")
        (ws / "results/fixture_tag/quality_1").mkdir(parents=True)
        (ws / "results/fixture_tag/quality_1/summary.json").write_text(json.dumps(raw_summary()))
        rd = qp.new_run_dir("export-run")
        for n in ("export-run.thermal.json", "export-run.wrapper.json", "export-run.env.txt", "export-run.transcript.txt"):
            qp.write_record(rd, n, f"SYNTH-SECRET hf_{'A' * 34} {USER}".encode())
        # public side: only the sanitised summary
        bs = ps.bs
        doc, _ = bs.sanitize(json.dumps(raw_summary()).encode())
        sd = tree / "results/sanitized/fixture_tag/export-run"
        sd.mkdir(parents=True)
        (sd / "summary.json").write_text(json.dumps(doc, indent=1) + "\n")

        def no_git(cmd, *a, **k):
            return subprocess.CompletedProcess(cmd, 0, "", "")
        with mock.patch.object(ex, "ROOT", tree), mock.patch.object(ex.subprocess, "run", no_git), \
                mock.patch.object(sys, "argv", ["export_public.py", "--out", str(out)]), mock.patch("builtins.print"):
            rc = ex.main()
        self.assertEqual(rc, 0)                                         # no exporter check failed
        names = {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
        self.assertIn("results/sanitized/fixture_tag/export-run/summary.json", names)
        self.assertIn("docs/phase4/NOTE.md", names)
        joined = " ".join(names)
        for bad in ("workspace", "snapshots", "harness/runs", "rr1-runs", "thermal", "wrapper", "env.txt",
                    "transcript", "pipeline", "manifest.sha256", "fixture_harness", "quality_1"):
            self.assertNotIn(bad, joined, bad)
        text = "".join(p.read_text(errors="replace") for p in out.rglob("*") if p.is_file())
        for s in ("SYNTH-SECRET", "hf_" + "A" * 34, "TRANSCRIPT-MARKER", "PROMPT-MARKER", "10.1.2.3"):
            self.assertNotIn(s, text)


if __name__ == "__main__":
    unittest.main()
