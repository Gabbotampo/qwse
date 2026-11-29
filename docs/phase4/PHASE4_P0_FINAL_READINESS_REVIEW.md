# Phase 4 — P0 final readiness review (2026-11-24). P0 is NOT authorised

**Status:**
- Phase 4 stays `OPEN — OUTCOME C`.
- This review formalises the owner's decisions P0-D1 to P0-D5, records the updated procedure and reports the final
  synthetic checks.
- **No model was loaded, no janas-bench or janas-server was started, no benchmark or real thermal test was run.**

## 1. Decisions (registered in `PHASE4_OWNER_DECISION_LOG.md`, appended)

| id | decision |
|---|---|
| P0-D1 | `janas-bench <abs>/model.jns --prompt 4096 --gen 64 --ctx 8192 --rounds 1 --no-npu --cache 6.1` |
| P0-D2 | `~/.local/state/qwse/rr1-runs/<date>_p0-<id>/`, unique per run, 0700, with `sup/`, `work/`, `janas_state/`, `tmp/`, the manifest and the results |
| P0-D3 | `RuntimeMaxSec=1200` on the scope, together with the supervisor's 1200-s monotonic limit |
| P0-D4 | `MemoryMax=11G` on the scope; the event is recorded when it is reached; never raised automatically |
| P0-D5 | the current hashes of the components without a frozen reference are registered as owner-approved fingerprints (`PHASE4_P0_HASH_SNAPSHOT.md`); no frozen manifest is changed |

## 2. Approved hashes and provenance (`PHASE4_P0_HASH_SNAPSHOT.md`)

| component | sha256 | status |
|---|---|---|
| `scripts/rr1_guarded_scope.sh` | `2515c103f8d0b4e3972aa2aeb2513746a87f865b96c3ea06c0f00e0144f98008` | P0-D5 fingerprint (published copy identical, `ba3d4ee`) |
| `scripts/run_rr1_regression.sh` | `eab00e6b2b0e172e36f9de29b83706fdcd86d38c3a86c3bb442c7b1178672504` | P0-D5 fingerprint (published copy identical, `ba3d4ee`) |
| `scripts/qwse_private.py` | `a727d388c953c8e9fa170d305dbe284f2439c6efda56a96efa05a981cf8cb443` | P0-D5 fingerprint (published copy identical, `a6bf818`) |
| `janas-bench` | `69b0e3b642ff9b869a78f32f18208774ab426f22beacafb2bbd6a60e6d5b3a63` | P0-D5 fingerprint (local build; tree `71f65eab…`) |
| `janas-server` (not used) | `a167001e9c4ca3603b94014980820df4e4ce90a2ddcdad062c4d673ebed9b649` | existing reference (rr1 records) — matches |
| `scripts/thermal_guard.py` | `c1ba00a7b1d6785dad3b90d790fcd2c0f43b6e4a37d115ee1c277f39f5b7c6fc` | frozen reference (FROZEN_test-safety-v2/v3) — matches |
| `model.jns` | not computed | reference `da1fc9d1ed25d92f3fea93a44d35c76a2b6ad0d251fc72bc64c8f86f8c48d37d`, checked at P0 start, before loading |

## 3. Final parameters and files

**Parameters:**
- P = 4096, G = 64, C = 8192, R = 1. These satisfy janas-bench's constraint 4096 + 2·64 + 64 = 4288 ≤ 8192.
- `--no-npu --cache 6.1`.
- `XDG_CACHE_HOME=<run>/janas_state` (a seed copy), `JANAS_WARM=0`, `TMPDIR=<run>/tmp`, working directory
  `<run>/work`.
- Scope: `MemoryMax=11G`, `RuntimeMaxSec=1200`.
- Supervisor: `--max-seconds 1200 --grace 30`.

**Files:**

| file | sha256 |
|---|---|
| `docs/phase4/PHASE4_P0_EXECUTION_PROCEDURE.md` (updated; previous `ba654088…` matched before the update) | `8fa4814eab96da847f1f73ec6f086233e0b8f3e22508729f39da029a5a85989e` |
| `analysis/phase4/p0_preparation/p0_supervisor.py` (updated: cgroup memory events, exit code on a signal) | `08c91319d0b586ad48f1d6673ff60b5f6ba0c7e831f83ffe3ce4c040dce935e1` |
| `analysis/phase4/p0_preparation/p0_layout.py` (new: layout and manifest) | `9522765cb7a307c5aff4703127535ca63a02141a30d47d78fb04ee000e17d9cc` |
| `analysis/phase4/p0_preparation/test_p0_supervisor.py` (5 tests added) | `03cbc4a710c69f52a9ac5fd0a45ba9e80001650b937936a73f5a049252f694fd` |

## 4. Procedure, updated (`PHASE4_P0_EXECUTION_PROCEDURE.md`)

**Order:**
1. preflight;
2. hashes, against the snapshot and the authorisation;
3. `model.jns` checked against `da1fc9d1…` **before the scope starts, so before loading**;
4. `qwse_private.py newrun p0-<id>`, then `p0_layout.py prepare` (sub-directories 0700, seed copy verified);
5–8. the frozen wrapper with `-p MemoryMax=11G -p RuntimeMaxSec=1200`, running the supervisor, which runs janas-bench
   with the approved values;
9. exit codes;
10. no residual processes;
11. `p0_layout.py manifest`;
12. diagnostic criteria.

**Consistency checks [V]:**

| pair | consistent? |
|---|---|
| command ↔ Janas CLI at `71f65eab…` | yes: every flag is in the CLI's options list; the ctx constraint holds (test 21) |
| directory ↔ wrapper | yes: the wrapper requires `rr1-runs/<dir>`, which is P0-D2 |
| supervisor ↔ `RuntimeMaxSec` | both 1200 s. Systemd counts from the scope's start, the supervisor from its own start, a moment later. Whichever comes first ends the session |
| `MemoryMax` ↔ supervisor | the OOM event inside the scope is recorded as `memory_limit_event` (test 23) |
| guard ↔ supervisor | the guard governs thermal stops; the supervisor only forwards and records (test 11) |
| recorder ↔ guard | the recorder uses the frozen sensor functions and records only |
| manifest ↔ records | `manifest.json` hashes every record and result file (test 24) |

## 5. Synthetic verification (run3, the only run on the current code)

**Run:**
- 2026-11-24, `nice -n 19 ionice -c3`, Tctl 53 °C at the start, no heavy user job.
- Log `~/.local/state/qwse/p0_preparation_20261124/run3/stdout.log`
  `e8e369f88a1fb7354e3924cc18cd54da4246cb229b9d557e445ef86d4462bad3`; code hashes = §3.
- **"Ran 26 tests in 163.040s — OK".**

**Earlier runs:** run1 (20/21) and run2 (21/21) are kept as history (`PHASE4_P0_SYNTHETIC_VERIFICATION_REPORT.md`).
The supervisor code changed after run2, so **all earlier tests were re-run** in run3 rather than carried over.

| # | check required | test | kind | result |
|---|---|---|---|---|
| 1 | private structure in a test directory | `test_20` | S | ok |
| 2 | permissions 0700 (directories), 0600 (files) | `test_20`, `test_24` | S | ok |
| 3 | P = 4096, G = 64, C = 8192, R = 1 passed unchanged to a simulated command; flags present in the Janas CLI | `test_21` (fake janas-bench records its argv; `git show 71f65eab…:src/bench/main.c` read-only) | S | ok |
| 4 | `RuntimeMaxSec=1200` applied | `test_22` (`systemctl show`: `RuntimeMaxUSec=20min`); `test_16` (the backstop really stops a scope) | I | ok |
| 5 | `MemoryMax=11G` applied; the event recorded when reached | `test_22` (`MemoryMax=11811160064`, also seen by the supervisor inside the scope); `test_23` (event recorded, at a **96M test limit with `MemorySwapMax=0`**; 11G itself cannot be reached synthetically) | I | ok |
| 6 | 1200-s monotonic limit | `test_02`, `test_03`, `test_03b` (fake clock) | S | ok |
| 7 | supervisor ↔ guard | `test_11` (101 °C on the test sensor: wrapper 75, guard intervention, supervisor `external_signal:SIGTERM`, nothing left) | I | ok |
| 8 | reports only in the test directory | `test_12`, `test_13`, `test_24` | S | ok |
| 9 | manifest with hashes | `test_24` | S | ok |
| 10 | no residual synthetic processes | `tearDown` of all 26 tests | S | ok |
| — | regression of the earlier checks | tests 01–17 | S / I | all ok; supervisor load 3.6 % of one core |

**Kinds:**
- **S:** synthetic, the prototype only.
- **I:** the frozen wrapper and guard in their own test-sensor mode, on `qwse-tgtest-*` units with harmless commands.
  This is **not** a test of the guard on the real sensor or under real load.

**Side effects:**
- Transient user units `qwse-thermal-*` / `qwse-tgtest-*` were created; all are inactive.
- The two scopes in the "failed" state (the `RuntimeMaxSec` and OOM tests) were cleared with
  `systemctl --user reset-failed` on those two unit names.
- No system setting was changed.

## 6. Discrepancies and notes

1. **Swap and `MemoryMax`.**
   - P0-D4 sets `MemoryMax=11G` only, as the rr1 scopes had.
   - With swap available, the kernel may swap the scope's memory before an OOM kill. "If reached, the session stops"
     then happens only once RAM and swap pressure trigger the OOM killer.
   - The OOM test needed `MemorySwapMax=0` to force the event.
   - Whether P0 should set `MemorySwapMax` is **not decided**. The procedure does not add it.
2. **What the 20 minutes cover.** The procedure defines them as the whole **guarded session**: everything in the scope,
   that is model loading, warm-up, measurement and recording. They are enforced by systemd from the scope's start and
   by the supervisor.
   - The steps before the scope (preflight, hash checks, the 21-GB `model.jns` read check, setup, and the wrapper's
     fixed cooling wait of up to 900 s) are outside that limit.
   - If the owner intends them to count too, an outer limit would conflict with the wrapper's fixed wait. **To be
     confirmed by the owner.**
3. **No technical block** requiring a change to a frozen component was found.

## 7. Prerequisites

| prerequisite | status |
|---|---|
| decisions P0-D1 to P0-D5 registered | **done** |
| procedure updated and consistent | **done** (§4) |
| hash snapshot | **done** (§2) |
| synthetic verification of the approved parameters | **done** (§5, 26/26) |
| `model.jns` integrity | **pending by design**: checked at P0 start |
| the guard on the real sensor and under real load | **not verifiable without P0** |
| janas-bench's real duration and memory with these values | **not verifiable without P0** |
| owner confirmation of notes 1 and 2 (§6) | **open** |
| an explicit P0 authorisation | **not given** |

## 8. Overall status

**`READY_FOR_OWNER_REVIEW`**

- The procedure is complete for the approved parameters and verified synthetically.
- Two points are noted for the owner's confirmation (§6: swap, and what the 20 minutes cover). Neither blocks a
  review.
- **P0 is not authorised.** It needs a new, explicit owner authorisation, which should name:
  - the run id;
  - the hashes of `p0_supervisor.py` and `p0_layout.py` (§3);
  - the answers to §6.
