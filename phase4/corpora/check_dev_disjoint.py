"""Disjointness check between the Phase 4 DEV sets and the calibration texts (calib-v1).

Chinese DEV set (benchmarks/tasks/zh_dev.py):

Word n-grams do not work for Chinese (no spaces), so the check uses character windows, whitespace removed: every
12-character window that contains a CJK character, and every 40-character window of code (shorter code windows only
match common identifiers such as "raise ValueError("). Each window of a DEV prompt, reference or test file is looked
up in all calibration texts.

agent-dev (benchmarks/agent/tasks_dev.py): every 13-word sequence of an issue, repository file, hidden test or
solution, the same rule build_calib.py applies to the other benchmarks.

Any hit is printed and the exit code is 1.

  python phase4/corpora/check_dev_disjoint.py
"""
from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CAL = ROOT / "phase4/corpora/calib-v1"
W, W_CODE = 12, 40


def windows(text: str) -> set[str]:
    t = re.sub(r"\s+", "", text)
    cjk = {w for i in range(max(0, len(t) - W + 1)) if re.search(r"[\u4e00-\u9fff]", w := t[i:i + W])}
    return cjk | {t[i:i + W_CODE] for i in range(max(0, len(t) - W_CODE + 1))}


def word_windows(text: str, n: int = 13) -> set[str]:
    w = re.findall(r"\w+", text.lower())
    return {" ".join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check_agent_dev(raw: dict[str, str]) -> int:
    mod = load(ROOT / "benchmarks/agent/tasks_dev.py", "tasks_dev")
    cal = {name: set().union(*(word_windows(c) for c in [body])) for name, body in raw.items()}
    hits = 0
    for t in mod.TASKS:
        parts = [t["issue"], *t["repo"].values(), *t["hidden"].values(),
                 *(v if isinstance(v, str) else " ".join(a + " " + b for a, b in v) for v in t["solution"].values())]
        for w in set().union(*(word_windows(x) for x in parts)):
            for name, ws in cal.items():
                if w in ws:
                    hits += 1
                    print(f"{t['id']}: {w!r} in {name}")
    print(f"agent-dev: {len(mod.TASKS)} repositories, 13-word windows: {hits} shared")
    return hits


def main() -> int:
    mod = load(ROOT / "benchmarks/tasks/zh_dev.py", "zh_dev")
    raw = {p.name: p.read_text(errors="ignore") for p in sorted(CAL.glob("*.txt"))}
    cal = {k: re.sub(r"\s+", "", v) for k, v in raw.items()}
    hits = 0
    for t in mod.TASKS:
        texts = [t["prompt"], t.get("reference", ""), *t.get("files", {}).values()]
        for w in set().union(*(windows(x) for x in texts)):
            for name, body in cal.items():
                if w in body:
                    hits += 1
                    print(f"{t['id']}: {w!r} in {name}")
    print(f"{len(mod.TASKS)} DEV items, {len(cal)} calibration files, windows {W} (CJK) / {W_CODE} (code): "
          f"{hits} shared windows")
    hits += check_agent_dev(raw)
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
