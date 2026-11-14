"""Re-score rubric tasks of a saved quality run with the current rubric (no regeneration).

  python benchmarks/harness/rescore.py results/<tag>/quality_<stamp>
Writes summary_rescored.json next to summary.json and leaves the original untouched.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bench_quality import ROOT, load_tasks, score_rubric  # noqa: E402


def main(run_dir: str) -> None:
    run = Path(run_dir)
    summary = json.loads((run / "summary.json").read_text())
    path = ROOT / "benchmarks" / "tasks" / "coding_tasks.py"
    _, tasks = load_tasks(path)
    by_id = {t["id"]: t for t in tasks}
    import importlib.util
    spec = importlib.util.spec_from_file_location("tasks", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for r in summary["tasks"]:
        if r["kind"] != "rubric":
            continue
        answer = (run / f"{r['id']}.md").read_text().split("</think>")[-1]
        new = score_rubric(by_id[r["id"]], answer)
        if new["score"] != r["score"]:
            print(f"{r['id']}: {r['score']:.2f} -> {new['score']:.2f}")
        r.update(new)
    s = summary["tasks"]
    summary["aggregate"]["rubric_mean"] = sum(r["score"] for r in s if r["kind"] == "rubric") / sum(r["kind"] == "rubric" for r in s)
    summary["aggregate"]["overall_mean"] = sum(r["score"] for r in s) / len(s)
    summary["rubric_revision"] = getattr(mod, "RUBRIC_REVISION", 1)
    (run / "summary_rescored.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    print(json.dumps(summary["aggregate"], indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
