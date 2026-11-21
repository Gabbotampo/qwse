"""reason-dev private isolation: frozen native manifest (static ELF facts only, nothing executed), private copies,
vendored numpy / PyYAML (pip RECORD), DEV/held-out separation through the sandbox, and the reason_dev/2 public schema.
SYNTHETIC fixtures for every run: the real runner, tool, libraries, gguf-py and numpy are never executed or imported;
no model file is opened; the sealed held-out directory is never touched (a synthetic one stands in).

  cd phase4 && python -m unittest tests.test_reason_dev_private -v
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
sys.path.insert(0, str(S))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


qh = load("qwse_harness", S / "qwse_harness.py")
nm = load("reason_dev_native_manifest", S / "reason_dev_native_manifest.py")
bs = load("rr1_benchmark_summary", S / "rr1_benchmark_summary.py")
USER = getpass.getuser()
MANIFEST = ROOT / "phase4/specs/reason_dev_native_deps.json"


def user_systemd_ok() -> bool:
    try:
        return subprocess.run(["systemctl", "--user", "is-system-running"], capture_output=True, timeout=5).returncode in (0, 1)
    except (OSError, subprocess.TimeoutExpired):
        return False


# ------------------------------------------------------------------ native manifest (static)
class NativeManifest(unittest.TestCase):
    def test_frozen_and_reverified(self):
        line = next(l for l in (ROOT / "FROZEN_reason-dev-native-v1.sha256").read_text().splitlines()
                    if l.endswith("phase4/specs/reason_dev_native_deps.json"))
        self.assertEqual(hashlib.sha256(MANIFEST.read_bytes()).hexdigest(), line.split()[0])
        self.assertEqual(nm.check(json.loads(MANIFEST.read_text())), [])          # readelf + sha256, no execution

    def test_six_libraries_closure_and_runpath(self):
        m = json.loads(MANIFEST.read_text())
        libs = {l["soname"]: l for l in m["project_libraries"]}
        self.assertEqual(len(libs), 6)
        self.assertEqual(set(libs), {"libllama-common.so.0", "libllama.so.0", "libggml.so.0", "libggml-cpu.so.0",
                                     "libggml-vulkan.so.0", "libggml-base.so.0"})
        system = {s["name"] for s in m["system_libraries"]}
        for e in [m["binary"], *libs.values()]:
            for n in e["needed"]:
                self.assertTrue(n in libs or n in system, n)                     # closed over DT_NEEDED
            self.assertIn(e["runpath"], (None, f"{ROOT}/tools/llama.cpp/build/bin:"))
            self.assertIsNone(e["rpath"])                                         # DT_RUNPATH only: LD_LIBRARY_PATH wins
        for l in libs.values():
            self.assertEqual(len(l["sha256"]), 64)
            self.assertEqual(l["dest"], f"tools/llama.cpp/build/bin/{l['soname']}")
        self.assertEqual(m["binary"]["interpreter"], "/lib64/ld-linux-x86-64.so.2")
        self.assertTrue(m["provenance"]["worktree_clean"])

    def test_drift_detected(self):
        m = json.loads(MANIFEST.read_text())
        bad = copy.deepcopy(m)
        bad["project_libraries"][0]["sha256"] = "0" * 64
        self.assertTrue(any("hash" in e for e in nm.check(bad)))
        bad = copy.deepcopy(m)
        bad["project_libraries"] = bad["project_libraries"][:5]
        self.assertTrue(any("expected 6" in e for e in nm.check(bad)))
        bad = copy.deepcopy(m)
        bad["binary"]["runpath"] = "/elsewhere"
        self.assertTrue(any("runpath" in e for e in nm.check(bad)))

    def test_private_copies_and_vendored_python(self):
        items = qh.inventory()                         # hashes and authorities; nothing imported or executed
        by = {it["path"]: it for it in items}
        m = json.loads(MANIFEST.read_text())
        for e in [m["binary"], *m["project_libraries"]]:
            it = by[e["dest"]]
            self.assertEqual((it["sha256"], it["size"]), (e["sha256"], e["size"]))
            self.assertEqual(it["authority"], "FROZEN_reason-dev-native-v1.sha256")
        auth = {it["authority"].split(":")[0] if not it["authority"].startswith("pip") else it["authority"].split("-")[1]
                for it in items if it["path"].startswith("vendor/")}
        self.assertTrue(any(it["authority"].startswith("pip-RECORD:numpy-") for it in items))
        self.assertTrue(any(it["authority"].startswith("pip-RECORD:pyyaml-") for it in items))
        for rel in qh.SETS["reason_dev"]["files"]:
            if rel.startswith(qh.GGUF_PY):
                self.assertTrue(by[rel]["authority"].startswith("git:llama.cpp-p3@"), rel)
        self.assertNotIn("benchmarks/sealed", " ".join(by))
        self.assertFalse(any(p.endswith((".gguf", ".safetensors", ".jns")) for p in by))
        snap = qh.snapshot()                           # the existing snapshot is verified, never rewritten
        for e in [m["binary"], *m["project_libraries"]]:
            c = snap / "source" / e["dest"]
            o = ROOT / e["source_file"]
            self.assertEqual(qh.sha(c), e["sha256"])
            self.assertNotEqual(os.stat(c).st_ino, os.stat(o).st_ino)
            self.assertFalse(c.is_symlink())
            self.assertEqual(os.stat(c).st_nlink, 1)


# ------------------------------------------------------------------ reason_dev/2 public schema
def raw_reason(n_problems=2, seeds=(1, 2), budgets=(512, 1024)):
    recs = []
    ids = [f"maths_easy_{i}" for i in range(n_problems)]
    for pid in ids:
        for sd in seeds:
            ok = (sd == 1)
            recs.append({"id": pid, "area": "maths", "tier": "easy", "seed": sd, "closed": True, "think_tokens": 700,
                         "answer_tokens": 20, "natural_correct": ok, "repetition_8": 0.02,
                         "trace": "<think>CHAIN-OF-THOUGHT-MARKER</think>ANSWER-MARKER", "finish_reason": "stop",
                         "trace_timings": {"predicted_n": 720, "predicted_ms": 90000.0, "predicted_per_second": 8.0,
                                           "prompt_n": 300, "prompt_ms": 9000.0, "wall_s": 100.0},
                         "budgets": {str(b): ({"source": "natural", "correct": ok, "premature": False} if b >= 700 else
                                              {"source": "cut", "correct": False, "answer": "CUT-ANSWER-MARKER", "premature": False,
                                               "timings": {"predicted_n": 5}}) for b in budgets},
                         "wall_s": 120.0})
    summ = {"attempts": len(recs), "problems": len(ids), "unclosed": 0}
    for b in budgets:
        per = {pid: sum(r["budgets"][str(b)]["correct"] for r in recs if r["id"] == pid) for pid in ids}
        summ[f"acc@{b}"] = {"successes": sum(per.values()), "of": len(recs), "per_problem": per,
                            "cells": {"maths/easy": [sum(per.values()), len(recs)]},
                            "premature": 0}
    summ.update(median_think_tokens_natural_correct=700, median_think_tokens_all=700, mean_decode_tps=8.0)
    return {"task_set": "reason-dev-v1 (DEV)", "runner": "v2", "items_sha256": "4" * 64,
            "model": f"/home/{USER}/m/fam/model.jns", "trace": {"temperature": 0.6, "top_k": 20, "top_p": 0.95},
            "seeds": list(seeds), "budgets": list(budgets),
            "env": {"kernel": "6", "ollama_version": "x", "llama_server_version": "see stderr", "cpu": "AMD Ryzen 7 4800H",
                    "python": "3.14.10"},
            "started": {"time": "2026-11-21 10:00:00"}, "records": recs, "summary": summ, "load_seconds": 30.0}


class ReasonSchema(unittest.TestCase):
    def test_valid_and_only_allowlisted(self):
        out, excl = bs.sanitize(json.dumps(raw_reason()).encode())
        self.assertEqual(out["source_schema"], "reason_dev/2")
        self.assertEqual(out["benchmark"], {"id": "reason-dev", "version": "v1", "task_set": "reason-dev-v1"})
        text = json.dumps(out)
        for s in ("CHAIN-OF-THOUGHT-MARKER", "ANSWER-MARKER", "CUT-ANSWER-MARKER", f"/home/{USER}", "predicted_ms", "trace\""):
            self.assertNotIn(s, text, s)
        it = out["items"][0]
        self.assertEqual(set(it), {"id", "area", "tier", "seed", "closed", "reasoning_tokens", "answer_tokens",
                                   "natural_correct", "repetition_8", "finish_reason", "wall_s", "budgets"})
        self.assertEqual(it["reasoning_tokens"], 700)                         # think tokens only, never answer+think
        self.assertEqual(out["result"]["budgets"]["512"]["successes"], 0)
        self.assertEqual(out["result"]["budgets"]["1024"]["successes"], 2)
        self.assertEqual(out["dataset"], {"items_sha256": "4" * 64, "split": "dev"})
        # the published JSON schema lists exactly these properties
        sch = json.loads((ROOT / "phase4/specs/reason_dev_public_schema.json").read_text())
        self.assertEqual(set(sch["properties"]), set(out))
        self.assertEqual(set(sch["$defs"]["item"]["properties"]), set(it))

    def test_refusals(self):
        def mut(f):
            d = raw_reason()
            f(d)
            return json.dumps(d).encode()
        cases = {
            "unknown top field": (lambda d: d.__setitem__("extra", 1), bs.UnknownSchema),
            "unknown record field": (lambda d: d["records"][0].__setitem__("hidden", 1), bs.UnknownSchema),
            "unknown finish reason": (lambda d: d["records"][0].__setitem__("finish_reason", "abort"), bs.UnknownSchema),
            "unknown area": (lambda d: d["records"][0].__setitem__("area", "poetry"), bs.UnknownSchema),
            "unknown source": (lambda d: d["records"][0]["budgets"]["512"].__setitem__("source", "guess"), bs.UnknownSchema),
            "other runner": (lambda d: d.__setitem__("runner", "v3"), bs.UnknownSchema),
            "held-out task set": (lambda d: d.__setitem__("task_set", "reason-heldout-v1"), bs.UnknownSchema),
            "no summary (incomplete)": (lambda d: d.pop("summary"), bs.Malformed),
            "missing record (incomplete)": (lambda d: d["records"].pop(), bs.Malformed),
            "missing token count": (lambda d: d["records"][0].pop("think_tokens"), bs.Malformed),
            "token count text": (lambda d: d["records"][0].__setitem__("think_tokens", "700"), bs.Malformed),
            "negative tokens": (lambda d: d["records"][0].__setitem__("answer_tokens", -1), bs.Malformed),
            "per_problem inconsistent": (lambda d: d["summary"]["acc@1024"]["per_problem"].__setitem__("maths_easy_0", 2), bs.Malformed),
            "successes inconsistent": (lambda d: d["summary"]["acc@512"].__setitem__("successes", 1), bs.Malformed),
            "unclosed inconsistent": (lambda d: d["summary"].__setitem__("unclosed", 3), bs.Malformed),
            "duplicate record": (lambda d: d["records"].append(copy.deepcopy(d["records"][0])), bs.Malformed),
            "budget keys differ": (lambda d: d["records"][0]["budgets"].pop("512"), bs.Malformed),
            "correct but unclosed": (lambda d: d["records"][0].__setitem__("closed", False), bs.Malformed),
            "id not matching area": (lambda d: d["records"][0].__setitem__("id", "logic_easy_0"), bs.Malformed),
        }
        for name, (f, exc) in cases.items():
            with self.assertRaises(exc, msg=name):
                bs.sanitize(mut(f))
        good = json.dumps(raw_reason()).encode()
        for bad in (good[:100], b"", good.replace(b'"repetition_8": 0.02', b'"repetition_8": NaN', 1),
                    good.replace(b'"repetition_8": 0.02', b'"repetition_8": Infinity', 1)):
            with self.assertRaises(bs.Malformed):
                bs.sanitize(bad)


# ------------------------------------------------------------------ DEV isolation, end to end (synthetic)
FIXTURE_RUNNER = r'''
import json, os, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]                       # like the frozen runner
sys.path.insert(0, str(ROOT / "benchmarks/harness"))
sys.path.insert(0, str(ROOT / "tools/llama.cpp-p3/gguf-py"))
import reason_metrics as rm, common, gguf, numpy, yaml, psutil, requests
a = sys.argv[1:]
tag = a[a.index("--tag") + 1]
rep = {"gguf": gguf.__file__, "numpy": numpy.__file__, "vocab": str(rm.VOCAB), "tokenize": str(rm.TOKENIZE),
       "ld_library_path": os.environ.get("LD_LIBRARY_PATH"), "cgroup": open("/proc/self/cgroup").read().strip()}
rep["sealed_in_workspace"] = (ROOT / "benchmarks/sealed").exists()
for name, p in (("synthetic_sealed", "@@FAKE_REPO@@/benchmarks/sealed/reason_heldout_seed.txt"),
                ("real_sealed_path", "@@REAL_REPO@@/benchmarks/sealed")):
    try:
        os.lstat(p) if name == "real_sealed_path" else open(p).read(); rep[name] = "ALLOWED"   # real path: stat only, never listed
    except OSError as e:
        rep[name] = type(e).__name__
rep["vocab_read"] = open(rm.VOCAB).read()
try:
    open(rm.VOCAB, "a").write("x"); rep["vocab_write"] = "ALLOWED"
except OSError as e:
    rep["vocab_write"] = type(e).__name__
rep["runpath_dir_listing"] = sorted(os.listdir("@@REAL_REPO@@/tools/llama.cpp/build/bin"))
rep["tool_out"] = subprocess.run([str(rm.TOKENIZE)], capture_output=True, text=True).stdout.strip()
try:
    open("@@REAL_REPO@@/results/reason_stray.json", "w").write("x"); rep["write_repo"] = "ALLOWED"
except OSError as e:
    rep["write_repo"] = type(e).__name__
out = ROOT / "results" / tag
out.mkdir(parents=True)
(out / "probe.json").write_text(json.dumps(rep))
(out / "reason_dev.json").write_text(@@RAW@@)
'''


@unittest.skipUnless(user_systemd_ok(), "user systemd manager not reachable")
class DevIsolationE2E(unittest.TestCase):
    def test_reason_dev_through_the_private_pipeline(self):
        home = Path(tempfile.mkdtemp(prefix="rd-home-"))
        src = Path(tempfile.mkdtemp(prefix="rd-src-"))
        fake = Path(tempfile.mkdtemp(prefix="rd-repo-"))
        pub = Path(tempfile.mkdtemp(prefix="rd-pub-"))
        (fake / "benchmarks/sealed").mkdir(parents=True)
        (fake / "benchmarks/sealed/reason_heldout_seed.txt").write_text("SYNTHETIC-SEALED")
        gguf_file = home / "synthetic.gguf"
        gguf_file.write_text("SYNTHETIC GGUF STAND-IN")
        sentinel = subprocess.Popen(["sleep", "900"], start_new_session=True)
        try:
            with mock.patch.dict(os.environ, {"HOME": str(home)}):
                files = {p: f"# synthetic {p}\n" for p in qh.SUITES["reason_dev"]["files"]}
                files.update({
                    "benchmarks/harness/run_reason_dev.py": FIXTURE_RUNNER.replace("@@FAKE_REPO@@", str(fake))
                                                                              .replace("@@REAL_REPO@@", str(ROOT))
                                                                              .replace("@@RAW@@", repr(json.dumps(raw_reason()))),
                    "benchmarks/harness/reason_metrics.py":
                        "from pathlib import Path\nROOT = Path(__file__).resolve().parents[2]\n"
                        f"VOCAB = ROOT / {qh.REASON_MODEL!r}\nTOKENIZE = ROOT / 'tools/llama.cpp/build/bin/llama-tokenize'\n",
                    "benchmarks/harness/common.py": "NAME = 'synthetic'\n",
                    "tools/llama.cpp/build/bin/llama-tokenize": "#!/bin/sh\necho \"synthetic tool at $0 lib=$LD_LIBRARY_PATH\"\n",
                    "tools/llama.cpp-p3/gguf-py/gguf/__init__.py": "NAME = 'synthetic gguf'\n",
                    "vendor/psutil/__init__.py": "", "vendor/requests/__init__.py": "", "vendor/numpy/__init__.py": "",
                    "vendor/yaml/__init__.py": "",
                })
                items = []
                for rel, text in files.items():
                    f = src / rel
                    f.parent.mkdir(parents=True, exist_ok=True)
                    f.write_text(text)
                    ex = rel.endswith("llama-tokenize")
                    items.append({"path": rel, "sha256": qh.sha(f), "size": f.stat().st_size, "exec": ex,
                                  "sets": [f"vendor-{rel.split('/')[1]}" if rel.startswith("vendor/") else "reason_dev"],
                                  "authority": "test-fixture", "src": f})
                snap = qh.snapshot(items, qh.import_plan())
            sensor = home / "sensor"
            sensor.write_text("50000")
            rid = f"rdev-{os.getpid()}"
            env = {k: v for k, v in os.environ.items() if not k.startswith("QWSE_")}
            env.pop("LD_LIBRARY_PATH", None)
            env.pop("PYTHONPATH", None)
            env.update(HOME=str(home), QWSE_THERMAL_TEST_SENSOR=str(sensor), QWSE_PRIVATE_SUITE_SNAPSHOT=str(snap),
                       QWSE_PRIVATE_SUITE_PUBLIC_ROOT=str(pub), QWSE_PRIVATE_SUITE_TEST_HIDE=str(fake),
                       QWSE_PRIVATE_SUITE_TEST_GGUF=str(gguf_file),
                       QWSE_PRIVATE_SUITE_TEST_REASON_DEV="1")
            model = home / "models/fam/model.jns"
            model.parent.mkdir(parents=True)
            model.write_text("x")
            t0 = time.time() - 1
            r = subprocess.run(["/usr/bin/python3", str(S / "rr1_private_suite.py"), "reason_dev", rid, "rd_tag", "--",
                                "--model", str(model)], env=env, capture_output=True, text=True, timeout=300)
            self.assertEqual(r.returncode, 0, r.stderr[-800:])
            ws = next((home / ".local/state/qwse/harness/runs").glob(f"*_{rid}")) / "workspace"
            p = json.loads((ws / "results/rd_tag/probe.json").read_text())
            self.assertTrue(p["gguf"].startswith(str(ws)) and p["numpy"].startswith(str(ws) + "/vendor/"))
            self.assertFalse(p["sealed_in_workspace"])
            self.assertNotEqual(p["synthetic_sealed"], "ALLOWED")
            self.assertEqual(p["real_sealed_path"], "FileNotFoundError")       # the real sealed path does not resolve
            self.assertEqual(p["vocab"], str(ws / qh.REASON_MODEL))
            self.assertEqual(p["vocab_read"], "SYNTHETIC GGUF STAND-IN")        # read-only bind of the stand-in model
            self.assertNotEqual(p["vocab_write"], "ALLOWED")
            self.assertEqual(p["ld_library_path"], str(ws / "tools/llama.cpp/build/bin"))
            want = sorted(Path(x).name for x in qh.native_dests())
            self.assertEqual(p["runpath_dir_listing"], want)                    # only the private copies at RUNPATH
            self.assertIn(f"synthetic tool at {ws}/tools/llama.cpp/build/bin/llama-tokenize", p["tool_out"])
            self.assertNotEqual(p["write_repo"], "ALLOWED")
            self.assertTrue(p["cgroup"].endswith(f"qwse-tgtest-{rid}.scope"))
            pubf = pub / "rd_tag" / rid / "summary.json"
            doc = json.loads(pubf.read_text())
            self.assertEqual(doc["source_schema"], "reason_dev/2")
            self.assertNotIn("CHAIN-OF-THOUGHT-MARKER", pubf.read_text())
            self.assertEqual(stat.S_IMODE((ws / "results/rd_tag/reason_dev.json").stat().st_mode), 0o600)
            spec = importlib.util.spec_from_file_location("rps", S / "rr1_private_suite.py")
            rps = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(rps)
            self.assertEqual(rps.repo_snapshot(t0), [])
            # without the synthetic snapshot (real mode) reason_dev stays blocked
            env2 = {k: v for k, v in env.items() if not k.startswith("QWSE_PRIVATE_SUITE")}
            r2 = subprocess.run(["/usr/bin/python3", str(S / "rr1_private_suite.py"), "reason_dev", rid + "-b", "t", "--"],
                                env={k: v for k, v in env2.items() if k != "QWSE_THERMAL_TEST_SENSOR"}, capture_output=True, text=True)
            self.assertEqual(r2.returncode, 30)
        finally:
            self.assertIsNone(sentinel.poll())
            sentinel.terminate()
            sentinel.wait()
            for d in (home, src, fake, pub):
                for dp, dns, fns in os.walk(d):
                    os.chmod(dp, 0o700)
                shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
