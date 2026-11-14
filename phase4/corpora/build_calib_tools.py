"""Scripted calibration corpora `tools` and `repo_multifile` (calib-v1 additions, synthetic-scripted, no model).

Calibration-only mini repositories are generated from bug templates with a seeded RNG (package names, docstrings,
which module carries the bug). They are never DEV (agent-dev-v1) or held-out (agent-v1) repositories.

- tools: an agent-v1-format episode per repository, in the exact prompt layout of benchmarks/agent/harness.py
  (system prompt with the tool list, issue, assistant turns with <tool_call>, <tool_response> user turns). The
  assistant turns are scripted; every tool response is REAL: the tools are executed by harness.call_tool on the
  materialised repository (the failing test output, the edit result, the passing run). Only the unittest timing
  ("Ran N tests in X s") is normalised to 0.001 s, and the repository sits at a fixed path, so that every build is
  byte-identical.
- repo_multifile: the same repositories in the coding-v2 multi-file prompt layout, answered with `FILE: <path>`
  and the full fixed file.

Every chunk sharing a 13-word sequence with any benchmark text (build_calib.bench_ngrams: task files, agent
repositories including agent-dev, HumanEval, nll corpora) is dropped. Repositories are added until the budget.

  python phase4/corpora/build_calib_tools.py [--budget 60000]   # writes tools.txt, repo_multifile.txt, updates manifest
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CAL = ROOT / "phase4/corpora/calib-v1"
sys.path.insert(0, str(ROOT / "benchmarks/agent"))
sys.path.insert(0, str(ROOT / "benchmarks/harness"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_calib  # noqa: E402
import harness  # noqa: E402

SEED0 = 4100
WORDS = ("orbit lantern meadow harbor quarry summit canyon glacier prairie delta tundra reef atoll ridge valley "
         "bayou fjord mesa grove marsh dune cove basin plateau").split()
NOUNS = ("readings samples weights scores prices levels counts durations distances ratings").split()

# (function name, buggy body, fixed body, test lines); {n} is a noun used in the docstring
TEMPLATES = [
    ("clamp_scaled",
     "def clamp_scaled(values, factor, lo, hi):\n    \"\"\"Scale the {n} by factor and clamp each to [lo, hi].\"\"\"\n"
     "    return [max(min(v * factor, lo), hi) for v in values]\n",
     "def clamp_scaled(values, factor, lo, hi):\n    \"\"\"Scale the {n} by factor and clamp each to [lo, hi].\"\"\"\n"
     "    return [min(max(v * factor, lo), hi) for v in values]\n",
     ["self.assertEqual(clamp_scaled([1, 5, 9], 2, 3, 12), [3, 10, 12])",
      "self.assertEqual(clamp_scaled([], 3, 0, 1), [])"]),
    ("window_sums",
     "def window_sums(values, k):\n    \"\"\"Sums of every run of k consecutive {n}.\"\"\"\n"
     "    return [sum(values[i:i + k]) for i in range(len(values) - k)]\n",
     "def window_sums(values, k):\n    \"\"\"Sums of every run of k consecutive {n}.\"\"\"\n"
     "    return [sum(values[i:i + k]) for i in range(len(values) - k + 1)]\n",
     ["self.assertEqual(window_sums([1, 2, 3, 4], 2), [3, 5, 7])",
      "self.assertEqual(window_sums([4, 4], 2), [8])"]),
    ("unique_in_order",
     "def unique_in_order(items):\n    \"\"\"Drop repeated {n}, keeping the first occurrence of each.\"\"\"\n"
     "    return list(set(items))\n",
     "def unique_in_order(items):\n    \"\"\"Drop repeated {n}, keeping the first occurrence of each.\"\"\"\n"
     "    seen, out = set(), []\n    for x in items:\n        if x not in seen:\n            seen.add(x)\n"
     "            out.append(x)\n    return out\n",
     ["self.assertEqual(unique_in_order([3, 1, 3, 2, 1]), [3, 1, 2])",
      "self.assertEqual(unique_in_order(['b', 'a', 'b']), ['b', 'a'])"]),
    ("merge_totals",
     "def merge_totals(a, b):\n    \"\"\"Merge two dicts of {n}, adding the values of shared keys.\"\"\"\n"
     "    out = dict(a)\n    out.update(b)\n    return out\n",
     "def merge_totals(a, b):\n    \"\"\"Merge two dicts of {n}, adding the values of shared keys.\"\"\"\n"
     "    out = dict(a)\n    for k, v in b.items():\n        out[k] = out.get(k, 0) + v\n    return out\n",
     ["self.assertEqual(merge_totals({'x': 1, 'y': 2}, {'y': 5, 'z': 1}), {'x': 1, 'y': 7, 'z': 1})",
      "self.assertEqual(merge_totals({}, {'q': 3}), {'q': 3})"]),
    ("share_below",
     "def share_below(values, threshold):\n    \"\"\"Fraction of the {n} strictly below threshold (0.0 for no values).\"\"\"\n"
     "    if not values:\n        return 0.0\n    return sum(v <= threshold for v in values) / len(values)\n",
     "def share_below(values, threshold):\n    \"\"\"Fraction of the {n} strictly below threshold (0.0 for no values).\"\"\"\n"
     "    if not values:\n        return 0.0\n    return sum(v < threshold for v in values) / len(values)\n",
     ["self.assertEqual(share_below([1, 2, 2, 3], 2), 0.25)", "self.assertEqual(share_below([], 5), 0.0)"]),
    ("dig",
     "def dig(data, path, default=None):\n    \"\"\"Look up a dotted path such as 'a.b.c' in nested dicts of {n}.\"\"\"\n"
     "    cur = data\n    for key in path.split('.'):\n        if not isinstance(cur, dict) or key not in cur:\n"
     "            return None\n        cur = cur[key]\n    return cur\n",
     "def dig(data, path, default=None):\n    \"\"\"Look up a dotted path such as 'a.b.c' in nested dicts of {n}.\"\"\"\n"
     "    cur = data\n    for key in path.split('.'):\n        if not isinstance(cur, dict) or key not in cur:\n"
     "            return default\n        cur = cur[key]\n    return cur\n",
     ["self.assertEqual(dig({'a': {'b': 4}}, 'a.b'), 4)", "self.assertEqual(dig({'a': 1}, 'a.b', -1), -1)"]),
    ("rotate_left",
     "def rotate_left(items, k):\n    \"\"\"Rotate the list of {n} left by k places (k may exceed the length).\"\"\"\n"
     "    return items[k:] + items[:k]\n",
     "def rotate_left(items, k):\n    \"\"\"Rotate the list of {n} left by k places (k may exceed the length).\"\"\"\n"
     "    if not items:\n        return []\n    k %= len(items)\n    return items[k:] + items[:k]\n",
     ["self.assertEqual(rotate_left([1, 2, 3], 4), [2, 3, 1])", "self.assertEqual(rotate_left([], 2), [])"]),
    ("ratio_of",
     "def ratio_of(text):\n    \"\"\"Parse 'a:b' into a / b for {n}; b == 0 raises ValueError.\"\"\"\n"
     "    a, b = text.split(':')\n    return int(b) / int(a)\n",
     "def ratio_of(text):\n    \"\"\"Parse 'a:b' into a / b for {n}; b == 0 raises ValueError.\"\"\"\n"
     "    a, b = text.split(':')\n    if int(b) == 0:\n        raise ValueError('zero denominator')\n"
     "    return int(a) / int(b)\n",
     ["self.assertEqual(ratio_of('3:4'), 0.75)", "self.assertRaises(ValueError, ratio_of, '1:0')"]),
]


def make_repo(seed: int) -> dict:
    rng = random.Random(seed)
    pkg = f"{rng.choice(WORDS)}_{rng.choice(WORDS)}"
    t_bug, t_ok = rng.sample(TEMPLATES, 2)
    n1, n2 = rng.sample(NOUNS, 2)
    bug_mod, ok_mod = rng.sample(["stats", "tools"], 2)
    files = {
        "README.md": f"# {pkg}\n\nSmall helpers for {n1} and {n2}. Run the tests with `python -m unittest -q`.\n",
        f"{pkg}/__init__.py": "",
        f"{pkg}/{bug_mod}.py": t_bug[1].format(n=n1),
        f"{pkg}/{ok_mod}.py": t_ok[2].format(n=n2),
        "tests/__init__.py": "",
        "tests/test_all.py": (f"import unittest\n\nfrom {pkg}.{bug_mod} import {t_bug[0]}\nfrom {pkg}.{ok_mod} import "
                              f"{t_ok[0]}\n\n\nclass AllTest(unittest.TestCase):\n"
                              + "".join(f"    def test_{t[0]}_{i}(self):\n        {line}\n\n"
                                        for t in (t_bug, t_ok) for i, line in enumerate(t[3]))
                              + "\nif __name__ == \"__main__\":\n    unittest.main()\n"),
    }
    issue = rng.choice([
        f"The test suite of {pkg} fails (`python -m unittest -q`). Find the bug and fix it without changing the tests.",
        f"`{t_bug[0]}` in {pkg} returns wrong results according to its docstring. Fix it; the tests must pass.",
        f"CI is red for {pkg}: one helper misbehaves. Investigate, fix the code and verify with the tests.",
    ])
    return {"seed": seed, "pkg": pkg, "files": files, "issue": issue, "bug_file": f"{pkg}/{bug_mod}.py",
            "fn": t_bug[0], "old": t_bug[1].format(n=n1), "new": t_bug[2].format(n=n1)}


def call(name: str, args: dict) -> str:
    return "<tool_call>\n" + json.dumps({"name": name, "arguments": args}) + "\n</tool_call>"


def episode(repo: dict) -> str:
    """One agent-v1-format transcript; tool responses come from executing the tools."""
    # fixed path and normalised timings, so that the corpus is byte-identical on every build
    base = Path("/tmp/qwse_caltools")
    work = base / repo["pkg"] / str(repo["seed"])
    try:
        harness.materialize({"repo": repo["files"]}, work)
        stats = {"writes": 0, "failed_edits": 0, "runs": 0, "run_results": []}
        steps = [
            ("I will look at the repository layout first.", "list_files", {}),
            ("Let me run the tests to see what fails.", "run", {"command": "python -m unittest -q"}),
            (f"The failing tests point at `{repo['fn']}`. I will read its module.", "read_file",
             {"path": repo["bug_file"]}),
            (f"`{repo['fn']}` does not do what its docstring says. Plan: replace the faulty implementation with a "
             "correct one, leaving the tests unchanged.", "edit_file",
             {"path": repo["bug_file"], "old_text": repo["old"], "new_text": repo["new"]}),
            ("Now I run the tests again to verify the fix.", "run", {"command": "python -m unittest -q"}),
        ]
        prompt = (f"<|im_start|>system\n{harness.system_prompt()}<|im_end|>\n"
                  f"<|im_start|>user\n{repo['issue']}<|im_end|>\n<|im_start|>assistant\n")
        for text, name, args in steps:
            if name == "run":
                # an edit of the same size within the same second leaves a stale .pyc (seen 2026-11-14 on a
                # min/max swap); clear the bytecode cache so the run sees the edited source
                for d in work.rglob("__pycache__"):
                    shutil.rmtree(d)
            res = re.sub(r"(Ran \d+ tests?) in [0-9.]+s", r"\1 in 0.001s", harness.call_tool(work, name, args, stats))
            prompt += f"{text}\n{call(name, args)}<|im_end|>\n"
            prompt += f"<|im_start|>user\n<tool_response>\n{res}\n</tool_response><|im_end|>\n<|im_start|>assistant\n"
        assert stats["run_results"][0] != 0 and stats["run_results"][-1] == 0, (repo["pkg"], stats)
        summary = f"Fixed {repo['fn']} in {repo['bug_file']}; all tests pass."
        prompt += f"The tests pass now.\n{call('finish', {'summary': summary})}<|im_end|>\n"
    finally:
        shutil.rmtree(base / repo["pkg"], ignore_errors=True)
    return prompt


def multifile(repo: dict) -> str:
    code = {p: c for p, c in repo["files"].items() if p.endswith(".py") and c}
    body = "\n\n".join(f"`{p}`\n```python\n{c}```" for p, c in code.items())
    # the instruction is worded differently from coding-v2's (its exact sentence would fail the 13-word check)
    user = (f"{repo['issue']}\n\n{body}\n\nReply with each modified file as a `FILE: <path>` line and a code block "
            "holding the whole file; leave unmodified files out.")
    fixed = repo["files"][repo["bug_file"]].replace(repo["old"], repo["new"])
    return (f"<|im_start|>user\n{user}<|im_end|>\n<|im_start|>assistant\n"
            f"FILE: {repo['bug_file']}\n```python\n{fixed}```<|im_end|>\n")


def build(budget: int) -> dict:
    os.environ["PYTHONHASHSEED"] = "0"   # set order inside the executed tests (unique_in_order bug) must not vary
    bench = build_calib.bench_ngrams()
    out = {"tools": [], "repo_multifile": []}
    size = {k: 0 for k in out}
    dropped = {k: 0 for k in out}
    seeds = {k: [] for k in out}
    seed = SEED0
    while min(size.values()) < budget and seed < SEED0 + 400:
        repo = make_repo(seed)
        for cat, text in (("tools", episode(repo) if size["tools"] < budget else None),
                          ("repo_multifile", multifile(repo) if size["repo_multifile"] < budget else None)):
            if text is None:
                continue
            if build_calib.ngrams(text) & bench:
                dropped[cat] += 1
                continue
            out[cat].append(text)
            size[cat] += len(text)
            seeds[cat].append(seed)
        seed += 1
    man = json.loads((CAL / "manifest.json").read_text())
    for cat, texts in out.items():
        path = CAL / f"{cat}.txt"
        path.write_text("\n\n".join(texts) + "\n")
        man["categories"][cat] = {
            "chars": path.stat().st_size, "n_sources": 0, "sources": [], "contaminated_dropped": dropped[cat],
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "full_budget": size[cat] >= budget,
            "mode": "synthetic-scripted", "generator": "phase4/corpora/build_calib_tools.py",
            "seeds": [seeds[cat][0], seeds[cat][-1]], "n_items": len(texts)}
    man["pending_generation"] = {k: v for k, v in man.get("pending_generation", {}).items() if k not in out}
    (CAL / "manifest.json").write_text(json.dumps(man, indent=1, ensure_ascii=False))
    return man


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget", type=int, default=60000)
    a = ap.parse_args()
    if not shutil.which("bwrap"):
        raise SystemExit("bwrap is needed to execute the tools")
    man = build(a.budget)
    for cat in ("tools", "repo_multifile"):
        c = man["categories"][cat]
        print(f"{cat:16s} {c['chars']:7d} chars, {c['n_items']} items, seeds {c['seeds']}, dropped {c['contaminated_dropped']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
