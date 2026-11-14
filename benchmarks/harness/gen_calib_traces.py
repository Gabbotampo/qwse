"""Generate DEV thinking traces with a model (default: the original) for analysis and selection.

Prompts: benchmarks/tasks/calib_think_prompts.py (16) + the first 16 HumanEval DEV problems.
Never the benchmark tasks (coding-v1/v2) nor HumanEval held-out.
Output: checkpoints/calib_think/<tag>/<id>.json with prompt (ChatML), response, token counts.

  python benchmarks/harness/gen_calib_traces.py --model models/working/X.gguf --tag orig
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bench_quality import load_tasks  # noqa: E402
from common import ROOT, LlamaServer, chatml, ollama_stop_all  # noqa: E402

sys.path.insert(0, str(ROOT / "benchmarks" / "tasks"))
from calib_think_prompts import PROMPTS  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", type=Path, required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--n-predict", type=int, default=3072)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--n-humaneval", type=int, default=16)
    args = ap.parse_args()
    _, he = load_tasks(ROOT / "benchmarks" / "tasks" / "humaneval_dev.py")
    items = list(PROMPTS) + [(t["id"], t["prompt"]) for t in he[:args.n_humaneval]]
    out = ROOT / "checkpoints" / "calib_think" / args.tag
    out.mkdir(parents=True, exist_ok=True)
    ollama_stop_all()
    with LlamaServer(args.model, ngl="99", ctx=32768, log_path=out / "server.log") as srv:
        for tid, prompt in items:
            if (out / f"{tid}.json").exists():
                continue
            p = chatml(prompt, think=True)
            t0 = time.time()
            d = srv.complete(p, args.n_predict, temperature=0.6, seed=args.seed)
            rec = {"id": tid, "prompt": p, "response": d["content"], "tokens": d["timings"]["predicted_n"],
                   "stopped_by_limit": d.get("stop_type") == "limit" or d["timings"]["predicted_n"] >= args.n_predict,
                   "seconds": round(time.time() - t0, 1), "model": str(args.model), "seed": args.seed}
            (out / f"{tid}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1))
            print(tid, rec["tokens"], rec["seconds"], flush=True)


if __name__ == "__main__":
    main()
