# Phase 4 — Private run records (2026-11-20)

Owner decision of 2026-11-20 ("Private Run Records and Hardware Readiness"), final for this activity:
- **raw run records are never part of the public export**;
- they live in `~/.local/state/qwse/rr1-runs/`;
- public reports carry only aggregated, sanitised values chosen by an explicit allowlist.

**`scripts/export_public.py` is frozen and unchanged.** It is listed in `FROZEN_phase4-plan.sha256`, and its hash
is checked by a test. Privacy comes from where the records are written, not from the exporter's rules.

Historical records already in `results/` (up to 2026-11-20, e.g. `results/rr1_q36_35b/*.measure.json`) are not
moved, deleted or edited. This scheme applies to future rr1 runs.

## 1. Path and structure

```
~/.local/state/qwse/                    0700
└── rr1-runs/                           0700   private root
    ├── <YYYY-MM-DD>_<suite>/           0700   one directory per suite run
    │   ├── <suite>.inputs.sha256       0600   hashes of the harness, guard and wrapper files used
    │   ├── <suite>.env.txt             0600   conditions before the suite (power, memory, temperatures, settings)
    │   ├── <suite>.guard.json          0600   memory and contamination guard record (rr1_guard.py)
    │   ├── <suite>.guard.out           0600   its output
    │   ├── <suite>.measure.json        0600   t0a_measure.py schema v2 (PIDs, cgroup, command, memory)
    │   ├── <suite>.thermal.json        0600   thermal guard state and outcome
    │   ├── <suite>.thermal.events.jsonl 0600  thermal guard events
    │   ├── <suite>.wrapper.json        0600   wrapper verification record
    │   └── <suite>.scope_exit          0600   the scope's exit code (marker for the guards)
    └── <YYYY-MM-DD>_thermal-log-<HHMMSS>/ 0700
        └── thermal.log                 0600   60-s thermal log of a logging session
```

- File names keep the `<suite>.` prefix that `t0a_measure.py`, `rr1_guard.py` and the guard already use.
- `t0a_measure.py` (schema v2) is unchanged; it writes to the run directory through `QWSE_MEASURE_OUT`.
- Benchmark results, the frozen harnesses' `results/<tag>/quality_*` and `refusal_*`, are not run records. They
  stay where those harnesses write them.

`~/.local/state/qwse/rr1-runs` was created on 2026-11-20 and verified: owned by the current user, mode 0700 (also
`qwse/`), not a symlink, real path outside the repository and outside the export destination, empty.

## 2. Producers

| producer | writes | how |
|---|---|---|
| `scripts/qwse_private.py` (new) | root and run directories; records written through it | `newrun RUN_ID`, `check DIR [--run]`, `write DIR NAME` (stdin) |
| `scripts/run_rr1_regression.sh` (template for future rr1 runners) | per suite: a run directory (`newrun`); `inputs.sha256` (`write`); `env.txt` and `guard.out` (noclobber redirects) | `umask 077`, `set -o noclobber`; exports `QWSE_MEASURE_OUT` = the run directory for `t0a_measure.py`, `rr1_guard.py` and the wrapper |
| `scripts/rr1_guarded_scope.sh` | `scope_exit`, `wrapper.json` (via `qwse_private.write_record`); closes a killed guard's record | `umask 077`; real runs: OUT_DIR must pass `check --run` (a run directory under the root); test mode: any private directory outside the repository |
| `scripts/thermal_guard.py` | `thermal.json` (temporary file + rename), `thermal.events.jsonl` (append) | `umask 077`; files opened `O_NOFOLLOW`, mode 0600; the record directory must pass `check` |
| `scripts/rr1_guard.py` | `guard.json` | `QWSE_MEASURE_OUT` now required, no default inside the repository; the directory must pass `check`; `umask 077` |
| `scripts/t0a_measure.py` (unchanged) | `measure.json` | refuses to overwrite (as before); 0600 through the runner's umask |
| `scripts/rr1_thermal_log.sh` | `thermal.log` | `$RR1_THERMAL_LOG_DIR` if it passes `check`, else a new `<date>_thermal-log-<HHMMSS>` run directory; `umask 077` |

## 3. Permissions and safety rules

- **Directories and files:** the root and every run directory are 0700; record files are 0600. Every producer sets
  `umask 077`, and files are also created with an explicit mode.
- **`check_dir` refuses a directory that:**
  - is missing;
  - is a symlink or not a directory;
  - is not owned by the current user;
  - has any group or other permission bit;
  - resolves inside the repository or the export destination (`~/Progetti/qwse-public`);
  - (`--run`) is not directly under the root, or has a symlink anywhere between `$HOME` and it.
  - **An existing directory with insecure permissions is reported, never changed.**
- **Run directories:** created with `mkdir` (exclusive). An existing name, meaning the same run id on the same day,
  is refused, never reused.
- **Records** (`write_record`):
  - written to a private temporary file (`O_CREAT|O_EXCL|O_NOFOLLOW`, 0600), fsynced, then hard-linked into place;
  - the link fails if the name exists, so **no record is ever overwritten**, a symlink planted at the name
    included;
  - the directory itself is opened `O_NOFOLLOW`;
  - on any error the temporary file is removed and nothing partial remains.
- No symlink to or from the repository is created or followed.

## 4. Behaviour on errors

| error | effect |
|---|---|
| root missing | created (missing levels 0700, never through a symlink) |
| root or run directory insecure, symlinked, foreign-owned, or inside the repository or export | refused with the reason, nothing changed; the wrapper exits 3 and the suite does not start; `rr1_guard.py` exits |
| run id already used that day | refused; the runner does not run that suite |
| no space, read-only, permission denied while writing a record | `RecordError` with the errno name (e.g. `ENOSPC`, `EACCES`); earlier records intact |
| **thermal guard cannot write its records during a run** | **protection continues**: monitoring and stopping work from memory; each failure is printed to the guard service's journal ("record write failed …; protection continues") and listed in `record_errors`; the final record has `records_ok: false` |
| guard cannot write its first record | it does not arm; the wrapper starts nothing (exit 3) |
| any required record missing or failed (guard record not final, `record_errors`, `scope_exit` or `wrapper.json` not written) | `wrapper.json` (if writable) has `records_ok: false` and `record_problems`; **wrapper exit 74**, unless 75 applies; the runner ends on 74, like 75 |
| thermal logger cannot create or write its log | the logger stops with a message; the thermal guard does not depend on it |

A run is "correctly recorded" only with wrapper exit = the command's code and `records_ok: true`.

## 5. What may be published

Only through `scripts/rr1_public_summary.py PRIVATE_RUN_DIR [--out FILE]`:
- `FILE` is created exclusively;
- the output is built field by field from an **allowlist**;
- numbers are coerced to numbers;
- strings are only the validated suite name, the run date and fixed vocabularies.

| field | content |
|---|---|
| `schema` | `rr1-public-summary-1` |
| `suite`, `date` | from the run directory name |
| `result` | `completed` / `stopped_by_thermal_guard` / `stopped_by_memory_guard` / `refused` / `records_incomplete` / `failed` |
| `duration_s` | wall time |
| `command_exit_code` | the suite command's exit code |
| `records_complete` | whether the wrapper reported `records_ok` |
| `thermal` | `max_c`, `samples`, `warn_samples`, `guard_result` (category of the guard's exit), `stop_reason` (`none` / `thermal_persistent_95c` / `thermal_immediate_100c` / `sensor_failure` / `guard_interrupted` / `systemd_communication_lost` / `other`), `stop_result` (one of the six stop outcomes) |
| `memory_gib` | system RAM peak, system swap growth, cgroup memory and swap peaks, engine RSS / PSS / SwapPss peaks |
| `memory_guard` | `stopped`, `violation_kinds` (`low_memory` / `swap_growth` / `contaminated` / `protocol_not_applied` / `protocol_unverified` / `other`), `min_mem_available_gib` |

**Never published (not copied by the summary, and absent from the export because the records stay outside the
repository):**
- PIDs and process names;
- cgroup paths and IDs, unit names, invocation IDs;
- local paths and usernames;
- environment dumps;
- full commands;
- raw logs;
- complete thermal records;
- sensor paths;
- reason texts: a contamination reason, for example, names the foreign program;
- conversation data;
- anything that would rebuild the local environment.

## 6. Verifying that nothing leaks

`phase4/tests/test_private_records.py` (artificial fixtures only):

| check | test |
|---|---|
| `export_public.py` equals its frozen hash | `test_10_export_public_unchanged` |
| the exporter's own rules, applied read-only to a synthetic tree, select the public summary and never reach the private root. The test also shows that a raw record placed inside the repository *would* be selected, which is why records live outside it. | `test_12_synthetic_export_never_reaches_private_records` |
| no new-style raw record (`*.thermal.json`, `*.thermal.events.jsonl`, `*.wrapper.json`, `*.scope_exit`, `*.thermal.tmp`) exists in `results/`, `scripts/`, `docs/`, `phase4/`, `logs/`, and none is created by a guarded run | `test_11_*`, `test_03_04_11_*` |
| a real-mode wrapper refuses a directory outside the private root; wrapper, `rr1_guard.py` and logger refuse a directory inside the repository | `test_11_*`, `test_04_thermal_logger_private` |
| the summary has exactly the allowlisted keys; PIDs, paths, usernames, cgroups, unit names, invocation IDs, program names and reason texts planted in the fixture do not appear | `test_13_only_allowlisted_fields` |

Before any export or publication, also check:
`find results scripts docs phase4 -name '*.thermal.json' -o -name '*.wrapper.json' -o -name '*.scope_exit' -o -name '*.thermal.events.jsonl'`
must print nothing, and `sha256sum -c FROZEN_phase4-plan.sha256` must report `scripts/export_public.py: OK`.

## 7. Limits

- The frozen harnesses' benchmark outputs (`results/<tag>/…/summary.json`) contain the model path and an `env`
  block (kernel, CPU, tool versions). They are benchmark results, not run records; the exporter scrubs home paths
  from them. They are out of scope here and unchanged.
- Historical rr1 records in `results/rr1_q36_35b/` were published before this decision. They are not touched.
- The rules hold for code that uses `qwse_private`, the wrapper and the runner template. A future runner must use
  the same path; `rr1_guarded_scope.sh` enforces it for real runs, since OUT_DIR must be a private run directory.
