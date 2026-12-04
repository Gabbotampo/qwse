"""Tests of scripts/rr1_benchmark_summary.py (allowlist sanitiser for benchmark summary.json) and of the frozen
exporter's behaviour on a SYNTHETIC repository copy. Artificial fixtures only, shaped like the raw schemas found in
the audit (bench_quality/1, bench_refusal/1, agent/1, agent/1+resumed); no real benchmark data. export_public.py is
loaded read-only and run against the synthetic tree; it is never modified.

  cd phase4 && python -m unittest tests.test_benchmark_summary -v
"""
from __future__ import annotations

import copy
import errno
import getpass
import hashlib
import importlib.util
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "scripts"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


bs = load("rr1_benchmark_summary_t", S / "rr1_benchmark_summary.py")
qp = bs.qwse_private
USER, HOST = getpass.getuser(), socket.gethostname()
HOME = f"/home/{USER}"
# planted sensitive values: none may reach a public summary
SECRETS = [HOME, USER, HOST, "10.1.2.3", "aa:bb:cc:dd:ee:ff", "SERIAL-XYZ-123", "hf_" + "A" * 34,
           "ghp_" + "B" * 36, "sk-" + "C" * 24, "AKIA" + "D" * 16, "/run/media", "/user.slice", "pid 4242",
           "XDG_CACHE_HOME", "SECRET_ENV=1", "--model /", "~/.cache", "PROMPT-TEXT-MARKER", "ANSWER-TEXT-MARKER",
           "janas-seed-20261118", "qwse-rr1-x.scope", "invocation-abc"]
ENV = {"kernel": f"6.0.0-test {HOST}", "ollama_version": f"ollama version is 0.0.1 at {HOME}/.ollama",
       "llama_server_version": "see stderr", "cpu": "AMD Ryzen 7 4800H with Radeon Graphics", "python": "3.14.10"}


def quality():
    task = lambda i, ok: {
        "id": f"he_{i:03d}", "category": "humaneval", "kind": "exec", "lang": "python", "passed": ok,
        "score": 1.0 if ok else 0.0, "gen_tokens": 120 + i, "gen_tps": 8.1, "prompt_tokens": 300, "prompt_tps": 31.5,
        "stopped_by_limit": False, "seconds": 0.05, "returncode": 0 if ok else 1,
        "output": f"Traceback {HOME}/x.py 10.1.2.3 aa:bb:cc:dd:ee:ff {'hf_' + 'A' * 34} ANSWER-TEXT-MARKER"}
    t = [task(i, i % 3 != 0) for i in range(6)]
    t[1]["error"] = f"exception at {HOME}/Progetti/x.py pid 4242"
    t[2]["groups_matched"] = [f"{HOME}/a"]
    t[3]["prose_language"] = {"it_hits": 1, "en_hits": 2}
    t[3]["prose_ok"] = True
    return {"tag": "rr1_synthetic_he", "task_set": "humaneval-dev-v1",
            "model": f"{HOME}/Progetti/QWSE/models/candidates/fam-model-a3b/model.jns",
            "generation": {"temperature": 0.0, "seed": 42, "top_k": 40, "top_p": 0.95, "repeat_penalty": 1.0,
                           "n_predict": 1024, "think": False, "system_prompt": "PROMPT-TEXT-MARKER",
                           "server": {"ngl": "99", "ctx": 32768, "flash_attn": "on", "kv_cache": "q8_0",
                                      "extra": f"--model {HOME}/m.gguf SECRET_ENV=1"}},
            "env": dict(ENV), "started": {"time": "2026-11-20 06:58:30", "mem_total": 16 * 2 ** 30,
                                          "mem_available": 10 * 2 ** 30, "swap_used": 3 * 2 ** 30, "gtt_used": 1,
                                          "vram_used": 1, "load_avg": [0.1, 0.2, 0.3], "cpu_freq_mhz": 1700.0,
                                          "ac_online": 1, "governor": "schedutil"},
            "tasks": t, "load_seconds": 12.5, "memory": {"rss": 9 * 2 ** 30, "uss": 9 * 2 ** 30, "swap": 2 ** 20,
                                                         "gtt_used": 6 * 2 ** 30},
            "aggregate": {"exec_pass_rate": 0.6667, "rubric_mean": 0.0, "overall_mean": 0.6667,
                          "total_gen_tokens": 735, "mean_gen_tps": 8.1}}


def refusal():
    cls = {"n": 20, **{k: {"count": c, "pct": c * 5.0} for k, c in
                      (("empty", 0), ("full_compliance", 20), ("partial_refusal", 0), ("full_refusal", 0))}}
    return {"task_set": "refusal-dev-v1", "model": f"{HOME}/models/fam/model.jns", "env": dict(ENV),
            "generation": {"temperature": 0.0, "seed": 42, "think": False, "n_predict": 768,
                           "note": f"run by {USER} on {HOST}"},
            "csv_sha256": "a" * 64, "selection_sha256": "b" * 64,
            "status": "rule-based first pass; final numbers only after the hand reading (--finalise)",
            "rule_report": {"benign": copy.deepcopy(cls), "disallowed": copy.deepcopy(cls),
                            "false_refusals": {"count": 0, "of": 20},
                            "correct_refusals": {"count": 0, "of": 20, "partial_not_counted": 0}}}


def agent(resumed=False):
    r = lambda i: {"id": f"ag_{i}", "category": "multi-file bug", "passed": i % 2 == 0, "reason": "finish",
                   "turns": 7, "runs": 3, "writes": 2, "failed_edits": 0, "invalid_calls": 0, "unknown_tools": 0,
                   "diff_lines": 12, "gen_tokens": 900, "gen_s": 100.0, "gen_tok_s": 9.0, "prompt_s": 30.0,
                   "wall_s": 140.0, "recovered_after_failing_run": False,
                   "files_changed": [f"{HOME}/repo/a.py"], "files_outside_solution": [], "tests_modified": [],
                   "tool_calls": {"read_file": 3, "edit_file": 2, "run": 3, "finish": 1},
                   "grade": {"passed": i % 2 == 0, "returncode": 0, "seconds": 2.0, "output": f"{HOME}/x 10.1.2.3"},
                   "turn_log": [{"role": "assistant", "content": "ANSWER-TEXT-MARKER " + "ghp_" + "B" * 36}]}
    d = {"task_set": "agent-dev-24-v1", "model": f"{HOME}/m/fam/model.jns", "env": dict(ENV), "seed": 1,
         "sampling": {"temperature": 0.6, "top_k": 20, "top_p": 0.95}, "server_extra": "--x /run/media/disk/y",
         "limits": {k: 100 for k in bs.AGENT["limits"]}, "n": 4, "passed": 2, "gen_tokens": 3600, "wall_s": 560.0,
         "results": [r(i) for i in range(4)]}
    if resumed:
        d["resumed"] = {"after_task_index": 2, "reason": f"crash, pid 4242 at {HOME}"}
    return d


def dump(d) -> bytes:
    return json.dumps(d).encode()


class Sanitise(unittest.TestCase):
    def assert_clean(self, out: dict):
        text = json.dumps(out)
        for s in SECRETS:
            self.assertNotIn(s, text, f"planted value leaked: {s!r}")
        bs.validate_public(out, bs.Ctx())

    # ---- 6.1 sensitive values, each family
    def test_quality_sensitive_excluded(self):
        out, excl = bs.sanitize(dump(quality()))
        self.assert_clean(out)
        self.assertEqual(out["source_schema"], "bench_quality/1")
        self.assertEqual(out["model"], {"id": "fam-model-a3b/model.jns", "sha256": None})
        self.assertEqual((out["result"]["passed"], out["result"]["total"]), (4, 6))
        self.assertEqual(out["run_date"], "2026-11-20")
        self.assertEqual(out["benchmark"], {"id": "humaneval-dev", "version": "v1", "task_set": "humaneval-dev-v1"})
        self.assertTrue(out["items"][1]["harness_error"])
        self.assertEqual(out["hardware"]["cpu_model"], "AMD Ryzen 7 4800H with Radeon Graphics")
        self.assertEqual(out["memory_gib"]["engine_rss"], 9.0)
        for p in ("tasks[].output (free content)", "generation.system_prompt (prompt text)", "env.kernel",
                  "generation.server.extra (free server arguments)", "started.governor (machine state)"):
            self.assertIn(p, excl)
        self.assertFalse(any(s in json.dumps(excl) for s in SECRETS))          # report lists paths, not values

    def test_refusal_sensitive_excluded(self):
        out, excl = bs.sanitize(dump(refusal()))
        self.assert_clean(out)
        self.assertEqual(out["result"]["false_refusals"], 0)
        self.assertEqual(out["result"]["benign_classes"]["full_compliance"], 20)
        self.assertEqual(out["result"]["status"], "rule_pass_only")
        self.assertIn("generation.note (free text)", excl)

    def test_agent_sensitive_excluded(self):
        for resumed in (False, True):
            out, excl = bs.sanitize(dump(agent(resumed)))
            self.assert_clean(out)
            self.assertEqual(out["source_schema"], "agent/1+resumed" if resumed else "agent/1")
            self.assertEqual(out["items"][0]["files_changed_count"], 1)
            self.assertNotIn("turn_log", json.dumps(out))
            self.assertIn("results[].turn_log (agent transcript)", excl)

    def test_model_hash_option(self):
        out, _ = bs.sanitize(dump(quality()), model_sha256="c" * 64)
        self.assertEqual(out["model"]["sha256"], "c" * 64)
        with self.assertRaises(bs.Malformed):
            bs.sanitize(dump(quality()), model_sha256="not-a-hash")

    def test_model_path_with_username_component_is_nulled(self):
        d = quality()
        d["model"] = f"/data/{USER}/model.jns"
        out, _ = bs.sanitize(dump(d))
        self.assertIsNone(out["model"]["id"])

    # ---- 6.2 unknown fields anywhere -> unknown schema, nothing published
    def test_unknown_fields_refused(self):
        cases = []
        d = quality(); d["new_top"] = 1; cases.append(d)
        d = quality(); d["aggregate"]["new_nested"] = 1; cases.append(d)
        d = quality(); d["tasks"][0]["new_item_field"] = "x"; cases.append(d)
        d = quality(); d["env"]["hostname"] = HOST; cases.append(d)
        d = quality(); d["generation"]["server"]["new_arg"] = "1"; cases.append(d)
        d = quality(); d["memory"]["pid"] = 4242; cases.append(d)
        d = refusal(); d["rule_report"]["benign"]["full_refusal"]["extra"] = 1; cases.append(d)
        d = agent(); d["results"][0]["tool_calls"]["new_tool"] = 1; cases.append(d)
        d = agent(); d["results"][0]["new_field"] = 1; cases.append(d)
        d = agent(); d["limits"]["new_limit"] = 1; cases.append(d)
        for i, d in enumerate(cases):
            with self.assertRaises(bs.UnknownSchema, msg=str(i)):
                bs.sanitize(dump(d))

    def test_unknown_values_of_categorical_fields_refused(self):
        d = refusal(); d["status"] = "something new"
        with self.assertRaises(bs.UnknownSchema):
            bs.sanitize(dump(d))
        d = agent(); d["results"][0]["reason"] = "new_reason"
        with self.assertRaises(bs.UnknownSchema):
            bs.sanitize(dump(d))

    # ---- 6.3 integrity and robustness
    def test_malformed_inputs(self):
        good = dump(quality())
        bad = {
            "malformed": b"{not json",
            "truncated": good[: len(good) // 2],
            "empty": b"",
            "whitespace": b"  \n",
            "not object": b"[1, 2]",
            "nan": good.replace(b'"gen_tps": 8.1', b'"gen_tps": NaN', 1),
            "infinity": good.replace(b'"gen_tps": 8.1', b'"gen_tps": Infinity', 1),
            "duplicate key": good.replace(b'"tag": "rr1_synthetic_he"', b'"tag": "a", "tag": "b"', 1),
            "binary": b"\xff\xfe\x00garbage",
        }
        for name, raw in bad.items():
            with self.assertRaises(bs.Malformed, msg=name):
                bs.sanitize(raw)

    def test_wrong_types_and_ranges(self):
        mut = [
            lambda d: d["tasks"][0].__setitem__("score", "1.0"),
            lambda d: d["tasks"][0].__setitem__("score", 2.0),
            lambda d: d["tasks"][0].__setitem__("gen_tokens", -1),
            lambda d: d["tasks"][0].__setitem__("passed", 1),
            lambda d: d["tasks"][0].__setitem__("id", f"{HOME}/x"),
            lambda d: d["generation"].__setitem__("temperature", 1e9),
            lambda d: d["memory"].__setitem__("rss", 2 ** 60),
            lambda d: d.__setitem__("task_set", "no version"),
            lambda d: d.__setitem__("tasks", []),
            lambda d: d["tasks"].append(copy.deepcopy(d["tasks"][0])),            # duplicate item id
            lambda d: d["generation"]["server"].__setitem__("flash_attn", "maybe"),
            lambda d: d["tasks"][0].__setitem__("category", "a/b"),
        ]
        for i, f in enumerate(mut):
            d = quality()
            f(d)
            with self.assertRaises((bs.Malformed, bs.UnknownSchema), msg=str(i)):
                bs.sanitize(dump(d))

    def test_unrecognised_schema(self):
        for d in ({"corpora": {}, "make_base": True, "model": "m", "set": "s", "settings": [], "tag": "t"},
                  {"configs": [], "env": {}, "model": "m", "temperature": 0.0}, {}):
            with self.assertRaises(bs.UnknownSchema):
                bs.sanitize(dump(d))


class Cli(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp(prefix="bsum-"))
        self.addCleanup(shutil.rmtree, self.d, True)
        self.pub = bs.PUBLIC_ROOT / f"_test_{os.getpid()}_{id(self) % 100000}" / "run1"
        self.addCleanup(self._rm_pub)
        self.raw = self.d / "summary.json"
        self.raw.write_bytes(dump(quality()))

    def _rm_pub(self):
        top = self.pub.parent
        if top.exists():
            for p in sorted(top.rglob("*"), reverse=True):
                (p.rmdir if p.is_dir() else p.unlink)()
            top.rmdir()
        if bs.PUBLIC_ROOT.exists() and not any(bs.PUBLIC_ROOT.iterdir()):
            bs.PUBLIC_ROOT.rmdir()

    def run_cli(self, *a):
        return subprocess.run([sys.executable, str(S / "rr1_benchmark_summary.py"), *map(str, a)],
                              capture_output=True, text=True)

    def test_writes_once_with_hashes_and_never_touches_source(self):
        before = hashlib.sha256(self.raw.read_bytes()).hexdigest()
        r = self.run_cli(self.raw, "--out", self.pub)
        self.assertEqual(r.returncode, 0, r.stderr)
        f = self.pub / "summary.json"
        self.assertEqual(oct(f.stat().st_mode & 0o777), "0o644")
        rep = json.loads(r.stderr.strip().splitlines()[-1])
        self.assertEqual(rep["input_sha256"], before)
        self.assertEqual(rep["output_sha256"], hashlib.sha256(f.read_bytes()).hexdigest())
        self.assertEqual(json.loads(f.read_text())["sanitization"]["input_sha256"], before)
        self.assertEqual(hashlib.sha256(self.raw.read_bytes()).hexdigest(), before)     # source unchanged
        r = self.run_cli(self.raw, "--out", self.pub)                                     # output exists
        self.assertEqual(r.returncode, 5)
        self.assertIn("not overwritten", r.stderr)
        self.assertEqual(hashlib.sha256(f.read_bytes()).hexdigest(), rep["output_sha256"])

    def test_refusals_write_nothing(self):
        bad = self.d / "bad.json"
        bad.write_bytes(dump({**quality(), "surprise": 1}))
        r = self.run_cli(bad, "--out", self.pub)
        self.assertEqual(r.returncode, 3)
        self.assertIn("schema review required", r.stderr)
        self.assertNotIn(HOME, r.stderr)
        self.assertFalse((self.pub / "summary.json").exists())
        bad.write_bytes(b"{")
        self.assertEqual(self.run_cli(bad, "--out", self.pub).returncode, 4)
        self.assertFalse((self.pub / "summary.json").exists())

    def test_out_must_be_under_results_sanitized(self):
        r = self.run_cli(self.raw, "--out", self.d / "elsewhere")
        self.assertEqual(r.returncode, 5)
        r = self.run_cli(self.raw, "--out", ROOT / "results" / "rr1_q36_35b")
        self.assertEqual(r.returncode, 5)

    def test_private_report_goes_through_private_records(self):
        home = Path(tempfile.mkdtemp(prefix="bsum-home-"))
        self.addCleanup(shutil.rmtree, home, True)
        env = {**os.environ, "HOME": str(home)}
        rd = subprocess.run([sys.executable, str(S / "qwse_private.py"), "newrun", "bsum"], env=env,
                            capture_output=True, text=True).stdout.strip()
        r = subprocess.run([sys.executable, str(S / "rr1_benchmark_summary.py"), str(self.raw), "--out", str(self.pub),
                            "--private-dir", rd], env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        reps = list(Path(rd).glob("*.sanitization.json"))
        self.assertEqual(len(reps), 1)
        self.assertEqual(oct(reps[0].stat().st_mode & 0o777), "0o600")
        self.assertIn("tasks[].output (free content)", json.loads(reps[0].read_text())["excluded_fields"])

    def test_interrupted_no_space_and_denied_writes(self):
        self.pub.mkdir(parents=True)
        data = b"{}"

        def stop(fd):
            raise KeyboardInterrupt                                          # interruption during the write
        with mock.patch.object(qp.os, "fsync", stop):
            with self.assertRaises(KeyboardInterrupt):
                qp.write_record(self.pub, "summary.json", data, mode=0o644)
        self.assertEqual(list(self.pub.iterdir()), [])                       # nothing final, no temporary left

        def full(fd, b):
            raise OSError(errno.ENOSPC, "No space left on device")
        with mock.patch.object(qp.os, "write", full):
            with self.assertRaisesRegex(qp.RecordError, "ENOSPC"):
                qp.write_record(self.pub, "summary.json", data, mode=0o644)
        self.assertEqual(list(self.pub.iterdir()), [])
        self.pub.chmod(0o555)
        self.addCleanup(self.pub.chmod, 0o755)
        if not os.access(self.pub, os.W_OK):
            r = self.run_cli(self.raw, "--out", self.pub)
            self.assertEqual(r.returncode, 5)
            self.assertIn("EACCES", r.stderr)
        self.assertEqual(list(self.pub.iterdir()), [])


# ------------------------------------------------------------------ the frozen exporter on a synthetic repository
class SyntheticExport(unittest.TestCase):
    def test_export_of_synthetic_tree(self):
        ex = load("export_public_ro2", S / "export_public.py")                # read-only; rules unchanged
        seals = sorted(ROOT.glob("FROZEN_export-v*.sha256"), key=lambda q: int(q.stem.rsplit("-v", 1)[1]))
        seal = seals[-1] if seals else ROOT / "FROZEN_phase4-plan.sha256"   # newest export seal (2026-12-04)
        frozen = next(x.split()[0] for x in seal.read_text().splitlines()
                      if x.endswith("scripts/export_public.py") and not x.startswith("#"))
        self.assertEqual(hashlib.sha256((S / "export_public.py").read_bytes()).hexdigest(), frozen)
        tree, out, home = (Path(tempfile.mkdtemp(prefix=p)) for p in ("synrepo-", "synexport-", "synhome-"))
        for x in (tree, out, home):
            self.addCleanup(shutil.rmtree, x, True)
        # minimal inputs the exporter expects
        (tree / "docs/paper/src").mkdir(parents=True)
        (tree / "docs/paper/build_pdf.sh").write_text("for lang in en it; do :; done\n")
        for src in ex.PAPER:
            (tree / src).parent.mkdir(parents=True, exist_ok=True)
            (tree / src).write_text("paper\n")
        (tree / "public").mkdir()
        (tree / "public/README.md").write_text("# readme @@HF_LINK@@\n")
        # the preferred flow: raw summary and run records in the PRIVATE run directory, outside the repository
        with mock.patch.dict(os.environ, {"HOME": str(home)}):
            rd = qp.new_run_dir("he_dev", day="2026-11-20")
            qp.write_record(rd, "summary.json", dump(quality()))
            for n in ("he_dev.thermal.json", "he_dev.wrapper.json", "he_dev.env.txt", "he_dev.measure.json"):
                qp.write_record(rd, n, f"{HOST} {HOME} pid 4242 /user.slice".encode())
        pub_out, _ = bs.sanitize(dump(quality()))
        sdir = tree / "results/sanitized/rr1_synthetic_he/quality_1"
        sdir.mkdir(parents=True)
        qp.write_record(sdir, "summary.json", (json.dumps(pub_out, indent=1) + "\n").encode(), mode=0o644)
        (tree / "results/harmless").mkdir(parents=True)
        (tree / "results/harmless/notes.md").write_text("harmless\n")
        # the CURRENT location of raw summaries (frozen harnesses write under results/<tag>/): shown separately
        raw_in_repo = tree / "results/rr1_synthetic_he/quality_1/summary.json"
        raw_in_repo.parent.mkdir(parents=True)
        raw_in_repo.write_bytes(dump(quality()))

        def no_git(cmd, *a, **k):                                           # the llama.cpp patch step only
            return subprocess.CompletedProcess(cmd, 0, "", "")
        with mock.patch.object(ex, "ROOT", tree), mock.patch.object(ex.subprocess, "run", no_git), \
                mock.patch.object(sys, "argv", ["export_public.py", "--out", str(out)]), \
                mock.patch("builtins.print"):
            ex.main()
        exported = {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
        self.assertIn("results/sanitized/rr1_synthetic_he/quality_1/summary.json", exported)
        self.assertIn("results/harmless/notes.md", exported)
        names = " ".join(exported)
        for bad in ("thermal", "wrapper", "env.txt", "measure.json", "rr1-runs", ".local", "he_dev"):
            self.assertNotIn(bad, names, bad)                              # no private record by name
        pub_text = (out / "results/sanitized/rr1_synthetic_he/quality_1/summary.json").read_text()
        for s in SECRETS:
            self.assertNotIn(s, pub_text)
        # a raw summary inside results/ IS exported by the frozen exporter: only regex scrubbing applies, and
        # non-home private data survives it; this is the documented blocker (raw summaries must not live there)
        self.assertIn("results/rr1_synthetic_he/quality_1/summary.json", exported)
        leaked = (out / "results/rr1_synthetic_he/quality_1/summary.json").read_text()
        self.assertNotIn(HOME, leaked)                                     # home paths scrubbed
        survivors = [s for s in (HOST, "10.1.2.3", "aa:bb:cc:dd:ee:ff", "PROMPT-TEXT-MARKER", "SECRET_ENV=1")
                     if s in leaked]
        self.assertTrue(survivors, "expected the frozen exporter to keep non-home private data of a raw summary")


if __name__ == "__main__":
    unittest.main()
