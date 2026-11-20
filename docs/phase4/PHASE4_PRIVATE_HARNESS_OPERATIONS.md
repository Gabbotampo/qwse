# Phase 4 — Private frozen-harness operations (2026-11-21)

How to use the architecture of PHASE4_PRIVATE_HARNESS_ARCHITECTURE.md.

**These procedures do not authorise a benchmark.** A real run needs a new explicit authorisation from the owner.
The thermal guard stays mandatory, and reason-dev and the full ctx32k-dev-v2 runner stay blocked.

All commands are run from the repository root with the system interpreter, `/usr/bin/python3`, not the
repository's virtual environment.

## 1. Snapshot

```
/usr/bin/python3 scripts/qwse_harness.py inventory     # read-only: files, authorities, blocked suites
/usr/bin/python3 scripts/qwse_harness.py snapshot      # create once, or verify the existing one; prints its path
/usr/bin/python3 scripts/qwse_harness.py verify ~/.local/state/qwse/harness/snapshots/rr1h-<id>
```

- `snapshot` checks every original against its authority before copying: a FROZEN list, the rr1 input record, or an
  identical published blob. Vendored packages are checked against pip `RECORD`. Any mismatch stops it with the
  reason, and nothing is copied.
- If a frozen file legitimately changes (a new frozen version), the snapshot id changes too. The old snapshot stays
  as it is.
- Current snapshot: `rr1h-8fa54a217d03b906`.

## 2. Workspace and checks

```
/usr/bin/python3 scripts/qwse_harness.py workspace <snapshot dir> <run id>   # new, exclusive
/usr/bin/python3 scripts/qwse_harness.py check <workspace>                   # JSON report; exit 1 on any failure
/usr/bin/python3 scripts/qwse_harness.py env <workspace>                     # controlled environment (NUL-separated)
```

The orchestrator does all of this itself. These commands are for inspection.

## 3. A run (future, once authorised)

```
scripts/rr1_private_suite.py <suite> <run id> <tag> [--measure] -- <harness arguments>
```

Suites:

| suite | harness arguments |
|---|---|
| `he_dev` | `--tasks benchmarks/tasks/humaneval_dev.py --n-predict 1024 --model /abs/model.jns` |
| `screen` | as `he_dev` plus `--only <ids> --think --temperature 0.6 --seed 1 --n-predict 4096` |
| `code_hard`, `ctx32k_tasks` | the frozen task file of that suite |
| `zh_dev` | the model path only; it runs the frozen `scripts/run_zh_dev.sh` |
| `refusal` | `--model …` |
| `agent_dev24` | `--model … --seed N` |

- The wrapper adds `--tag` itself. Task-file paths must be relative, inside the workspace.
- The rr1 settings come from the caller's environment and pass through unchanged: `QWSE_JANAS_ARGS`, `JANAS_WARM`,
  and `XDG_CACHE_HOME` = a fresh Janas seed copy under `~/QWSE_phase4_state/`.
- The memory guard (`rr1_guard.py`) and the waits of the rr1 runner are the caller's responsibility. A future runner
  calls this wrapper where `run_rr1_regression.sh` calls `rr1_guarded_scope.sh` today. Its private run directory is
  `~/.local/state/qwse/rr1-runs/<date>_<run id>/`.
- Exit codes: ARCHITECTURE §7. Only 0 means publishable.

## 4. Sanitisation and publication

- Automatic in the orchestrator.
- Public: `results/sanitized/<tag>/<run id>/summary.json`, or one subdirectory per raw summary.
- Private: the raw summaries stay in `…/harness/runs/<date>_<run id>/workspace/results/<tag>/`. Hashes,
  exclusions, checks and exits go to `…/rr1-runs/<date>_<run id>/<run id>.pipeline.json`.
- A sanitised summary can be re-derived by hand, without overwriting, with `scripts/rr1_benchmark_summary.py <raw>
  --out <new public directory> --private-dir <run directory>`.

## 5. Recovery after errors

| exit | what to do |
|---|---|
| 20 | Read the reason (a file that differs from its authority, a missing file, an unknown package file). Do not edit the snapshot. Decide whether the original changed legitimately; if so, a new snapshot is created from the new inventory. |
| 21 | Fix the private directory by hand (permissions, a symlink, a run id already used today); nothing is changed automatically. Use a new run id. |
| 22 / 24 | Thermal guard: see PHASE4_THERMAL_* documents; nothing was published. |
| 23 / 26 / 27 | The raw material is kept in the workspace for diagnosis. Nothing was published. An unknown schema needs a schema review before any publication. |
| 25 | A record could not be written. The run is not correctly recorded; check space and permissions of `~/.local/state/qwse/`. |
| 28 | A public summary exists for that tag and run id. Never overwrite it; use a new run id. |
| 29 | Find the stray write in `pipeline.json` (`repository_writes`) or the error. Do not publish. Investigate before any further run. |
| 30 | The suite cannot be isolated (ARCHITECTURE §3). |

A run that failed after its workspace was created leaves that workspace and its private records in place, by design.

## 6. Clean-up (manual, never automatic)

- Nothing under `~/.local/state/qwse/` is deleted by any tool.
- Snapshots and workspaces are read-only in their code parts. To remove one by hand, first make it writable
  (`chmod -R u+w <dir>`), then delete it.
- Remove only material that no longer serves the record. Raw results back the published summaries: their hashes
  are in the public files.
- Left from development: snapshot `rr1h-614b91d43aa1f280` (superseded format) and workspaces
  `2026-11-20_isolation-check-1` (partial, from a correctly refused check), `-2`, `-3`.

## 7. Checks before any future authorisation to run

1. `sha256sum -c` on every FROZEN list. `scripts/export_public.py` must match `FROZEN_phase4-plan.sha256`.
2. `qwse_harness.py snapshot` returns the expected id. `verify` passes.
3. A fresh `workspace` plus `check` passes: roots, imports, links, inodes, permissions.
4. `cd phase4 && python -m unittest tests.test_private_harness` passes, as does the full Phase 4 suite.
5. The thermal guard preflight passes at idle. The hardware checklist status has been reviewed by the owner.
6. `results/` holds no new raw `summary.json` outside `results/sanitized/` (the 252 historical ones are listed in
   PHASE4_SUMMARY_JSON_INVENTORY.md).
7. The authorisation names the suites. reason-dev and the full ctx32k runner need a separate decision.
