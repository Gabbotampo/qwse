# Phase 4 — Private harness status v2 (2026-11-21)

This replaces the matrix of PHASE4_PRIVATE_HARNESS_STATUS (2026-11-21, v1), which is kept unchanged.

**Evidence levels.** These are kept distinct and never substituted for each other:
- **S**: static analysis (code, hashes, ELF headers, real copies; nothing executed);
- **T**: synthetic tests (artificial fixtures, stand-ins for tools and models);
- **H**: harmless-process tests on the real system: real systemd, real bubblewrap, real thermal guard, with `echo`,
  `sleep` and `cat` as payloads;
- **R**: verification with a real harness (none done);
- **B**: real benchmark (none done, not authorised).

| component | S | T | H | R | B | state | open |
|---|---|---|---|---|---|---|---|
| sandbox (bwrap) | yes | yes | yes | no | no | implemented; adds a runtime-directory bind and private binds inside the hidden repository | real toolchains inside the nested program sandbox unverified |
| task broker | yes | yes (20 cases) | yes: exact cgroup values, slice 11 GiB, thermal stop, guard and broker death | no | no | implemented, active for the 6 suites that run scored programs | equivalence of outcomes for real programs not shown |
| he_dev | yes | yes, E2E with broker | — | no | not authorised | ready for authorisation | — |
| screen | yes | yes, E2E with broker | — | no | not authorised | ready for authorisation | — |
| code_hard | yes | yes, E2E with broker | — | no | not authorised | ready for authorisation | — |
| zh_dev | yes | yes, E2E with broker | — | no | not authorised | ready for authorisation | — |
| refusal | yes | yes, E2E (no broker; no scored programs) | — | no | not authorised | ready for authorisation | — |
| agent_dev24 | yes | yes, E2E with broker | — | no | not authorised | ready for authorisation | — |
| ctx32k_tasks | yes | yes, E2E with broker | — | no | not authorised | ready for authorisation | — |
| reason-dev native dependencies | yes: manifest and freeze, full hashes, closure of 6 libraries, RUNPATH A+B | yes: drift check, closure refusals | — | no (binary never executed) | — | frozen | real loader resolution and Vulkan inside the sandbox |
| reason-dev DEV isolation | yes: no held-out mode; sealed not in the snapshot; snapshot `rr1h-2d991ecff77142a8`; real workspace checked | yes, E2E (explicit test opt-in): sealed path unresolvable, read-only model mount, private tool and libraries | — | no | not authorised | implemented; **real mode blocked (exit 30)** | an authorised execution check (loader, Vulkan, model mount, model hash) |
| reason-dev public schema | yes (`reason_dev/2` from the runner's code) | yes: valid input plus 19 refusal cases | — | no | — | implemented | — |
| ctx32k preflight | yes: spec and freeze, model hash `17409d9b…`, counts `712c1a44…` | yes, 15 tests | — | no | — | implemented for the base model only | per-item prompt hash at the first authorised run; variants need a build manifest |
| ctx32k full runner | — | — | — | no | — | **blocked** | not authorised |
| run recovery | yes (no harness has atomic per-item writes) | yes, 3 tests | — | no | — | full re-run with `--retry-of`; per-item resume **not implemented** | — |
| thermal guard | unchanged | yes | yes, including broker programs | no | — | unchanged | — |
| real benchmarks, C8, T1-a | — | — | — | — | — | **not authorised** | an explicit authorisation |

**Snapshots** (all kept, none rewritten):

| snapshot | description |
|---|---|
| `rr1h-614b91d43aa1f280` | first format |
| `rr1h-8fa54a217d03b906` | whole-snapshot plan |
| `rr1h-a2c3dd5cbfb0e1cb` | per-suite plan v2 |
| `rr1h-2d991ecff77142a8` | **current**: adds reason-dev, native tool, gguf-py, numpy and PyYAML; vendored files per suite |

**Before any real run:**
1. the checks of PHASE4_PRIVATE_HARNESS_OPERATIONS §7;
2. an authorisation naming the suites.

The owner decision on the per-program cap is resolved: the external broker is approved and implemented. Real
toolchains under the broker are verified at the first authorised run, which must stop on any isolation failure.

## Phase 4 test suite (2026-11-21)

**Final run: 242 tests, OK, 2 skipped, 5 excluded** (904 s).
- The 2 skipped are the real-tensor stream tests (`test_stream.TestGraftReal`, `test_stream.TestStreamReal`). They
  need `QWSE_REAL_TESTS=1`, which was not set.
- The 5 excluded are `test_moe_capture.*`. They are run through a filter because they execute `tools/` binaries
  (`llama-qwse-moe`, `llama-quantize`) on tiny random-weight GGUF files. They also open a real local GGUF
  (`models/working/qwen3-8b-uncensored-Q4_K_M.gguf`) to copy its tokenizer metadata. This brief forbids both.
- New this session: 20 tests (broker 6, reason-dev 7, recovery 3, ctx32k final spec 4). None of the earlier tests
  was removed or weakened.

**Incident.** One earlier full run in this session (`unittest discover` without the filter: 247 tests, 1 failure,
2 skipped) did execute those 5 tests. A third run reached the first of them before it was stopped.
- Effect: the two `tools/` binaries above were executed on tiny synthetic models. The 8B GGUF's header and
  tokenizer metadata were read by gguf-py; no weights were hashed or used.
- Not involved: the 35B base model, `llama-tokenize`, any held-out item, any benchmark.
- The earlier sessions' full-suite counts (209, 227) also included these 5 tests.

**Regression caught by the unfiltered run.** The run failed on `test_private_harness`
`test_blocked_and_real_mode_restrictions` (exit 20, expected 30).
- Cause: the orchestrator admitted `reason_dev` in test mode with any synthetic snapshot.
- Fix: the exemption now also needs `QWSE_PRIVATE_SUITE_TEST_REASON_DEV=1`. The existing test is unchanged and
  passes.
