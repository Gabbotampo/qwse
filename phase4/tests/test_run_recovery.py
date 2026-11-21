"""Run recovery policy (docs/phase4/PHASE4_RUN_RECOVERY_POLICY.md): an interrupted or failed run is never resumed in
place; a full re-run in a new workspace links back to it with --retry-of; nothing is merged, nothing deleted.
SYNTHETIC fixture harness, simulated sensor, harmless processes; artificial HOME.

  cd phase4 && python -m unittest tests.test_run_recovery -v
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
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
st = load("qwse_run_status", S / "qwse_run_status.py")

FIXTURE = r'''
import json, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
a = sys.argv[1:]
tag, mode = a[a.index("--tag") + 1], a[a.index("--mode") + 1]
out = ROOT / "results" / tag / f"quality_{time.strftime('%H%M%S')}"
out.mkdir(parents=True)
s = json.loads((Path(__file__).resolve().parent / "fixture_summary.json").read_text())
s["tasks"][0]["output"] = f"attempt marker {mode}"
(out / "summary.json").write_text(json.dumps(s))
sys.exit(3 if mode == "fail" else 0)
'''


def summary() -> dict:
    t = [{"id": f"he_{i}", "category": "humaneval", "kind": "exec", "lang": "python", "passed": True, "score": 1.0,
          "gen_tokens": 10, "gen_tps": 8.0, "prompt_tokens": 10, "prompt_tps": 30.0, "stopped_by_limit": False,
          "seconds": 0.1, "returncode": 0, "output": ""} for i in range(2)]
    return {"tag": "rec_tag", "task_set": "humaneval-dev-v1", "model": "/x/fam/model.jns",
            "generation": {"temperature": 0.0, "seed": 42, "top_k": 40, "top_p": 0.95, "repeat_penalty": 1.0, "n_predict": 1024,
                           "think": False, "system_prompt": None,
                           "server": {"ngl": "99", "ctx": 32768, "flash_attn": "on", "kv_cache": "q8_0", "extra": ""}},
            "env": {"kernel": "6", "ollama_version": "x", "llama_server_version": "see stderr", "cpu": "AMD Ryzen 7 4800H", "python": "3.14.10"},
            "started": {"time": "2026-11-21 10:00:00", "mem_total": 1, "mem_available": 1, "swap_used": 1, "gtt_used": 1,
                        "vram_used": 1, "load_avg": [0.1, 0.1, 0.1], "cpu_freq_mhz": 1.0, "ac_online": 1, "governor": "x"},
            "tasks": t, "load_seconds": 1.0, "memory": {"rss": 1, "uss": 1, "swap": 0, "gtt_used": 0},
            "aggregate": {"exec_pass_rate": 1.0, "rubric_mean": 0.0, "overall_mean": 1.0, "total_gen_tokens": 20, "mean_gen_tps": 8.0}}


def user_systemd_ok() -> bool:
    try:
        return subprocess.run(["systemctl", "--user", "is-system-running"], capture_output=True, timeout=5).returncode in (0, 1)
    except (OSError, subprocess.TimeoutExpired):
        return False


@unittest.skipUnless(user_systemd_ok(), "user systemd manager not reachable")
class Recovery(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp(prefix="rec-home-"))
        self.src = Path(tempfile.mkdtemp(prefix="rec-src-"))
        self.pub = Path(tempfile.mkdtemp(prefix="rec-pub-"))
        p = mock.patch.dict(os.environ, {"HOME": str(self.home)})
        p.start()
        self.addCleanup(p.stop)
        items = []
        for rel, text in {"benchmarks/harness/fixture_harness.py": FIXTURE,
                          "benchmarks/harness/fixture_summary.json": json.dumps(summary())}.items():
            f = self.src / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text)
            items.append({"path": rel, "sha256": qh.sha(f), "size": f.stat().st_size, "exec": False, "sets": ["fixture"],
                          "authority": "test-fixture", "src": f})
        self.snap = qh.snapshot(items, {"local": {}, "third_party": [], "third_party_all": []})
        (self.home / "sensor").write_text("50000")

    def tearDown(self):
        for d in (self.home, self.src, self.pub):
            for dp, dns, fns in os.walk(d):
                os.chmod(dp, 0o700)
            shutil.rmtree(d, ignore_errors=True)

    def run_suite(self, rid, mode, *opts):
        env = {k: v for k, v in os.environ.items() if not k.startswith("QWSE_")}
        env.pop("LD_LIBRARY_PATH", None)
        env.pop("PYTHONPATH", None)
        env.update(HOME=str(self.home), QWSE_THERMAL_TEST_SENSOR=str(self.home / "sensor"),
                   QWSE_PRIVATE_SUITE_SNAPSHOT=str(self.snap), QWSE_PRIVATE_SUITE_PUBLIC_ROOT=str(self.pub))
        return subprocess.run(["/usr/bin/python3", str(S / "rr1_private_suite.py"), "fixture", rid, "rec_tag", *opts, "--",
                               "--mode", mode], env=env, capture_output=True, text=True, timeout=300)

    def tree(self, d: Path) -> dict:
        return {p.relative_to(d).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in d.rglob("*") if p.is_file()}

    def test_failed_run_rerun_in_new_workspace_and_linked(self):
        r1 = self.run_suite("rec-a", "fail")
        self.assertEqual(r1.returncode, 23, r1.stderr)
        s1 = st.status("rec-a")
        self.assertEqual((s1["state"], s1["records"], s1["workspace"]), ("failed", True, True))
        ws1 = next((qh.root() / "runs").glob("*_rec-a")) / "workspace"
        rd1 = next(qp_root(self.home).glob("*_rec-a"))
        before_ws, before_rd = self.tree(ws1), self.tree(rd1)
        self.assertFalse((self.pub / "rec_tag" / "rec-a").exists())       # no public summary for a failed run
        r2 = self.run_suite("rec-b", "ok", "--retry-of=rec-a")
        self.assertEqual(r2.returncode, 0, r2.stderr)
        # the earlier run is kept byte for byte; only a link record was added to its private directory
        self.assertEqual(self.tree(ws1), before_ws)
        after_rd = self.tree(rd1)
        self.assertEqual({k: v for k, v in after_rd.items() if k != "rec-a.superseded_by.json"}, before_rd)
        self.assertEqual(json.loads((rd1 / "rec-a.superseded_by.json").read_text())["run_id"], "rec-b")
        s1, s2 = st.status("rec-a"), st.status("rec-b")
        self.assertEqual((s1["state"], s1["superseded_by"]), ("failed", "rec-b"))
        self.assertEqual((s2["state"], s2["retry_of"]), ("published", "rec-a"))
        ws2 = next((qh.root() / "runs").glob("*_rec-b")) / "workspace"
        self.assertNotEqual(ws1, ws2)
        # no merge: the public summary comes from the new run's raw file only
        rec2 = json.loads((next(qp_root(self.home).glob("*_rec-b")) / "rec-b.pipeline.json").read_text())
        raws = [p["raw"] for p in rec2["steps"]["published"]]
        self.assertEqual(len(raws), 1)
        self.assertEqual(rec2["steps"]["published"][0]["input_sha256"], hashlib.sha256((ws2 / raws[0]).read_bytes()).hexdigest())
        self.assertIn("attempt marker ok", (ws2 / raws[0]).read_text())
        self.assertEqual(len(list((self.pub / "rec_tag").iterdir())), 1)

    def test_retry_refusals(self):
        self.assertEqual(self.run_suite("rec-c", "ok").returncode, 0)
        r = self.run_suite("rec-d", "ok", "--retry-of=rec-c")                     # a published run is not re-run
        self.assertEqual(r.returncode, 2)
        self.assertIn("published", r.stderr)
        self.assertEqual(self.run_suite("rec-e", "ok", "--retry-of=nonexistent").returncode, 2)
        self.assertEqual(self.run_suite("rec-f", "fail").returncode, 23)
        self.assertEqual(self.run_suite("rec-g", "fail", "--retry-of=rec-f").returncode, 23)
        r = self.run_suite("rec-h", "ok", "--retry-of=rec-f")                     # already superseded by rec-g
        self.assertEqual(r.returncode, 2)
        self.assertIn("superseded", r.stderr)
        self.assertEqual(self.run_suite("rec-i", "ok", "--retry-of=rec-i").returncode, 2)

    def test_incomplete_state(self):
        d = qp_root(self.home) / "2026-11-21_rec-x"
        d.mkdir(parents=True, mode=0o700)                                   # records without a final pipeline record
        self.assertEqual(st.status("rec-x")["state"], "incomplete")
        self.assertEqual(st.status("never-ran")["state"], "unknown")


def qp_root(home: Path) -> Path:
    return home / ".local/state/qwse/rr1-runs"


if __name__ == "__main__":
    unittest.main()
