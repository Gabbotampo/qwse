# Phase 4 — Private harness status (2026-11-21)

**State terms** (kept distinct; several can apply to one component):
- *implemented*: code written and in place;
- *synthetically tested*: passed tests with artificial fixtures;
- *statically verified*: shown from the code, hashes and real copies, without execution;
- *not verified with a real harness*: no real run, because none is authorised;
- *blocked*: cannot be used until the listed decision or work;
- *not authorised*: requires an owner authorisation that has not been given.

| component | state | evidence | open |
|---|---|---|---|
| preventive sandbox (bwrap) | implemented; synthetically tested; statically verified (real configuration probed with a harmless command); not verified with a real harness | FILESYSTEM_SANDBOX_AUDIT; `test_sandbox.py` 5/5; pipeline and 7-suite tests through it | owner decision on the frozen harness's per-program memory cap, skipped without a user bus |
| bench_quality (he_dev, screen, code_hard, zh_dev) | implemented; synthetically tested end to end through the sandbox; statically verified (real snapshot copies, per-suite workspaces, imports); not verified with a real harness | E2E_SYNTHETIC_RESULTS; real workspaces checked | real run not authorised |
| bench_refusal (refusal) | implemented; synthetically tested end to end; statically verified; not verified with a real harness | same | same |
| agent_dev24 | implemented; synthetically tested end to end; statically verified; not verified with a real harness | same | same |
| ctx32k task part (ctx32k_tasks) | implemented; synthetically tested end to end; statically verified; not verified with a real harness | same | same |
| ctx32k token preflight | implemented as a separate component; synthetically tested (11/11); statically verified against the frozen logic and the frozen counts; **equivalence with the frozen runner not demonstrated**; full ctx32k-dev-v2 runner **blocked** | CTX32K_TOKEN_PREFLIGHT_DESIGN | the real tokenizer is unavailable without weights or a download; the owner must decide whether frozen counts are acceptable for the base model; a real-tokenizer comparison is needed for other models |
| reason-dev | designed; DEV/held-out separation statically verified (the runner has no held-out mode; the sealed directory is never copied and is hidden by the sandbox); **blocked** | REASON_DEV_ISOLATION_DESIGN | frozen hashes for `llama-tokenize` and its libraries (owner); gguf-py + numpy vendoring; a public schema for `reason_dev.json`; resume semantics; an execution test |
| thermal guard integration | unchanged code; synthetically tested with sandboxed runs (scope cgroup, orderly stop at 100 °C, no leftovers) | `test_private_harness`, `test_private_suites_e2e`, earlier thermal suites | — |
| sanitiser and publication | unchanged; synthetically tested through the sandboxed pipeline | E2E_SYNTHETIC_RESULTS | — |
| real benchmark runs | **not authorised** | — | a new explicit authorisation |
| C8, T1-a | **not authorised** | — | — |

**Snapshots** (all kept, none rewritten):

| snapshot | description |
|---|---|
| `rr1h-614b91d43aa1f280` | first development format |
| `rr1h-8fa54a217d03b906` | whole-snapshot import plan |
| `rr1h-a2c3dd5cbfb0e1cb` | **current**: same manifest, per-suite plan v2 |

**Verification workspaces** (kept): `isolation-check-1/2/3` and `isocheck-v2-<suite>`.

**Before any real run:**
1. the checks of PHASE4_PRIVATE_HARNESS_OPERATIONS §7;
2. the owner's decision on the per-program memory cap;
3. an authorisation naming the suites.
