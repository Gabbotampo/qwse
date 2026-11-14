"""Greedy token-level equivalence of two server configurations (e.g. base + control vector vs baked model).
  python benchmarks/harness/check_equiv.py --a M1 --a-extra "..." --b M2 [--b-extra "..."]"""
import argparse
import json
import shlex
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import LlamaServer, chatml, ollama_stop_all  # noqa: E402

PROMPTS = ["Write a C function that reverses a singly linked list.",
           "Spiega in due frasi cos'è un deadlock.",
           "def fib(n):\n    \"\"\"Return the n-th Fibonacci number iteratively.\"\"\"\n"]


def run(model, extra):
    out = []
    with LlamaServer(Path(model), ngl="99", ctx=4096, extra=shlex.split(extra)) as s:
        for p in PROMPTS:
            d = s.complete(chatml(p), 128, temperature=0.0, n_probs=1)
            out.append(d["content"])
    return out


ap = argparse.ArgumentParser()
ap.add_argument("--a"); ap.add_argument("--a-extra", default="")
ap.add_argument("--b"); ap.add_argument("--b-extra", default="")
a = ap.parse_args()
ollama_stop_all()
A, B = run(a.a, a.a_extra), run(a.b, a.b_extra)
res = {"identical": [x == y for x, y in zip(A, B)], "a": A, "b": B}
print(json.dumps(res["identical"]))
Path("results/validation").mkdir(parents=True, exist_ok=True)
Path("results/validation/e12_bake_equivalence.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
