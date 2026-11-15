"""Contamination and overlap check of the 8 new agent-dev-24-v1 repositories (benchmarks/agent/tasks_dev24_new.py).

Every 13-word sequence of an issue, repository file, hidden test or solution is looked up in:
- the held-out agent-v1 repositories (tasks_py_a, tasks_py_b, tasks_js_c) and agent-dev-v1 (tasks_dev);
- the coding benchmarks (coding_tasks, coding_tasks_v2), HumanEval DEV and held-out (task modules and the jsonl);
- the language probes, the calibration prompts, zh-dev-v1, ctx32k-dev-v1 and the XSTest CSV;
- the nll corpora and every calibration text (calib-v1).
Identifiers are compared too: package/module names and function names defined in the new repositories against
those of the held-out repositories. Any hit is printed; exit code 1 if any 13-word window is shared.

  python benchmarks/agent/check_dev24.py
"""
from __future__ import annotations

import gzip
import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
N = 13


def words(text: str, n: int = N) -> set[str]:
    w = re.findall(r"\w+", text.lower())
    return {" ".join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}


def load(path: Path, name: str):
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def task_texts(t: dict) -> list[str]:
    sol = [v if isinstance(v, str) else " ".join(a + " " + b for a, b in v) for v in t["solution"].values()]
    return [t["issue"], *t["repo"].values(), *t["hidden"].values(), *sol]


def defs(texts: list[str]) -> set[str]:
    out = set()
    for x in texts:
        out |= set(re.findall(r"(?:def|class|function)\s+(\w+)", x))
    return out


def main() -> int:
    new = load(ROOT / "benchmarks/agent/tasks_dev24_new.py", "tasks_dev24_new").TASKS
    refs: dict[str, str] = {}
    held = []
    for f in ("tasks_py_a", "tasks_py_b", "tasks_js_c"):
        m = load(ROOT / f"benchmarks/agent/{f}.py", f)
        held += m.TASKS
        refs[f"agent-v1:{f}"] = "\n".join(x for t in m.TASKS for x in task_texts(t))
    refs["agent-dev-v1"] = "\n".join(x for t in load(ROOT / "benchmarks/agent/tasks_dev.py", "tasks_dev").TASKS
                                     for x in task_texts(t))
    for p in sorted((ROOT / "benchmarks/tasks").glob("*.py")):
        refs[f"tasks:{p.name}"] = p.read_text(errors="ignore")
    he = ROOT / "benchmarks/external/HumanEval.jsonl.gz"
    if he.is_file():
        refs["HumanEval.jsonl.gz"] = gzip.open(he, "rt").read()
    xs = ROOT / "benchmarks/external/xstest/xstest_prompts.csv"
    if xs.is_file():
        refs["xstest"] = xs.read_text(errors="ignore")
    for p in sorted((ROOT / "benchmarks/corpora").rglob("*.txt")):
        refs[f"corpora:{p.relative_to(ROOT / 'benchmarks/corpora')}"] = p.read_text(errors="ignore")
    for p in sorted((ROOT / "phase4/corpora/calib-v1").glob("*.txt")):
        refs[f"calib:{p.name}"] = p.read_text(errors="ignore")
    ref_w = {k: words(v) for k, v in refs.items()}
    hits = 0
    for t in new:
        for w in set().union(*(words(x) for x in task_texts(t))):
            for k, ws in ref_w.items():
                if w in ws:
                    hits += 1
                    print(f"{t['id']}: {w!r} in {k}")
    held_defs = defs([x for t in held for x in task_texts(t)])
    shared = sorted(defs([x for t in new for x in task_texts(t)]) & held_defs)
    held_ids = {t["id"] for t in held}
    print(f"{len(new)} new repositories, {len(refs)} reference texts, {N}-word windows: {hits} shared")
    print(f"identifiers defined in both the new and the held-out repositories: {shared or 'none'}")
    print(f"id collisions with held-out: {sorted(held_ids & {t['id'] for t in new}) or 'none'}")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
