#!/usr/bin/env python3
"""State of a private-harness run, from its private records only (Phase 4, 2026-11-21;
docs/phase4/PHASE4_RUN_RECOVERY_POLICY.md). Read-only: never changes, moves or deletes anything.

States: published (exit 0, public summary written) | failed (harness, sanitisation, isolation or usage error) |
interrupted (thermal guard intervened / run not clean) | refused (guard refused before the scope started, or the
suite is blocked) | incomplete (no final pipeline record: the orchestrator itself stopped) | records_incomplete;
each with `superseded_by` when a later run declared itself a retry of it.

  qwse_run_status.py RUN_ID [YYYY-MM-DD]      JSON on stdout
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import qwse_private  # noqa: E402

STATE = {0: "published", 22: "refused", 30: "refused", 24: "interrupted", 25: "records_incomplete"}


def run_dirs(run_id: str, day: str | None = None) -> tuple[Path | None, Path | None]:
    root = qwse_private.private_root()
    pat = f"{day}_{run_id}" if day else f"*_{run_id}"
    rec = sorted(root.glob(pat)) if root.is_dir() else []
    ws = sorted((root.parent / "harness" / "runs").glob(pat)) if (root.parent / "harness" / "runs").is_dir() else []
    return (rec[-1] if rec else None), (ws[-1] if ws else None)


def status(run_id: str, day: str | None = None) -> dict:
    if not qwse_private.RUN_ID_RE.match(run_id):
        raise SystemExit("invalid run id")
    rd, wd = run_dirs(run_id, day)
    out = {"run_id": run_id, "records": rd is not None, "workspace": wd is not None}
    if rd is None and wd is None:
        out["state"] = "unknown"
        return out
    pj = rd / f"{run_id}.pipeline.json" if rd else None
    if not pj or not pj.exists():
        out["state"] = "incomplete"
    else:
        rec = json.loads(pj.read_text())
        out.update(exit=rec.get("exit"), result=rec.get("result"), retry_of=rec.get("retry_of"),
                   published=len(rec.get("steps", {}).get("published", [])))
        out["state"] = STATE.get(rec.get("exit"), "failed")
    sup = rd / f"{run_id}.superseded_by.json" if rd else None
    if sup and sup.exists():
        out["superseded_by"] = json.loads(sup.read_text()).get("run_id")
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) not in (1, 2):
        print(__doc__.split("\n\n")[-1], file=sys.stderr)
        sys.exit(2)
    print(json.dumps(status(*a)))
