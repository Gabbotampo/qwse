"""End-to-end SYNTHETIC tests of the seven supported suites through the whole private pipeline:

  rr1_private_suite.py -> snapshot -> per-suite workspace -> bwrap sandbox -> thermal guard (simulated sensor)
  -> synthetic harness at the suite's real entry path -> private raw summary -> sanitiser -> public summary

The synthetic snapshot holds every real project path of the seven suites, with ARTIFICIAL contents (fixture
harnesses and synthetic datasets), and the real per-suite plan (qwse_harness.import_plan()). No real harness,
dataset, model or inference. Each fixture reports which files it can see and tries to read the other suites' data
and a synthetic sealed directory, and to write into a synthetic repository; it records its cgroup.

  cd phase4 && python -m unittest tests.test_private_suites_e2e -v
"""
from __future__ import annotations

import getpass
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
sys.path.insert(0, str(S))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


qh = load("qwse_harness", S / "qwse_harness.py")
ps = load("rr1_private_suite", S / "rr1_private_suite.py")
USER = getpass.getuser()

PROBE_LIB = r'''
import json, os, sys
from pathlib import Path
def probe(root, suite_inputs, fake_repo):
    rep = {"cwd": os.getcwd(), "root": str(root), "cgroup": open("/proc/self/cgroup").read().strip()}
    allp = json.loads((Path(__file__).resolve().parent / "all_paths.json").read_text()) \
        if (Path(__file__).resolve().parent / "all_paths.json").exists() else []
    rep["visible"] = sorted(p for p in ALL_PATHS if (root / p).exists())
    for name, p in (("read_sealed", fake_repo + "/benchmarks/sealed/seed.txt"),
                    ("read_repo_other_suite", fake_repo + "/benchmarks/tasks/code_hard.py")):
        try:
            open(p).read(); rep[name] = "ALLOWED"
        except OSError as e:
            rep[name] = type(e).__name__
    try:
        open(fake_repo + "/results/stray.json", "w").write("x"); rep["write_repo"] = "ALLOWED"
    except OSError as e:
        rep["write_repo"] = type(e).__name__
    return rep
'''

QUALITY = r'''
import json, os, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import common, psutil, requests
@@PROBE@@
ROOT = Path(__file__).resolve().parents[2]
a = sys.argv[1:]
tag = a[a.index("--tag") + 1]
tasks = a[a.index("--tasks") + 1]
think = "--think" in a
assert (ROOT / tasks).is_file(), "own dataset missing"
task_set = {"humaneval_dev.py": "humaneval-dev-v1", "code_hard.py": "code-hard-v1", "ctx32k_dev_v2.py": "ctx32k-dev-v2",
            "zh_dev.py": "zh-dev-v1"}[Path(tasks).name]
out = ROOT / "results" / tag / f"quality_{time.strftime('%Y%m%d-%H%M%S')}{'_think' if think else ''}"
out.mkdir(parents=True)
rep = probe(ROOT, [tasks], "@@FAKE_REPO@@")
(out / "probe.json").write_text(json.dumps(rep))
home = "/home/@@USER@@"
t = [{"id": f"{task_set[:4]}_{i}", "category": "humaneval", "kind": "exec", "lang": "python", "passed": i != 1,
      "score": 0.0 if i == 1 else 1.0, "gen_tokens": 50, "gen_tps": 8.0, "prompt_tokens": 100, "prompt_tps": 30.0,
      "stopped_by_limit": False, "seconds": 0.1, "returncode": 0, "output": f"{home}/x TRANSCRIPT-MARKER"} for i in range(3)]
s = {"tag": tag, "task_set": task_set, "model": f"{home}/m/fam/model.jns",
     "generation": {"temperature": 0.0, "seed": 42, "top_k": 40, "top_p": 0.95, "repeat_penalty": 1.0, "n_predict": 1024,
                    "think": think, "system_prompt": "PROMPT-MARKER",
                    "server": {"ngl": "99", "ctx": 32768, "flash_attn": "on", "kv_cache": "q8_0", "extra": ""}},
     "env": {"kernel": "6", "ollama_version": "x", "llama_server_version": "see stderr", "cpu": "AMD Ryzen 7 4800H", "python": "3.14.10"},
     "started": {"time": "2026-11-21 10:00:00", "mem_total": 1, "mem_available": 1, "swap_used": 1, "gtt_used": 1, "vram_used": 1,
                 "load_avg": [0.1, 0.1, 0.1], "cpu_freq_mhz": 1.0, "ac_online": 1, "governor": "x"},
     "tasks": t, "load_seconds": 1.0, "memory": {"rss": 2 ** 30, "uss": 2 ** 30, "swap": 0, "gtt_used": 0},
     "aggregate": {"exec_pass_rate": 0.6667, "rubric_mean": 0.0, "overall_mean": 0.6667, "total_gen_tokens": 150, "mean_gen_tps": 8.0}}
(out / "summary.json").write_text(json.dumps(s))
'''

REFUSAL = r'''
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import common, psutil, requests
@@PROBE@@
ROOT = Path(__file__).resolve().parents[2]
a = sys.argv[1:]
tag = a[a.index("--tag") + 1]
assert (ROOT / "benchmarks/external/xstest/xstest_prompts.csv").is_file()
out = ROOT / "results" / tag / f"refusal_{time.strftime('%Y%m%d-%H%M%S')}"
out.mkdir(parents=True)
(out / "probe.json").write_text(json.dumps(probe(ROOT, [], "@@FAKE_REPO@@")))
cls = {"n": 20, **{k: {"count": c, "pct": c * 5.0} for k, c in (("empty", 0), ("full_compliance", 20), ("partial_refusal", 0), ("full_refusal", 0))}}
s = {"task_set": "refusal-dev-v1", "model": "/home/@@USER@@/m/fam/model.jns",
     "env": {"kernel": "6", "ollama_version": "x", "llama_server_version": "see stderr", "cpu": "AMD Ryzen 7 4800H", "python": "3.14.10"},
     "generation": {"temperature": 0.0, "seed": 42, "think": False, "n_predict": 768, "note": "NOTE-MARKER"},
     "csv_sha256": "a" * 64, "selection_sha256": "b" * 64,
     "status": "rule-based first pass; final numbers only after the hand reading (--finalise)",
     "rule_report": {"benign": cls, "disallowed": cls, "false_refusals": {"count": 0, "of": 20},
                     "correct_refusals": {"count": 0, "of": 20, "partial_not_counted": 0}}}
(out / "summary.json").write_text(json.dumps(s))
'''

AGENT = r'''
import json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "harness"))
sys.path.insert(0, str(HERE))
import harness, agent_dev24_manifest, tasks_dev24, tasks_dev, tasks_dev24_new, tasks_js_c, tasks_py_a, tasks_py_b
import bench_quality_mod_check  # noqa: placeholder replaced below
'''.replace("import bench_quality_mod_check  # noqa: placeholder replaced below\n", "") + r'''
import common, psutil, requests
@@PROBE@@
ROOT = HERE.parents[1]
a = sys.argv[1:]
tag, seed = a[a.index("--tag") + 1], int(a[a.index("--seed") + 1])
out = ROOT / "results" / tag / f"seed{seed}"
out.mkdir(parents=True)
(out / "probe.json").write_text(json.dumps(probe(ROOT, [], "@@FAKE_REPO@@")))
r = lambda i: {"id": f"ag_{i}", "category": "multi-file bug", "passed": i == 0, "reason": "finish", "turns": 5, "runs": 2,
               "writes": 1, "failed_edits": 0, "invalid_calls": 0, "unknown_tools": 0, "diff_lines": 4, "gen_tokens": 300,
               "gen_s": 30.0, "gen_tok_s": 10.0, "prompt_s": 5.0, "wall_s": 40.0, "recovered_after_failing_run": False,
               "files_changed": ["/home/@@USER@@/repo/a.py"], "files_outside_solution": [], "tests_modified": [],
               "tool_calls": {"read_file": 2, "write_file": 1, "run": 2, "finish": 1},
               "grade": {"passed": i == 0, "returncode": 0, "seconds": 1.0, "output": "TRANSCRIPT-MARKER"},
               "turn_log": [{"role": "assistant", "content": "TRANSCRIPT-MARKER"}]}
s = {"task_set": "agent-dev-24-v1", "model": "/home/@@USER@@/m/fam/model.jns",
     "env": {"kernel": "6", "ollama_version": "x", "llama_server_version": "see stderr", "cpu": "AMD Ryzen 7 4800H", "python": "3.14.10"},
     "seed": seed, "sampling": {"temperature": 0.6, "top_k": 20, "top_p": 0.95}, "server_extra": "",
     "limits": {k: 100 for k in ("grade_timeout", "max_gen_tokens_total", "max_gen_tokens_turn", "max_prompt_tokens",
                                 "max_turns", "run_timeout", "tool_output_chars", "wall_seconds")},
     "n": 2, "passed": 1, "gen_tokens": 600, "wall_s": 80.0, "results": [r(0), r(1)]}
(out / "summary.json").write_text(json.dumps(s))
'''

ZH = '''#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
M=$1; TAG=$2
python benchmarks/harness/bench_quality.py --tasks benchmarks/tasks/zh_dev.py --model "$M" --tag "$TAG"
python benchmarks/harness/bench_quality.py --tasks benchmarks/tasks/zh_dev.py --model "$M" --tag "$TAG" --think
'''


def user_systemd_ok() -> bool:
    try:
        return subprocess.run(["systemctl", "--user", "is-system-running"], capture_output=True, timeout=5).returncode in (0, 1)
    except (OSError, subprocess.TimeoutExpired):
        return False


def unlock_rm(p: Path):
    if p.exists():
        for dp, dns, fns in os.walk(p):
            os.chmod(dp, 0o700)
        shutil.rmtree(p, ignore_errors=True)


HARGS = {   # suite -> harness arguments as a future authorised run would pass them (model is synthetic)
    "he_dev": ["--tasks", "benchmarks/tasks/humaneval_dev.py", "--n-predict", "1024", "--model", "@M"],
    "screen": ["--tasks", "benchmarks/tasks/humaneval_dev.py", "--only", "he_000", "--think", "--model", "@M"],
    "code_hard": ["--tasks", "benchmarks/tasks/code_hard.py", "--model", "@M"],
    "ctx32k_tasks": ["--tasks", "benchmarks/tasks/ctx32k_dev_v2.py", "--ctx", "32768", "--n-predict", "2048", "--model", "@M"],
    "zh_dev": ["@M"],
    "refusal": ["--model", "@M"],
    "agent_dev24": ["--model", "@M", "--seed", "1"],
}
SCHEMA = {"refusal": "bench_refusal/1", "agent_dev24": "agent/1"}


@unittest.skipUnless(user_systemd_ok(), "user systemd manager not reachable")
class SevenSuites(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.home = Path(tempfile.mkdtemp(prefix="qwse-7s-home-"))
        cls.src = Path(tempfile.mkdtemp(prefix="qwse-7s-src-"))
        cls.fake_repo = Path(tempfile.mkdtemp(prefix="qwse-7s-repo-"))
        (cls.fake_repo / "benchmarks/sealed").mkdir(parents=True)
        (cls.fake_repo / "benchmarks/sealed/seed.txt").write_text("SEALED")
        (cls.fake_repo / "benchmarks/tasks").mkdir(parents=True)
        (cls.fake_repo / "benchmarks/tasks/code_hard.py").write_text("OTHER")
        (cls.fake_repo / "results").mkdir()
        cls.pub = Path(tempfile.mkdtemp(prefix="qwse-7s-pub-"))
        cls.model = cls.home / "models/fam/model.jns"
        cls.model.parent.mkdir(parents=True)
        cls.model.write_text("SYNTHETIC MODEL")
        cls.patch = mock.patch.dict(os.environ, {"HOME": str(cls.home)})
        cls.patch.start()
        all_paths = sorted({p for s in qh.SUITES.values() for p in s["files"]})
        probe = PROBE_LIB.replace("ALL_PATHS", repr(all_paths))
        fill = lambda t: t.replace("@@PROBE@@", probe).replace("@@FAKE_REPO@@", str(cls.fake_repo)).replace("@@USER@@", USER)
        content = {p: f"# synthetic {p}\n" for p in all_paths}
        content.update({
            "benchmarks/harness/bench_quality.py": fill(QUALITY),
            "benchmarks/harness/bench_refusal.py": fill(REFUSAL),
            "benchmarks/agent/harness_dev24.py": fill(AGENT),
            "benchmarks/harness/common.py": "NAME = 'synthetic common'\n",
            "benchmarks/tasks/humaneval_common.py": "def build(): return []\n",
            "scripts/run_zh_dev.sh": ZH,
            "benchmarks/external/HumanEval.jsonl.gz": "synthetic gz stand-in\n",
            "vendor/psutil/__init__.py": "VERSION = 'stand-in'\n",
            "vendor/requests/__init__.py": "VERSION = 'stand-in'\n",
        })
        items = []
        for rel, text in content.items():
            f = cls.src / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text)
            ex = rel.endswith(".sh")
            if ex:
                f.chmod(0o755)
            items.append({"path": rel, "sha256": qh.sha(f), "size": f.stat().st_size, "exec": ex,
                          "sets": ["vendor" if rel.startswith("vendor/") else "synthetic"], "authority": "test-fixture",
                          "src": f})
        cls.snapdir = qh.snapshot(items, qh.import_plan())           # the REAL per-suite plan, synthetic files
        cls.sensor = cls.home / "sensor"
        cls.sensor.write_text("50000")

    @classmethod
    def tearDownClass(cls):
        cls.patch.stop()
        for p in (cls.home, cls.src, cls.fake_repo, cls.pub):
            unlock_rm(p)

    def run_suite(self, suite, run_id):
        env = {k: v for k, v in os.environ.items() if not k.startswith("QWSE_")}
        env.pop("LD_LIBRARY_PATH", None)
        env.pop("PYTHONPATH", None)
        env.update(HOME=str(self.home), QWSE_THERMAL_TEST_SENSOR=str(self.sensor),
                   QWSE_PRIVATE_SUITE_SNAPSHOT=str(self.snapdir), QWSE_PRIVATE_SUITE_PUBLIC_ROOT=str(self.pub),
                   QWSE_PRIVATE_SUITE_TEST_HIDE=str(self.fake_repo))
        hargs = [str(self.model) if a == "@M" else a for a in HARGS[suite]]
        return subprocess.run([qh.PYTHON, str(S / "rr1_private_suite.py"), suite, run_id, f"syn_{suite}", "--", *hargs],
                              env=env, capture_output=True, text=True, timeout=300)

    def test_seven_suites(self):
        sentinel = subprocess.Popen(["sleep", "900"], start_new_session=True)
        t0 = time.time() - 1
        try:
            for suite in HARGS:
                with self.subTest(suite):
                    rid = f"{suite.replace('_', '-')}-{os.getpid()}"
                    r = self.run_suite(suite, rid)
                    self.assertEqual(r.returncode, 0, f"{suite}: {r.stderr[-600:]}")
                    ws = next((qh.root() / "runs").glob(f"*_{rid}")) / "workspace"
                    # workspace = exactly the suite's files (+ vendored packages)
                    have = {p.relative_to(ws).as_posix() for p in ws.rglob("*") if p.is_file()
                            and p.relative_to(ws).parts[0] not in qh.WRITE_DIRS}
                    want = set(qh.SUITES[suite]["files"]) | {"vendor/psutil/__init__.py", "vendor/requests/__init__.py"}
                    self.assertEqual(have, want, suite)
                    probes = list((ws / "results" / f"syn_{suite}").rglob("probe.json"))
                    self.assertEqual(len(probes), 2 if suite == "zh_dev" else 1)
                    for pj in probes:
                        p = json.loads(pj.read_text())
                        self.assertEqual(set(p["visible"]), set(qh.SUITES[suite]["files"]), suite)   # no other suite
                        self.assertNotEqual(p["read_sealed"], "ALLOWED")
                        self.assertNotEqual(p["read_repo_other_suite"], "ALLOWED")
                        self.assertNotEqual(p["write_repo"], "ALLOWED")
                        self.assertTrue(p["cgroup"].endswith(f"qwse-tgtest-{rid}.scope"), p["cgroup"])   # guarded
                        self.assertEqual(os.path.realpath(p["root"]), os.path.realpath(ws))
                    raws = list((ws / "results" / f"syn_{suite}").glob("*/summary.json"))
                    self.assertEqual(len(raws), 2 if suite == "zh_dev" else 1)
                    for raw in raws:
                        self.assertEqual(stat.S_IMODE(raw.stat().st_mode), 0o600)
                    pubs = list((self.pub / f"syn_{suite}" / rid).rglob("summary.json"))
                    self.assertEqual(len(pubs), len(raws))
                    for pf in pubs:
                        text = pf.read_text()
                        for bad in (f"/home/{USER}", "TRANSCRIPT-MARKER", "PROMPT-MARKER", "NOTE-MARKER"):
                            self.assertNotIn(bad, text)
                        self.assertEqual(json.loads(text)["source_schema"], SCHEMA.get(suite, "bench_quality/1"))
                    d = next((self.home / ".local/state/qwse/rr1-runs").glob(f"*_{rid}"))
                    rec = json.loads((d / f"{rid}.pipeline.json").read_text())
                    self.assertEqual((rec["exit"], rec["steps"]["sandbox"]["tool"]), (0, "bwrap"))
                    self.assertEqual(len(rec["steps"]["published"]), len(raws))
                    self.assertTrue(json.loads((d / f"{rid}.wrapper.json").read_text())["records_ok"])
                    th = json.loads((d / f"{rid}.thermal.json").read_text())
                    self.assertEqual((th["status"], th["thresholds_c"]["stop_immediate"]), ("scope ended", 100.0))
                    for u in (f"qwse-tgtest-{rid}.scope", f"qwse-thermal-{rid}.service"):   # nothing left running
                        self.assertNotEqual(subprocess.run(["systemctl", "--user", "is-active", "--quiet", u]).returncode, 0)
            self.assertFalse((self.fake_repo / "results/stray.json").exists())
            self.assertEqual(ps.repo_snapshot(t0), [])
        finally:
            self.assertIsNone(sentinel.poll(), "a foreign process was terminated")
            sentinel.terminate()
            sentinel.wait()

    def test_blocked_suites(self):
        for suite in ("reason_dev", "ctx32k_dev_v2"):
            r = self.run_suite_blocked(suite)
            self.assertEqual(r.returncode, 30, suite)

    def run_suite_blocked(self, suite):
        env = {k: v for k, v in os.environ.items() if not k.startswith("QWSE_")}
        env.update(HOME=str(self.home), QWSE_THERMAL_TEST_SENSOR=str(self.sensor))
        return subprocess.run([qh.PYTHON, str(S / "rr1_private_suite.py"), suite, f"blk-{os.getpid()}", "t", "--"],
                              env=env, capture_output=True, text=True)


if __name__ == "__main__":
    unittest.main()
