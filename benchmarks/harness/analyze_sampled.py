"""Compare multi-sample exec pass rates of two models (bench_quality --temperature T --seed S runs).

  python benchmarks/harness/analyze_sampled.py baseline_sampled e5b_remove_dead_thr0.1_sampled
Prints per-task pass counts, totals, and an exact two-sided test on the per-task paired differences
(sign test over tasks) plus a pooled Fisher exact test over all attempts.
"""

from __future__ import annotations

import json
import sys
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def collect(tag: str) -> dict[str, list[bool]]:
    out: dict[str, list[bool]] = {}
    for f in sorted((ROOT / "results" / tag).glob("quality_*_t*_s*/summary.json")):
        if (f.parent / "summary_rescored.json").exists():   # prefer re-scored results (environment fixes)
            f = f.parent / "summary_rescored.json"
        for t in json.loads(f.read_text())["tasks"]:
            out.setdefault(t["id"], []).append(bool(t["passed"]))
    return out


def fisher_two_sided(a: int, b: int, c: int, d: int) -> float:
    """2x2 table [[a, b], [c, d]] -> two-sided Fisher exact p-value."""
    n1, n2, k = a + b, c + d, a + c
    def p(x):
        return comb(n1, x) * comb(n2, k - x) / comb(n1 + n2, k)
    p0 = p(a)
    return min(1.0, sum(p(x) for x in range(max(0, k - n2), min(k, n1) + 1) if p(x) <= p0 * (1 + 1e-9)))


def sign_test(wins: int, losses: int) -> float:
    n = wins + losses
    if n == 0:
        return 1.0
    k = min(wins, losses)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


def main(tag_a: str, tag_b: str) -> None:
    A, B = collect(tag_a), collect(tag_b)
    tasks = sorted(set(A) & set(B))
    tot = {"a_pass": 0, "a_n": 0, "b_pass": 0, "b_n": 0}
    wins = losses = 0
    print(f"{'task':26s} {tag_a[:14]:>14s} {tag_b[:14]:>14s}")
    for t in tasks:
        pa, pb = sum(A[t]), sum(B[t])
        print(f"{t:26s} {pa:>3d}/{len(A[t]):<10d} {pb:>3d}/{len(B[t]):<10d}")
        tot["a_pass"] += pa; tot["a_n"] += len(A[t]); tot["b_pass"] += pb; tot["b_n"] += len(B[t])
        ra, rb = pa / len(A[t]), pb / len(B[t])
        wins += rb > ra
        losses += rb < ra
    res = {**tot, "a_rate": tot["a_pass"] / max(1, tot["a_n"]), "b_rate": tot["b_pass"] / max(1, tot["b_n"]),
           "tasks_b_better": wins, "tasks_b_worse": losses, "sign_test_p": sign_test(wins, losses),
           "fisher_pooled_p": fisher_two_sided(tot["a_pass"], tot["a_n"] - tot["a_pass"], tot["b_pass"], tot["b_n"] - tot["b_pass"])}
    print(json.dumps(res, indent=1))
    out = ROOT / "results" / tag_b / f"sampled_vs_{tag_a}.json"
    out.write_text(json.dumps({"per_task": {t: {"a": A[t], "b": B[t]} for t in tasks}, **res}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
