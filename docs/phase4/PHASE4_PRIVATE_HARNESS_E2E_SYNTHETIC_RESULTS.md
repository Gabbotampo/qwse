# Phase 4 — Private harness end-to-end synthetic results (2026-11-21)

**The pipeline tested, for each of the seven supported suites:**
`rr1_private_suite.py` → snapshot → per-suite workspace → **bwrap sandbox** → thermal guard (simulated sensor) →
synthetic harness at the suite's real entry path → private raw summary → `rr1_benchmark_summary` sanitiser → public
summary.
- File: `phase4/tests/test_private_suites_e2e.py`.
- **Synthetic only:** no real harness, dataset, model or inference.

## 1. Fixture

- **Synthetic snapshot.** It holds every real project path of the seven suites with **artificial contents**:
  - fixture harnesses at `bench_quality.py`, `bench_refusal.py`, `harness_dev24.py` and `run_zh_dev.sh`;
  - synthetic task files and datasets;
  - stand-ins for `vendor/psutil` and `vendor/requests`;
  - the **real per-suite import plan** (`qwse_harness.import_plan()`).
- **Each fixture harness:**
  - imports `common`, `psutil` and `requests` like the frozen code;
  - derives its root from `__file__`;
  - requires its own dataset;
  - reports which of the 25 project paths it can see;
  - tries to read a synthetic sealed file and another suite's data in a synthetic repository, and to write into
    that repository;
  - records its cgroup;
  - writes a raw summary of the right schema with planted private values (home path with the username, transcript,
    prompt and note markers).
- The synthetic repository is hidden in the sandbox through the test-only `QWSE_PRIVATE_SUITE_TEST_HIDE`. The real
  repository is always hidden.
- Harness arguments are those a future run would pass, e.g. `--tasks benchmarks/tasks/humaneval_dev.py --n-predict
  1024 --model <file>`, or the positional model of `run_zh_dev.sh`. The model is a synthetic file.

## 2. Results

**`test_seven_suites`: 7 of 7 sub-cases passed. `test_blocked_suites`: passed.**

| suite | harness | workspace files (project + vendor) | raw summaries | public summaries | source schema | exit |
|---|---|---|---:|---:|---|---:|
| he_dev | bench_quality | exactly its 5 files | 1 | 1 | bench_quality/1 | 0 |
| screen | bench_quality | exactly its 6 files (+ screen ids) | 1 | 1 | bench_quality/1 | 0 |
| code_hard | bench_quality | exactly its 4 files | 1 | 1 | bench_quality/1 | 0 |
| ctx32k_tasks | bench_quality | exactly its 4 files | 1 | 1 | bench_quality/1 | 0 |
| zh_dev | bench_quality via `run_zh_dev.sh` | exactly its 4 files | 2 | 2 (one per part) | bench_quality/1 | 0 |
| refusal | bench_refusal | exactly its 5 files | 1 | 1 | bench_refusal/1 | 0 |
| agent_dev24 | agent_dev24 | exactly its 11 files | 1 | 1 | agent/1 | 0 |
| reason_dev, ctx32k_dev_v2 (full) | — | — | — | — | — | 30 (blocked) |

**For every suite:**
- the fixture saw **only its own suite's files**;
- reading the synthetic sealed file and another suite's data, and writing into the synthetic repository, were all
  refused;
- its cgroup was `…/qwse-tgtest-<run>.scope`, the run's guarded scope;
- the workspace root equalled the harness root;
- raw summaries were 0600 and stayed in the workspace;
- the public summaries contained none of the planted values;
- the pipeline record said exit 0 and sandbox `bwrap`, with one published entry per raw summary;
- `wrapper.json` said `records_ok`, and the thermal record ended normally with the unchanged thresholds;
- no scope or guard service was left running;
- the synthetic repository received no file, and the real repository was untouched (`repo_snapshot` empty);
- a foreign process survived.

## 3. Defect found by these tests and fixed

`zh_dev` was refused (exit 2): `run_zh_dev.sh` takes the model as a positional argument, which the argument check
treated as a stray path. The orchestrator now validates that single positional value with the same rules as
`--model`.

A second run failure was fail-closed by design, not a defect: an edit I made to a repository file during the run
was caught by the after-run repository check. The test passed on re-run.

## 4. Other test files touched by this work

- `test_private_harness.py` (24 tests): the pipeline cases now run through the sandbox.
  - One expectation changed: the `escape` fixture's write is now **prevented**, so the harness fails (exit 23) and
    the escaped file does not exist. Before, it was written and detected (exit 29).
  - All other expectations are unchanged; all 24 pass.
- `test_sandbox.py` (5 tests) and `test_ctx32k_preflight.py` (11 tests): see the sandbox audit and the preflight
  design documents.

**Full Phase 4 suite** (`cd phase4 && python -m unittest discover -s tests`): **227 tests, OK, 2 skipped** (the real-tensor tests, not enabled), 959 s. That is the 209 earlier tests plus 18 new: sandbox 5, preflight 11, seven suites 2.

## 5. Real snapshot and real workspaces (verified, not executed)

New snapshot **`rr1h-a2c3dd5cbfb0e1cb`**:
- **same manifest** as `rr1h-8fa54a217d03b906`, sha256 `614b91d4…`, i.e. the same 127 files and hashes;
- **per-suite import plan v2**, sha256 `7b314350…`;
- the earlier snapshots are kept.

A real workspace per suite passed `qwse_harness check`:

| suite | files | project files |
|---|---:|---:|
| he_dev | 107 | 5 |
| screen | 108 | 6 |
| code_hard | 106 | 4 |
| ctx32k_tasks | 106 | 4 |
| zh_dev | 106 | 4 |
| refusal | 107 | 5 |
| agent_dev24 | 113 | 11 |

The remaining files are the 102 vendored ones. All imports resolve to the workspace.

A harmless probe (not a harness) in the real sandbox configuration found the real repository empty and
unwritable, the private records invisible, the workspace writable and the snapshot readable.

## 6. Limits

- These are synthetic harnesses at the real paths. The real frozen harnesses have not run in the sandbox. Their
  behaviour there remains to be verified with an authorised run: Janas, GPU, nested scored-code bwrap, real tools.
- The per-program memory cap of the frozen harness is skipped inside the sandbox (no user bus). This is a semantic
  difference that needs an owner decision (FILESYSTEM_SANDBOX_AUDIT §4).
