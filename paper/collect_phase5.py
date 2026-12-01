"""Collect the Phase 5/6 rows into docs/paper/data/phase5.json for make_figures.py.

  python3 docs/paper/collect_phase5.py

Speed: the last janas-bench "result:" line of each run label in ~/.local/state/qwse/rr1-runs (full 5-round rows and
2-round screens are kept apart). Selection: the routing mass lost per corpus from the part A selection log. Labels and
kinds are fixed here; nothing is selected by score; a label without a run is left out.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = Path.home() / ".local/state/qwse/rr1-runs"
P5 = Path("$QWSE_DATA/phase5")
SPEED = [  # (run label, suite, figure label, kind)
    ("base_noboost", "speed_30720", "Base", "base"),
    ("sweabl050", "speed_30720", "E18", "variant"),
    ("p5r0125", "speed_30720_r2", "E18 − 12.5 % experts", "variant"),
    ("p5r025", "speed_30720", "E18 − 25 % experts", "variant"),
    ("basemtp", "speed_30720_r2", "Base + MTP block", "base"),
    ("e18mtp", "speed_30720_r2", "E18 + MTP block", "variant"),
    ("r0125mtp", "speed_30720_r2", "E18 − 12.5 % + MTP", "variant"),
    ("r025mtp", "speed_30720_r2", "E18 − 25 % + MTP", "variant"),
    ("p5blang", "speed_30720_r2", "language-pruned", "variant"),
    ("p6m1", "speed_30720_r2", "mixed precision M1", "variant"),
    ("p6m2", "speed_30720_r2", "mixed precision M2", "variant"),
]


def speed(label: str, suite: str):
    runs = sorted(RUNS.glob(f"*_t1_{label}_{suite}_qthr-*"))
    for r in reversed(runs):
        for f in sorted(r.glob("janas-bench-*.txt")):
            txt = f.read_text()
            m = re.findall(r"^result:\s+prefill ([\d.]+) tok/s, decode ([\d.]+) tok/s(?:, with MTP ([\d.]+) tok/s greedy)?", txt, re.M)
            if m and "drafts from the conversation" in txt and label.endswith("mtp"):
                continue                      # an MTP label measured without its block (D1's first runs)
            if m:
                return {"prefill": float(m[-1][0]), "decode": float(m[-1][1]),
                        "mtp_greedy": float(m[-1][2]) if m[-1][2] else None,
                        "rounds": 2 if suite.endswith("_r2") else 5, "source": str(r.name)}
    return None


def main() -> None:
    out = {"speed": [], "lost": {}}
    for lab, suite, name, kind in SPEED:
        s = speed(lab, suite)
        if s:
            out["speed"].append({"label": name, "kind": kind, **s})
    sel = P5 / "select.log"
    if sel.is_file():
        for line in sel.read_text().splitlines():
            d = json.loads(line)
            out["lost"][f"r = {d['ratio']:g}"] = d["mean_lost_share"]
    dst = ROOT / "docs/paper/data/phase5.json"
    dst.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(f"wrote {dst}: {len(out['speed'])} speed rows, {len(out['lost'])} selections")


if __name__ == "__main__":
    main()
