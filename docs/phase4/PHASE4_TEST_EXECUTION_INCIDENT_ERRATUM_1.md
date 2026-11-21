# Phase 4 — Test execution incident, Erratum 1 (2026-11-21)

This erratum complements PHASE4_PRIVATE_HARNESS_STATUS_V2 ("Phase 4 test suite", "Incident") and the test counts
reported in earlier documents and session reports. Those documents are not modified. **Where they disagree with this
erratum, this erratum applies.**

## 1. Description

During full runs of the Phase 4 unittest suite, tests executed operations that the briefs of their sessions did not
authorise. The incident as first reported (the `test_moe_capture` tests) was **incomplete**. The static inventory of
2026-11-21 (PHASE4_TEST_INVENTORY) found further tests.

**Corrected statement.**
- There was unauthorised access to the metadata of two real GGUF files:
  - the 8B `models/working/qwen3-8b-uncensored-Q4_K_M.gguf`, opened with gguf-py for header and tokenizer metadata;
  - the **35B base model**
    `models/candidates/huihui-qwen3.6-35b-a3b-abliterated/Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf`,
    opened by `llama-tokenize` with `vocab_only = true` (tools/tokenize source, line 146): header and tokenizer
    metadata.
- `tools/` binaries were executed: `llama-qwse-moe` and `llama-quantize` on tiny synthetic GGUF files with random
  weights, and **`llama-tokenize`** on the 35B base model.
- Compilers and language runtimes ran reference solutions through the frozen scorer and the agent harness self-test.
- The agent-v1 held-out task modules were imported or hashed. No evidence that their content was inspected, but
  under the policy they are held-out data.

**No evidence of:**
- reading real tensors;
- hashing real checkpoints;
- inference on a real model (the only forward passes were on tiny random-weight models);
- network access;
- access to `benchmarks/sealed/`;
- running a benchmark;
- exposing or publishing any data.

| operation | test(s) | classification |
|---|---|---|
| `llama-qwse-moe` on synthetic GGUF | `test_moe_capture`: 4 tests | unauthorised execution of an external binary; inference on a random-weight model |
| `llama-quantize` on synthetic GGUF | `test_moe_capture`: 3 tests | unauthorised execution of an external binary |
| header and tokenizer metadata of the real 8B GGUF (gguf-py) | `test_moe_capture`: all 5 | unauthorised access to real model metadata |
| **`llama-tokenize -m <35B base GGUF>`** (vocab only) | `test_reason_dev.TestReasonDev.test_tokens_and_repetition` | **unauthorised execution of the reason-dev binary; unauthorised access to the 35B model's metadata** |
| reference solutions via gcc/node/python in bwrap (frozen scorer, agent self-test) | `test_dev_sets`: `test_agent_dev_self_test`, `test_zh_dev`, `test_ctx32k` | unauthorised execution of external toolchains through real harness code |
| import of agent-v1 task modules (held-out) | `test_dev_sets.test_agent_dev_self_test` | held-out access (import; only the ids are used) |
| sha256 of agent-v1 task modules (held-out) | `test_private_harness…test_real_inventory_is_authorised`, `test_reason_dev_private…test_private_copies_and_vendored_python` | held-out access (bytes hashed; content not inspected) |
| `readelf` and `ldconfig` on real `tools/` binaries | `test_reason_dev_private…test_frozen_and_reverified`, `…test_drift_detected` | external tool execution (binary inspection; the binaries were not run) |
| `os.listdir` of the real sealed path inside the sandbox | `test_reason_dev_private…DevIsolationE2E` | **no access**: the path did not exist in the sandbox (asserted). The probe is now `os.lstat` |
| reading real tensors, inference on a real model, 35B weights, network, `benchmarks/sealed/` contents | — | not done |

**The previous session report was wrong.** It stated "no `llama-tokenize` executed, 35B model not involved". Both
statements are false for the runs below. The confirmations "no `tools/` binary executed, no GGUF opened" in the
reports of the sessions containing these runs do not hold either.

## 2. Chronology (local time; end times from the saved logs; no missing timestamp invented)

| when (end) | run | evidence |
|---|---|---|
| 2026-11-20 21:33 | 146 tests | verbose log |
| 2026-11-20 22:56 | 169 tests | verbose log |
| 2026-11-20 23:29 | 185 tests | verbose log |
| 2026-11-21 00:20 | **209** tests | verbose log |
| 2026-11-21 01:44 | **227** tests | verbose log |
| 2026-11-21 11:15 | **247** tests, first unfiltered run of the task-broker session | summary only (non-verbose) |
| — | fix: `reason_dev` test-mode opt-in `QWSE_PRIVATE_SUITE_TEST_REASON_DEV=1` (regression caught by that run) | `scripts/rr1_private_suite.py` |
| 2026-11-21 11:16 | third run, stopped by hand after 84 completed tests | progress dots only |
| 2026-11-21 11:31 | **242** tests: filtered, `test_moe_capture` excluded | verbose log |
| 2026-11-21 | public commits 17575de (orchestrator with the fix), 12ad20d (tests; message notes the exclusion), 66f8267 (STATUS_V2 incident section) | git |
| 2026-11-21 | static inventory; fail-closed policy; this erratum | this commit series |

Logs are kept unchanged in the session's local scratch directory and are not published.

## 3. Counts

**How the "compliant" column is computed:** tests passed, minus tests that did restricted work (by the inventory
classification). All skips were the two `test_stream` real-tensor tests, which need `QWSE_REAL_TESTS=1`.

| run | collected | passed | failed | skipped | excluded | restricted tests executed | restricted reached, not completed | compliant passed |
|---|---:|---:|---:|---:|---:|---|---|---:|
| 146 | 146 | 144 | 0 | 2 | 0 | 9: moe 5, reason_dev 1, dev_sets 3 | 0 | 135 |
| 169 | 169 | 167 | 0 | 2 | 0 | 9 | 0 | 158 |
| 185 | 185 | 183 | 0 | 2 | 0 | 9 | 0 | 174 |
| **209** | 209 | 207 | 0 | 2 | 0 | 10: + test_real_inventory_is_authorised | 0 | **197** |
| **227** | 227 | 225 | 0 | 2 | 0 | 10 | 0 | **215** |
| **247** | 247 | 244 | 1 (`test_blocked_and_real_mode_restrictions`) | 2 | 0 | 13: moe 5, reason_dev 1, dev_sets 3, inventory 2, readelf 2 (inferred) | 0 | **231 (inferred)** |
| third run | 247 | 84 completed | 0 | — | 0 | 4: dev_sets 3, moe TestCapture | 1: moe TestCheckSource (tiny GGUF from the 8B tokenizer, then `llama-quantize`; how far it got is not recorded) | 80 completed |
| **242** | 242 | 240 | 0 | 2 | 5 (moe) | 8: reason_dev 1, dev_sets 3, inventory 2, readelf 2 | 0 | **232** |

**Limits of the evidence.**
- The 247 run left only its summary line (non-verbose). Its restricted tests are inferred: the same code as the 242
  run, plus the five moe tests, which were not among its 2 skips. They are not observed test by test.
- The third run printed only progress dots. Test positions come from the discovery order of the same test set.
- **The original failure was not a moe test.** It was `test_private_harness`
  `test_blocked_and_real_mode_restrictions` (exit 20 instead of 30), the regression fixed afterwards.

**Results kept separate:**
- *Passed technically*: every restricted test that ran passed. Synthetic-data correctness is not in question.
- *Executed outside authorisation*: the restricted executions in the table.
- *Usable as compliant evidence*: the "compliant passed" column only.
- *Excluded from the safe suite from now on*: the 15 restricted tests (PHASE4_TEST_INVENTORY).

**Session scope.** For the 247, third and 242 runs, the session brief explicitly prohibited `tools/` binaries,
`llama-tokenize`, opening GGUF and reading headers. For the 146–227 runs, the exact wording of the earlier briefs was
not re-verified here. Those executions are therefore classified as not demonstrably authorised and are not counted
as compliant evidence. **No earlier full-suite count (146, 169, 185, 209, 227, 242, 247) is a compliant
validation of the whole suite.**

## 4. Prevention

PHASE4_TEST_SAFETY_POLICY:
- categories and an explicit per-test registry pinned to each file's sha256;
- a fail-closed guard on every collection path: unittest flat and package discovery, pytest, the official runner;
- inherited `QWSE_*` variables ignored;
- official command `scripts/run_safe_tests.sh`;
- future opt-in per category, with written authorisation and a confirmed selection hash; held-out never.

Results under the new infrastructure: PHASE4_SAFE_TEST_SUITE_REPORT.
