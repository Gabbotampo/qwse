"""Held-out composite of the 30 % goal (user, 2026-11-14): solved tasks on
  coding-v1 thinking (seeds 1-2, /32) + coding-v2 exec (greedy + sampled seeds 1-2, /96) + agent-v1 (seeds 1-2, /24).
The original scores 77; the goal is at least 1.3 x the original = 100.1, i.e. >= 101 (frozen 2026-11-14).

  python analysis/composite_score.py            # every model that has results
  python analysis/composite_score.py --json     # machine-readable
"""
from __future__ import annotations

import argparse
import math
import glob
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "results"

# model -> (v1 thinking tag, v2 greedy tag, v2 sampled tag, agent tag)
MODELS = {
    "original": ("baseline_think8k", "v2_orig", "v2_orig_sampled", "agent_orig"),
    "E16 (Nemotron 0.15)": ("e16_think8k_lam0.15", "v2_e16_lam0.15", "v2_e16_lam0.15_sampled", "agent_e16"),
    "E17 (DeepSeek 0.15)": ("e17_lam0.15_think8k", "v2_e17_lam0.15", "v2_e17_lam0.15_sampled", "agent_e17_lam0.15"),
    "Qwen3.5-9B abliterated": ("q35_9b_abl_think8k", "v2_q35_9b_abl", "v2_q35_9b_abl_sampled", "agent_q35_9b_abl"),
    "Qwen3.6-35B-A3B abliterated": ("q36_35b_abl_think8k", "v2_q36_35b_abl", "v2_q36_35b_abl_sampled", "agent_q36_35b_abl"),
}


def exec_passed(f: str) -> tuple[int, int]:
    t = [x for x in json.load(open(f))["tasks"] if x["kind"] == "exec"]
    return sum(x["passed"] for x in t), len(t)


def runs(tag: str, pattern: str) -> list[str]:
    return sorted(glob.glob(str(R / tag / pattern / "summary.json")))


def score(think: str, v2: str, v2s: str, agent: str) -> dict:
    out = {}
    v1 = [exec_passed(f) for s in (1, 2) for f in runs(think, f"*_think_t0.6_s{s}")[:1]]
    out["v1_thinking"] = (sum(p for p, _ in v1), 32, len(v1) == 2)
    g = [exec_passed(f) for f in runs(v2, "quality_*")[:1]]
    sm = [exec_passed(f) for s in (1, 2) for f in runs(v2s, f"*_t0.6_s{s}")[:1]]
    out["v2"] = (sum(p for p, _ in g + sm), 96, len(g) == 1 and len(sm) == 2)
    a = []
    for s in (1, 2):
        f = R / agent / f"seed{s}" / "summary.json"
        if f.is_file():
            d = json.load(open(f))
            a.append((d.get("passed", 0), d.get("n", 0)))
    out["agent"] = (sum(p for p, _ in a), 24, len(a) == 2 and all(n == 12 for _, n in a))
    out["total"] = sum(v[0] for v in out.values() if isinstance(v, tuple))
    out["complete"] = all(v[2] for k, v in out.items() if isinstance(v, tuple))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    res = {m: score(*tags) for m, tags in MODELS.items()}
    res = {m: r for m, r in res.items() if r["total"] or r["complete"]}
    base = res.get("original", {}).get("total") or 0
    if a.json:
        print(json.dumps(res, indent=1))
        return
    print("| model | v1 thinking /32 | coding-v2 /96 | agent-v1 /24 | composite /152 | vs original | complete |")
    print("|---|---:|---:|---:|---:|---:|---|")
    for m, r in res.items():
        rel = f"{100 * (r['total'] / base - 1):+.0f} %" if base else "-"
        print(f"| {m} | {r['v1_thinking'][0]} | {r['v2'][0]} | {r['agent'][0]} | {r['total']} | {rel} | "
              f"{'yes' if r['complete'] else 'partial'} |")
    if base:
        print(f"\nGoal (+30 %): composite >= {math.ceil(1.3 * base - 1e-9)} (1.3 x {base} = {1.3 * base:.1f}; integer scores)")


if __name__ == "__main__":
    main()
