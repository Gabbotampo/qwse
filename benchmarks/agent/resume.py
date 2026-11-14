"""Finish an interrupted agent-v1 run without changing the frozen harness.

  python benchmarks/agent/resume.py --tag agent_orig --seed 2

Reads results/<tag>/seed<N>/summary.json, runs only the tasks that are missing, with the same per-task seed the
full run would have used (seed * 100 + task index in TASKS), and appends them to the summary. The partial summary
is first copied to summary.partial.json. Uses harness.episode() unchanged.
"""
from __future__ import annotations

import argparse
import json
import shlex
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness  # noqa: E402
from common import LlamaServer, write_json  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--seed", type=int, required=True)
    args = ap.parse_args()
    out = harness.ROOT / "results" / args.tag / f"seed{args.seed}"
    summary = json.loads((out / "summary.json").read_text())
    done = len(summary["results"])
    missing = list(enumerate(harness.TASKS))[done:]
    if not missing:
        print("nothing to resume")
        return 0
    shutil.copy2(out / "summary.json", out / "summary.partial.json")
    summary["resumed"] = {"after_task_index": done - 1, "reason": "server killed by the GTT watchdog"}
    with LlamaServer(Path(summary["model"]), ngl="99", ctx=32768, extra=shlex.split(summary["server_extra"])) as srv:
        srv.complete("<|im_start|>user\nHi<|im_end|>\n<|im_start|>assistant\n", 4)
        for i, t in missing:
            work = out / "work" / t["id"]
            if work.exists():  # keep the interrupted attempt as evidence
                work.rename(work.with_name(work.name + ".interrupted"))
            r = harness.episode(srv, t, work, seed=args.seed * 100 + i)
            summary["results"].append(r)
            print(f"{t['id']:28s} passed={r['passed']} reason={r['reason']} turns={r['turns']} tokens={r['gen_tokens']} "
                  f"wall={r['wall_s']}s", flush=True)
            res = summary["results"]
            summary["passed"] = sum(x["passed"] for x in res)
            summary["n"] = len(res)
            summary["gen_tokens"] = sum(x["gen_tokens"] for x in res)
            summary["wall_s"] = round(sum(x["wall_s"] for x in res), 1)
            write_json(out / "summary.json", summary)
    print(f"{args.tag} seed {args.seed}: {summary['passed']}/{summary['n']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
