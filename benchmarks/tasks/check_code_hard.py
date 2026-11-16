"""Self-test, contamination and split checks of code-hard-v1 (DEV) and code-hard-heldout-v1. No model involved.
- every exec item: the reference passes its tests in the benchmark sandbox; debug items: the buggy code quoted in
  the prompt fails; multi-file items: the untouched project fails;
- trace items: the reference answer matches the rubric, a wrong answer does not;
- every planned single bug of the debug pool is detected by its tests on its own;
- no prompt shared between DEV and held-out; the two splits use disjoint debug functions;
- no 13-word window shared with any other benchmark or calibration text.
  python benchmarks/tasks/check_code_hard.py
"""
import gzip
import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "benchmarks/harness"))
from bench_quality import extract_code, score_exec, score_rubric  # noqa: E402


def load(name):
    s = importlib.util.spec_from_file_location(name, ROOT / f"benchmarks/tasks/{name}.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def words(t, n=13):
    w = re.findall(r"\w+", t.lower())
    return {" ".join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}


def main() -> int:
    gen = load("code_hard_gen")
    bad = []
    for name, lines, tests, muts in gen.DEBUG_POOL:
        assert gen._run_tests("\n".join(lines) + "\n", tests) is None, name
        for k, alts in muts.items():
            b = list(lines)
            b[k] = alts[0]
            if gen._run_tests("\n".join(b) + "\n", tests) is None:
                bad.append(f"{name}: single bug at line {k + 1} not detected")
    splits = {"dev": load("code_hard").TASKS, "heldout": load("code_hard_heldout").TASKS}
    for split, items in splits.items():
        for t in items:
            if t["kind"] == "rubric":
                ok = score_rubric(t, f"...\nANSWER: {t['answer']}")["passed"] and \
                     not score_rubric(t, f"ANSWER: {[x + 1 for x in t['answer']]}")["passed"]
            else:
                ok = score_exec(t, t["reference"])["passed"]
                neg = {} if t.get("multi_file") else extract_code(t["prompt"], "python") if t["category"] == "bugfix" else None
                if neg is not None:
                    ok &= not score_exec(t, neg)["passed"]
            if not ok:
                bad.append(f"{split}: {t['id']} failed its self-test")
    shared = {t["prompt"] for t in splits["dev"]} & {t["prompt"] for t in splits["heldout"]}
    fdev = {t["function"] for t in splits["dev"] if "function" in t}
    fhel = {t["function"] for t in splits["heldout"] if "function" in t}
    if shared:
        bad.append(f"{len(shared)} prompts shared between DEV and held-out")
    if fdev & fhel:
        bad.append(f"debug functions shared: {fdev & fhel}")
    refs = {}
    for p in sorted((ROOT / "benchmarks/tasks").glob("*.py")):
        if not p.name.startswith(("code_hard", "check_code_hard")):
            refs[p.name] = p.read_text(errors="ignore")
    for p in sorted((ROOT / "benchmarks/agent").glob("tasks_*.py")):
        refs[p.name] = p.read_text(errors="ignore")
    refs["HumanEval"] = gzip.open(ROOT / "benchmarks/external/HumanEval.jsonl.gz", "rt").read()
    for p in sorted((ROOT / "phase4/corpora/calib-v1").glob("*.txt")):
        refs["calib:" + p.name] = p.read_text(errors="ignore")
    rw = {k: words(v) for k, v in refs.items()}
    hits = []
    for split, items in splits.items():
        for t in items:
            texts = [t["prompt"]] + [v for v in t.get("files", {}).values()]
            for w in set().union(*(words(x) for x in texts)):
                hits += [(t["id"], w, k) for k, ws in rw.items() if w in ws]
    print(f"items dev {len(splits['dev'])}, held-out {len(splits['heldout'])}; debug functions dev {sorted(fdev)}, "
          f"held-out {sorted(fhel)}; 13-word windows shared with {len(refs)} texts: {len(hits)} {hits[:4]}")
    for b in bad:
        print("PROBLEM:", b)
    return 1 if bad or hits else 0


if __name__ == "__main__":
    raise SystemExit(main())
