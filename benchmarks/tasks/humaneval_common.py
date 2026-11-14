"""HumanEval (OpenAI, MIT licence, benchmarks/external/HumanEval.jsonl.gz, sha256 b796127e...) as QWSE exec tasks.

Independent benchmark (not written by us or by the model). Python only.
Split, fixed once and for all: DEV = problems with index % 4 == 0 (41 problems, may be used to tune
variants); HELDOUT = the other 123 (final verification only, never used to choose parameters).
"""

from __future__ import annotations

import gzip
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "external" / "HumanEval.jsonl.gz"
ONLY_CODE = "Answer with exactly one fenced code block containing the complete code, nothing else."


def build(split: str) -> list[dict]:
    rows = [json.loads(line) for line in gzip.open(DATA, "rt")]
    out = []
    for i, r in enumerate(rows):
        if (split == "dev") != (i % 4 == 0):
            continue
        tid = "he_" + r["task_id"].split("/")[1].zfill(3)
        out.append({
            "id": tid, "lang": "python", "kind": "exec", "category": "humaneval",
            "prompt": ("Complete the following Python function. Return the complete function, including the "
                       "imports and any helper it needs. Do not include tests or example usage. " + ONLY_CODE +
                       "\n\n```python\n" + r["prompt"] + "```"),
            "solution_file": "solution.py",
            "files": {"test_solution.py": ("from solution import *\n" + r["test"] +
                                           f"\ncheck({r['entry_point']})\nprint('OK')\n")},
            "cmd": "python3 test_solution.py",
            "reference": r["prompt"] + r["canonical_solution"],
        })
    return out
