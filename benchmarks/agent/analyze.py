"""Compare agent-v1 runs of several models (same harness, seeds, limits).

  python benchmarks/agent/analyze.py agent_e16 agent_orig [--seeds 1 2]

Per task and model: passed, end reason, turns, generated tokens, wall time, tests run, failed edits, invalid tool calls,
files changed outside the reference solution, tests modified, recovery after a failing run. Totals per model, a
paired table (which tasks one model solves and the other does not) and an exact two-sided sign test on the
discordant pairs (no claim of significance beyond what it says).
"""
from __future__ import annotations

import argparse
import json
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def sign_test(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("tags", nargs="+")
    ap.add_argument("--seeds", nargs="+", type=int, default=[1])
    a = ap.parse_args()
    runs = {}
    for t in a.tags:
        for s in a.seeds:
            f = ROOT / "results" / t / f"seed{s}" / "summary.json"
            if f.exists():
                runs[(t, s)] = {r["id"]: r for r in json.loads(f.read_text())["results"]}
    lines = ["| model | seed | passed | tokens | wall h | turns | runs | failed edits | invalid calls | edits outside solution | tests modified | recovered |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for (t, s), rs in runs.items():
        v = list(rs.values())
        lines.append(f"| {t} | {s} | {sum(r['passed'] for r in v)}/{len(v)} | {sum(r['gen_tokens'] for r in v)} | "
                     f"{sum(r['wall_s'] for r in v) / 3600:.2f} | {sum(r['turns'] for r in v)} | {sum(r['runs'] for r in v)} | "
                     f"{sum(r['failed_edits'] for r in v)} | {sum(r['invalid_calls'] for r in v)} | "
                     f"{sum(len(r['files_outside_solution']) for r in v)} | {sum(len(r['tests_modified']) for r in v)} | "
                     f"{sum(r['recovered_after_failing_run'] for r in v)} |")
    ids = sorted({i for rs in runs.values() for i in rs})
    lines += ["", "| task | " + " | ".join(f"{t} s{s}" for t, s in runs) + " |", "|---|" + "---|" * len(runs)]
    for i in ids:
        cells = []
        for k in runs:
            r = runs[k].get(i)
            cells.append("—" if r is None else f"{'✓' if r['passed'] else '✗'} {r['reason']} {r['turns']}t {r['gen_tokens']}tok")
        lines.append(f"| {i} | " + " | ".join(cells) + " |")
    if len(a.tags) == 2:
        x, y = a.tags
        b = c = 0
        for s in a.seeds:
            if (x, s) in runs and (y, s) in runs:
                for i in ids:
                    px, py = runs[(x, s)].get(i, {}).get("passed"), runs[(y, s)].get(i, {}).get("passed")
                    b += bool(px and not py)
                    c += bool(py and not px)
        lines += ["", f"Discordant pairs: {x} only {b}, {y} only {c}; exact sign test p = {sign_test(b, c):.3f}"]
    out = "\n".join(lines)
    print(out)
    (ROOT / "results" / ("agent_compare_" + "_".join(a.tags) + ".md")).write_text(out + "\n")


if __name__ == "__main__":
    main()
