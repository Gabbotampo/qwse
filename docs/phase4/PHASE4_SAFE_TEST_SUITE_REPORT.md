# Phase 4 — Safe test suite report (2026-11-21)

## 1. Steps before running anything

1. **Static selection.** `python3 phase4/tests/_qwse_test_policy.py plan` read the registry and the modules with
   `ast` only. Result: 247 selected, 15 excluded, no problem. Selection sha256
   `28a342a265b635e17a99c90b550fbd0411b0c181d0bb45ef63ddbae944b26a8c`. After the run, `test_test_policy.py` was adapted to the public tree, which has no root `conftest.py` or `pytest.ini`. Its registry sha256 was re-pinned, so the current selection sha256 is `9f03f8535a483a4cfcaf8e4c02e86fd33901b170051eb7c6e38a97ed31e5b7a2`. The selected and excluded ids are unchanged, and the guard and selector tests (15) were re-run: OK.
2. **Dry collection** of the real directory, with suites built but **no test run**. Both modes were tried:
   - flat (`unittest discover -s tests`, the frozen README command);
   - package (`python -m unittest` from `phase4/`).

   Both started with `QWSE_REAL_TESTS=1` and `QWSE_PRIVATE_SUITE_TEST_REASON_DEV=1` set. In both modes:

   | check | result |
   |---|---|
   | variables after the guard | none left |
   | cases collected | 258 = 247 safe + 10 restricted tests replaced by skip stubs + 1 skipped pseudo-test for `test_moe_capture` |
   | `test_moe_capture` | **not imported** |
   | import errors | none |
3. **Selector tests** (`test_test_policy.py`, 13 tests, synthetic fixtures): all OK. They show:
   - unclassified and stale modules are refused and never executed;
   - restricted modules are never imported, and restricted methods never run;
   - inherited variables are ignored;
   - held-out is never selectable;
   - opt-in needs a category, an authorisation and the confirmed hash, and in this session it stopped at the
     pre-check, so no opt-in run happened;
   - pytest hooks: tested with stand-ins only.

## 2. Command and environment

```bash
QWSE_REAL_TESTS=1 scripts/run_safe_tests.sh
```

- `QWSE_REAL_TESTS=1` was set on purpose, to show that an inherited opt-in is ignored. The wrapper drops it, and the
  runner reported no remaining `QWSE_*` variable.
- **No `--allow` was used.**
- Records: `~/.local/state/qwse/test-runs/20261121T163232Z/` (`selection.json`, `output.log`, `result.json`), private.

## 3. Selection

**Selected: 247 tests.** The exact list is pinned by the selection hash above and is listed in
PHASE4_TEST_INVENTORY §3 (default "in").

**Excluded: 15 tests, none imported or run:**
- `test_moe_capture`: all 5 (not imported);
- `test_reason_dev.TestReasonDev.test_tokens_and_repetition`;
- `test_stream.TestStreamReal.test_real_prune_and_expert_merge` and `TestGraftReal.test_graft_rows_and_rollback_on_real_tensors`;
- `test_dev_sets.TestDevSets`: `test_agent_dev_self_test`, `test_zh_dev`, `test_ctx32k`;
- `test_private_harness.Snapshots.test_real_inventory_is_authorised`;
- `test_reason_dev_private.NativeManifest`: `test_frozen_and_reverified`, `test_drift_detected`,
  `test_private_copies_and_vendored_python`.

## 4. Results

**Ran 247 tests in 1933 s: 241 passed, 3 failures, 3 errors, 0 skipped. Exit 1.**

| module | passed | failed / errors |
|---|---:|---:|
| test (guard) | 2 | 0 |
| test_benchmark_summary | 16 | 0 |
| test_context_lang | 3 | 0 |
| test_core | 10 | 0 |
| test_ctx32k_preflight | 15 | 0 |
| test_dev_sets (safe part) | 3 | 0 |
| test_gguf_patch | 11 | 0 |
| test_gguf_patch_sources | 20 | 0 |
| test_memsample | 2 | 0 |
| test_private_harness | 23 | 0 |
| test_private_records | 23 | 0 |
| test_private_suites_e2e | 2 | 0 |
| test_procmem | 7 | 0 |
| test_reap | 3 | 0 |
| test_reason_dev (safe part) | 4 | 0 |
| test_reason_dev_private (safe part) | 4 | 0 |
| test_router | 6 | 0 |
| test_run_recovery | 3 | 0 |
| test_sandbox | 5 | 0 |
| test_stream (synthetic part) | 4 | 0 |
| test_task_broker | 6 | 0 |
| test_test_policy | 13 | 0 |
| test_thermal_guard | 27 | 0 |
| test_thermal_guard_e2e | 29 | **6** (RunnerPath r1, r3, r4, r5, r6, r7) |

**Cause of the 6 failures (environmental, not a code change).**
- The RunnerPath tests run the production runner path with the **real** k10temp sensor. Its thermal preflight
  refused: "sensor did not change in 3 s (97.75 C): not updating". r3, r6 and r7 then timed out.
- During the run the machine was under an external load: load average 21.5, a `java`/`javac` job of another project
  running for over 2 hours, not started by this session. Tctl sat at 97.25–97.75 °C, constant across samples.
- The test file is unchanged (sha256 `9ec07a20…`). These tests passed in the earlier 242 run.
- The thermal thresholds and the guard were not changed. The tests were not modified to pass.
- The duration (1933 s against about 900 s before) reflects the same load.

**Verdict.** The safe suite **does not pass in this environment**. Criterion 10 is not demonstrated for the 7
RunnerPath tests. They should be re-run when the CPU is idle and below the guard thresholds. The other 240 selected
tests passed, plus RunnerPath r2.

## 5. Confirmation

No restricted category was enabled or executed. In particular:
- no `test_moe_capture`;
- no `tools/` binary (`llama-qwse-moe`, `llama-quantize`, `llama-tokenize`), no `readelf` on `tools/`;
- no GGUF opened, no weights, no inference;
- no network;
- no held-out file read, hashed or imported;
- no benchmark.
