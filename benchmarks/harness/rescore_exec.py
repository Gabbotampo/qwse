"""Re-run the hidden tests of exec tasks on code SAVED by a quality run (no regeneration), e.g. after a
sandbox/environment bug. Writes summary_rescored.json next to summary.json; summary.json is kept.

  python benchmarks/harness/rescore_exec.py results/<tag>/quality_<stamp> [more dirs...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bench_quality import ROOT, extract_code, extract_files, load_tasks, score_exec  # noqa: E402


def main(dirs: list[str]) -> None:
    _, tasks = load_tasks(ROOT / "benchmarks" / "tasks" / "coding_tasks.py")
    by_id = {t["id"]: t for t in tasks}
    for d in map(Path, dirs):
        s = json.loads((d / "summary.json").read_text())
        changed = []
        for r in s["tasks"]:
            if r["kind"] != "exec":
                continue
            t = by_id[r["id"]]
            tail = (d / f"{r['id']}.md").read_text().split("</think>")[-1]
            code = extract_files(tail) if t.get("multi_file") else extract_code(tail, t["lang"])
            new = score_exec(t, code)
            if bool(new["passed"]) != bool(r["passed"]):
                changed.append((r["id"], r["passed"], new["passed"]))
            r.update({k: new[k] for k in ("passed", "score")})
            r["rescored"] = True
        ex = [r for r in s["tasks"] if r["kind"] == "exec"]
        s["aggregate"]["exec_pass_rate"] = sum(r["passed"] for r in ex) / max(1, len(ex))
        (d / "summary_rescored.json").write_text(json.dumps(s, indent=2, ensure_ascii=False))
        print(d.name, "changed:", changed)


if __name__ == "__main__":
    main(sys.argv[1:])
