"""nll-think-v1: teacher-forced KL corpora made of the ORIGINAL model's own thinking traces (Phase 2, E11).

Why: in Phase 1/2 the pruned variants lost accuracy only in thinking mode, while KLD on nll-v1 (code, docs,
UI strings) looked small. nll-v1 never contains reasoning text. This set measures per-token divergence
exactly on the distribution the model visits while thinking.

Source: results/baseline_think8k (coding-v1 executable tasks, original model, t 0.6, 8192 tokens, seeds 1-3).
EVALUATION ONLY: these traces come from the benchmark tasks, so they must never be used to select neurons
or tune variants (use a disjoint calibration set for that).

One corpus per task: ChatML(prompt, think) + response + <|im_end|> for seed 1, 2, 3 in a rotated order
(task i starts with seed (i % 3) + 1), so the scored window covers different seeds across tasks.
Settings (manifest "args"): -c 2048 --chunks 1 --parse-special -> tokens 1024..2047 of the first trace are
scored, i.e. the middle of the reasoning chain, with the full prompt in context.

  python benchmarks/corpora/build_think_corpus.py
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "benchmarks" / "harness"))
from bench_quality import load_tasks  # noqa: E402
from common import chatml  # noqa: E402

SRC = ROOT / "results" / "baseline_think8k"
OUT = ROOT / "benchmarks" / "corpora" / "nll-think-v1"
ARGS = ["-c", "2048", "-b", "2048", "--chunks", "1", "-ngl", "99", "-fa", "on", "--parse-special"]


def main() -> None:
    _, tasks = load_tasks(ROOT / "benchmarks" / "tasks" / "coding_tasks.py")
    prompts = {t["id"]: t["prompt"] for t in tasks}
    runs = {int(d.name.rsplit("_s", 1)[1]): d for d in sorted(SRC.glob("quality_*_think_*"))}
    ids = sorted(p.stem for p in runs[1].glob("*.md"))
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {"set": "nll-think-v1", "args": ARGS, "source": str(SRC.relative_to(ROOT)), "corpora": {}}
    for i, tid in enumerate(ids):
        order = [((i + k) % 3) + 1 for k in range(3)]
        parts = []
        k = 0
        # llama-perplexity needs >= 2 * n_ctx tokens; short tasks cycle the seeds again (never scored)
        while k < 3 or sum(map(len, parts)) < 20000:
            resp = (runs[order[k % 3]] / f"{tid}.md").read_text()
            parts.append(chatml(prompts[tid], think=True) + resp + "<|im_end|>\n")
            k += 1
        text = "".join(parts)
        name = f"think_{tid}"
        (OUT / f"{name}.txt").write_text(text)
        manifest["corpora"][name] = {"chars": len(text), "seed_order": order,
                                     "sha256": hashlib.sha256(text.encode()).hexdigest()}
        print(name, len(text), order)
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    main()
