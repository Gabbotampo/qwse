"""Probe P1 (2026-11-28, diagnostic only, never used for selection or as a Phase 4 result).

Question: on the code-hard families that no measured model solves without thinking (A spec, B format, D trace),
does the base solve them when it may think? Fresh items from benchmarks/tasks/code_hard_gen.py with a probe seed,
disjoint from code-hard-v1 DEV (public seed) and from the sealed held-out; families A, B, D only (C would reuse the
DEV debug pool). 4 items per family.
"""
import importlib.util
import random
from pathlib import Path

_p = Path(__file__).resolve().parents[3] / "benchmarks/tasks/code_hard_gen.py"
_s = importlib.util.spec_from_file_location("code_hard_gen", _p)
_g = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_g)

TASK_SET_VERSION = "code-probe-p1-20261128"
SEED = "qwse-probe-p1-20261128"
TASKS = []
for fam, make in (("A", lambda rng, k: _g.family_a(rng)), ("B", lambda rng, k: _g.family_b(rng)),
                  ("D", lambda rng, k: _g.family_d(rng, k))):
    rng = random.Random(f"{SEED}-{fam}")
    seen = set()
    k = 0
    while k < 4:
        it = make(rng, k)
        if it["prompt"] in seen:
            continue
        seen.add(it["prompt"])
        it.setdefault("kind", "exec")
        it.update({"id": f"p1_{fam}{k}", "lang": "python", "family": fam})
        TASKS.append(it)
        k += 1
