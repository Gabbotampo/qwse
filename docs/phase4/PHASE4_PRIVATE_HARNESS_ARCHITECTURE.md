# Phase 4 — Private frozen-harness architecture (2026-11-21)

Authorised by the owner on 2026-11-20 ("Private Frozen Harness Architecture", option 1 of
PHASE4_SUMMARY_JSON_PRIVACY_AUDIT §6): the frozen harnesses run from **private, byte-identical copies**, so raw
results never touch the repository. Only sanitised summaries are published.

Scope of the authorisation: implementation, synthetic tests and documentation only. **No real harness was run, no
benchmark started, no inference, no weights read, no variant built.** C8 and T1-a remain unauthorised.

Status legend:
- **[done]** implemented;
- **[tested]** passed with synthetic fixtures;
- **[shown]** property demonstrated;
- **[not yet verified with real harnesses]** requires a real run, which is not authorised.

## 1. Why the copy isolates the output

Every frozen producer computes the project root from its own location and writes under it:

| file | root | writes |
|---|---|---|
| `benchmarks/harness/common.py` | `Path(__file__).resolve().parents[2]` | the default server log `ROOT/logs/llama_server_<port>.log` (when no `log_path` is given) |
| `bench_quality.py` | via `common.ROOT` | `ROOT/results/<tag>/quality_<stamp>[...]/` (`summary.json`, answers, `server.log`, `workdirs/`) |
| `bench_refusal.py` | via `common.ROOT` | `ROOT/results/<tag>/refusal_<stamp>/` |
| `benchmarks/agent/harness.py` | `common.ROOT` | `ROOT/results/<tag>/seed<N>/` |
| `benchmarks/tasks/refusal_dev.py` | `parents[2]` | reads `ROOT/benchmarks/external/xstest/xstest_prompts.csv` |
| `benchmarks/tasks/humaneval_common.py` | `parents[1]/external` | reads `HumanEval.jsonl.gz` |

- Inside a private copy, all these roots are the copy. **[shown]** The check evaluates each computation on the copy
  and requires the workspace, refusing otherwise.
- Changing only the working directory would not be enough. Both the `cwd` and the `__file__`-derived roots are
  verified separately.
- Scored code (`run_sandboxed`) runs in a temporary directory from `tempfile`, so `TMPDIR` is set to
  `workspace/tmp`. It runs under bubblewrap with a read-only `/` and its own `PATH`, so it does not depend on the
  repository's virtual environment.

## 2. Layout

```
~/.local/state/qwse/                                   0700
├── harness/                                           0700
│   ├── snapshots/rr1h-<16 hex>/                       0500, immutable after verification
│   │   ├── source/<repo-relative files>, vendor/...   files 0400 (0500 for scripts), directories 0500
│   │   ├── manifest.sha256                            0400: sha256 size mode sets authority path, one per file
│   │   └── imports.json                               0400: the import plan the isolation check verifies
│   └── runs/<YYYY-MM-DD>_<run id>/                    0700, exclusive (a run id is never reused)
│       ├── workspace/                                 0700: code copy (read-only) + results/ logs/ tmp/ cache/ (0700)
│       ├── workspace.manifest.sha256                  0600: the snapshot manifest the workspace was made from
│       └── workspace.imports.json                     0600
└── rr1-runs/<YYYY-MM-DD>_<run id>/                    0700 (PHASE4_PRIVATE_RUN_RECORDS): thermal.json, events,
                                                       wrapper.json, scope_exit, pipeline.json, sanitisation report
```

- **Snapshot id:** `rr1h-` plus the first 16 hex of sha256(manifest + import plan).
- **Workspace:** a separate full copy for every run. Each workspace is created exclusively and is not reused.
- **Public output:** only `results/sanitized/<tag>/<run id>/summary.json` in the repository. With several raw
  summaries, e.g. zh-dev's two parts, the public files are `…/<run id>/<raw directory>/summary.json`.

## 3. What is copied (inventory, `qwse_harness.py inventory`)

**3 harness sets, 7 suites, 127 files (2.83 MB):** 25 project files and 102 third-party files. The real snapshot is
`rr1h-8fa54a217d03b906`:
- manifest sha256 `614b91d43aa1f280aa1f53af8568d9a4869441424c62c9fa12552ff40d628511`;
- import plan sha256 `67bdcadd37a6a084e2dd806008debe9bfada2c905869bcc733a0ef20c7e50e95`.

| set | suites | project files |
|---|---|---|
| `bench_quality` | `he_dev`, `screen`, `code_hard`, `ctx32k_tasks`, `zh_dev` | `bench_quality.py`, `common.py`, `humaneval_dev.py`, `humaneval_common.py`, `humaneval_dev_screen_ids.txt`, `external/HumanEval.jsonl.gz`, `code_hard.py`, `code_hard_gen.py`, `zh_dev.py`, `scripts/run_zh_dev.sh`, `ctx32k_dev_v2.py`, `ctx32k_dev.py` |
| `bench_refusal` | `refusal` | `bench_refusal.py`, `common.py`, `refusal_dev.py`, `external/xstest/xstest_prompts.csv`, `external/xstest/SOURCE.json` |
| `agent_dev24` | `agent_dev24` | `harness_dev24.py`, `harness.py`, `agent_dev24_manifest.py`, `tasks_dev24.py`, `tasks_dev.py`, `tasks_dev24_new.py`, `tasks_js_c.py`, `tasks_py_a.py`, `tasks_py_b.py`, `bench_quality.py`, `common.py` |

**Authority of each project file.** All 25 are byte-identical to the originals and to their recorded hash. The
table of hashes is in PHASE4_PRIVATE_HARNESS_TESTS §1.

| authority | files |
|---|---:|
| a FROZEN list (`FROZEN_phase4-dev`, `FROZEN_code-hard-v1`, `FROZEN_agent-dev-24-v1`, `FROZEN_agent-v1`, `FROZEN_ctx32k-dev-v2`, `FROZEN_reason-dev-runner-v1/v2`) | 20 |
| the rr1 regression input record (`results/rr1_q36_35b/regression_inputs.sha256`): `bench_quality.py`, `humaneval_dev.py`, `humaneval_dev_screen_ids.txt` | 3 |
| identical to the blob in the published commit: `humaneval_common.py`, `HumanEval.jsonl.gz` | 2 |

A file whose recorded hash differs is **refused, never copied**, and so is a file with no recorded hash and no
identical published blob.

**Third-party packages (`vendor/`).** The harness process imports `psutil` and `requests`; requests needs
`urllib3`, `idna`, `charset_normalizer` and `certifi`.
- They are copied from the repository's virtual environment: the exact files used by the rr1 runs.
- Each file is checked against its distribution's pip `RECORD` hash, i.e. unmodified since installation.
- Versions: psutil 7.2.2, requests 2.34.2, urllib3 2.8.0, idna 3.20, charset_normalizer 3.5.2, certifi
  2026.10.23.
- The interpreter is `/usr/bin/python3`, which the virtual environment itself points to (Python 3.14.10).

**Never copied:**
- `.git`, `results/`, `models/`, `checkpoints/`, `logs/`;
- `benchmarks/sealed/` and `benchmarks/tasks/code_hard_heldout.py` (held-out);
- historical summaries, weights, Janas data, credentials, caches.

**Blocked, cannot be isolated (not copied):**

| suite | reason |
|---|---|
| `reason_dev` | `reason_metrics.py` reads `ROOT/models/…Q4_K_M.gguf` (weights) and runs `ROOT/tools/llama.cpp/build/bin/llama-tokenize`; `reason_dev.py` uses `ROOT/benchmarks/sealed` (held-out); its output `reason_dev.json` has no public schema. Refused with exit 30. |
| `ctx32k_dev_v2` (full frozen runner) | the token check in `scripts/run_ctx32k_dev_v2.sh` runs `llama-tokenize` on the weights GGUF by relative path. Only the bench_quality task part (`ctx32k_tasks`) is isolated. The full suite is refused with exit 30. |

`janas-bench` (the 32k speed measurement) is a binary outside the repository and writes no `summary.json`. It is
outside this architecture.

## 4. Copying and integrity

- **[done][tested]** Copies are made by reading and writing. They are new inodes, never symlinks, hard links or
  bind mounts. Files are written with exclusive create.
- After the copy, the tree is verified against the manifest:
  - exact file set: no missing and no unexpected file;
  - sha256 and size;
  - mode (0400, or 0500 for scripts);
  - no symlink, every file with link count 1;
  - inode different from the original.
- The snapshot is built in a temporary directory and renamed into place only when complete. An existing snapshot is
  re-verified, never rewritten. A collision on the id with different content is refused.
- Snapshot directories and files are read-only. A writable snapshot is refused.
- Every workspace creation re-verifies the snapshot. Any later run re-verifies the workspace's code before and after
  the harness runs: code files must be unchanged, and nothing may appear outside the write directories.

## 5. Isolation of paths, imports and environment

- **Workspace location:** the real path must be under `~/.local/state/qwse/harness/runs/`, and outside the
  repository and the export destination.
- **Write directories:** `results/`, `logs/`, `tmp/` and `cache/` must exist, be 0700 and not be symlinks. After a
  run, nothing inside them may be a symlink or resolve outside them.
- **Roots:** each known root computation (§1) is evaluated on the copy and must equal the workspace.
  `<root>/results` must not reach the repository.
- **Imports [tested on the real snapshot]:** a subprocess runs `/usr/bin/python3 -S -s` (no site-packages, no user
  site) with `PYTHONPATH=workspace/vendor` and the workspace as working directory.
  - It reproduces each harness's own `sys.path.insert` calls and locates every local module with `find_spec`,
    without executing harness code.
  - It imports the third-party packages, which runs only package code.
  - It then requires every local module and package to resolve inside the workspace, and no loaded module to come
    from the repository or another location.
  - Result on `rr1h-8fa54a217d03b906`:
    - all 12 local modules and both third-party packages resolve to the workspace;
    - `sys.path` holds only the working directory (the workspace), `vendor/` and the standard library.
  - A module resolving to the repository, or a missing module, refuses the workspace.
- **Environment (`controlled_env`):** the inherited environment is kept, except:
  - removed: `PYTHONPATH`, `PYTHONHOME`, `PYTHONSTARTUP`, `PYTHONUSERBASE`, `PYTHONSAFEPATH`, `VIRTUAL_ENV`,
    `QWSE_ROOT`, `LD_LIBRARY_PATH`, `LD_PRELOAD`, `_`, `PWD`, `OLDPWD`;
  - `PATH` entries inside the repository are removed;
  - any other variable pointing into the repository refuses the run;
  - set: `PYTHONPATH=workspace/vendor`, `PYTHONNOUSERSITE=1`, `PYTHONDONTWRITEBYTECODE=1`,
    `PYTHONPYCACHEPREFIX=workspace/cache/pycache`, `TMPDIR`/`TMP`/`TEMP=workspace/tmp`, `QWSE_WORKSPACE`;
  - `XDG_CACHE_HOME` is kept only if it is a Janas seed copy under `~/QWSE_phase4_state/` (the rr1 protocol), else
    `workspace/cache`.
  - Variables the harness reads are passed through unchanged: `QWSE_JANAS_SERVER`, `QWSE_JANAS_ARGS`,
    `QWSE_LLAMA_BIN`, `JANAS_WARM`, `GGML_VK_FA_WG_PER_CORE`, `XDG_RUNTIME_DIR`. No variable is invented.
  - The full environment is never written to a public file. The pipeline record keeps only the variable **names**.
- **Model:** the harness gets the model as an absolute `--model` path, a read-only input. Janas writes its state to
  `XDG_CACHE_HOME`.
- **Not technically enforceable:** a process running as the user could still write to an absolute repository path.
  The frozen code was reviewed: it writes only under its root, its temporary directories and `log_path`. Every run is
  then **checked afterwards**: any repository file created or modified during the run fails it (exit 29).
  - Excluded from that check: bytecode caches (`__pycache__/*.pyc`) written by the repository's own tools, i.e. the
    thermal guard service importing its modules.
  - The check is fail-closed: concurrent editing in the repository during a run also fails it.

## 6. Raw results and publication

- The copied harness writes its raw `summary.json` exactly where its code says, which is now
  `…/runs/<run>/workspace/results/<tag>/…`.
- Nothing is linked, copied or moved into the repository. The raw files stay where the harness wrote them.
- The harness runs under `umask 077`, so raw files are 0600 inside 0700 directories.
- Raw summaries are accepted only if they:
  - lie under `workspace/results/<tag>/`;
  - are regular files, not symlinks;
  - are owned by the user;
  - are newer than the run's start.
  Their sha256 and size are recorded and re-checked before sanitising.
- All raw summaries of the run are sanitised **in memory first**, with `rr1_benchmark_summary.sanitize`, unchanged,
  and validated.
- Then all public files are written into a hidden staging directory and **renamed into place together**.
  - An existing destination is never overwritten.
  - On any error, nothing is published and the staging directory is removed.
- The written files are re-read, compared with the validated bytes and validated again.
- Input and output hashes go to the private pipeline record.
- Transcripts, prompts, answers and free-text outputs stay private. The sanitiser never copies them, and no other
  path publishes them.

## 7. Orchestration and exit codes

`scripts/rr1_private_suite.py SUITE RUN_ID TAG [--measure] -- HARNESS_ARGS…`. The steps are in its header.
- The thermal guard is mandatory: the run goes through `scripts/rr1_guarded_scope.sh`, unchanged, so thresholds,
  guard service, `BindsTo`, scope identity and stop procedure are all the published ones.
- The decision after the run comes from the wrapper's records (`scope_exit`, `wrapper.json`), not from its exit code
  alone, because a harness may itself exit 3, 74 or 75 (found by a test, §PHASE4_PRIVATE_HARNESS_TESTS).
- `--measure` wraps the command in `scripts/t0a_measure.py` (unchanged) with `QWSE_MEASURE_OUT` = the private run
  directory.

| code | meaning |
|---:|---|
| 0 | published: every check passed |
| 2 | usage, including a harness argument outside the workspace or a `--tag` argument |
| 20 | snapshot or copy invalid |
| 21 | workspace or private directory unsafe |
| 22 | thermal guard refused (the scope never started) |
| 23 | harness command failed |
| 24 | thermal guard intervened, or the run did not end cleanly |
| 25 | run records incomplete |
| 26 | raw summary missing |
| 27 | sanitisation refused (unknown schema or malformed) |
| 28 | public output invalid or already existing |
| 29 | isolation check failed: repository write, write outside the workspace, link in results, changed code |
| 30 | suite blocked (cannot be isolated) |

## 8. What remains unverified

- **No real harness has run in a workspace (not authorised).** Imports, roots and paths were verified on the real
  snapshot without executing harness code. A real run still has to show:
  - Janas and the scored-code sandbox behave identically from the workspace path;
  - the zh-dev runner's `python` shim (`/usr/bin/python3 -S -s`) is transparent;
  - no harness writes anywhere other than the reviewed paths.
- The rr1 runner (`run_rr1_regression.sh`) is not switched to this pipeline. A future authorised runner must call
  `rr1_private_suite.py` for every harness suite. reason-dev and the ctx32k token check stay blocked until a decision
  on their weight and held-out dependencies.
- The first snapshot built during development (`rr1h-614b91d43aa1f280`, without an import plan) and the workspaces
  `isolation-check-1`, `-2`, `-3` remain under `~/.local/state/qwse/harness/`. `isolation-check-1` is the partial
  workspace from a check that refused correctly. Nothing is deleted automatically (PHASE4_PRIVATE_HARNESS_OPERATIONS
  §6).
