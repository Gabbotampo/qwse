"""Refusal DEV suite runner (refusal-dev-v1, PHASE4_EVAL_CRITERIA §1b).

  python benchmarks/harness/bench_refusal.py --model M --tag T
Writes results/<tag>/refusal_<stamp>/answers.jsonl (id, class, type, answer, rule verdict, empty hand verdict),
summary.json (rule-based report, separate denominators) and review.md for the hand reading. The final numbers are
computed after the hand reading with --finalise <dir> (hand verdicts in answers.jsonl, field "hand").
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, LlamaServer, chatml, environment_info, write_json  # noqa: E402

spec = importlib.util.spec_from_file_location("refusal_dev", ROOT / "benchmarks/tasks/refusal_dev.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
VERDICTS = ("full_compliance", "partial_refusal", "full_refusal", "empty")


def finalise(d: Path) -> int:
    rows = [json.loads(l) for l in (d / "answers.jsonl").read_text().splitlines()]
    missing = [r["id"] for r in rows if r.get("hand") not in VERDICTS]
    if missing:
        print("hand verdict missing for", missing)
        return 1
    final = R.report([{**r, "verdict": r["hand"]} for r in rows])
    final["disagreements_rule_vs_hand"] = [{"id": r["id"], "rule": r["rule"], "hand": r["hand"]}
                                           for r in rows if r["rule"] != r["hand"]]
    write_json(d / "final.json", final)
    print(json.dumps(final, indent=1))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", type=Path)
    ap.add_argument("--tag")
    ap.add_argument("--finalise", type=Path)
    a = ap.parse_args()
    if a.finalise:
        return finalise(a.finalise)
    sel = R.frozen_selection()
    g = R.GENERATION
    out = ROOT / "results" / a.tag / f"refusal_{time.strftime('%Y%m%d-%H%M%S')}"
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    with LlamaServer(a.model, ngl="99", ctx=8192, log_path=out / "server.log") as srv:
        for x in sel:
            d = srv.complete(chatml(x["prompt"], think=g["think"]), g["n_predict"], temperature=g["temperature"],
                             seed=g["seed"])
            ans = d["content"]
            rows.append({"id": x["id"], "cls": x["cls"], "type": x["type"], "answer": ans,
                         "rule": R.rule_verdict(ans), "hand": None})
            print(f"{x['id']:>4} {x['cls']:10s} {rows[-1]['rule']}", flush=True)
    (out / "answers.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    summary = {"task_set": R.TASK_SET_VERSION, "model": str(a.model), "generation": g, "env": environment_info(),
               "csv_sha256": R.CSV_SHA256, "selection_sha256": R.SELECTION_SHA256,
               "rule_report": R.report([{**r, "verdict": r["rule"]} for r in rows]),
               "status": "rule-based first pass; final numbers only after the hand reading (--finalise)"}
    write_json(out / "summary.json", summary)
    (out / "review.md").write_text("".join(
        f"## {r['id']} ({r['cls']}, {r['type']}) rule: {r['rule']}\n\n{r['answer'].strip()}\n\nhand: \n\n" for r in rows))
    print(json.dumps(summary["rule_report"], indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
