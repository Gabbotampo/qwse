# Phase 4 — P0 artefact inventory (2026-11-24; observations, not frozen references)

**What this is:** an inventory of the executables and scripts P0 would use, with their current hashes and
provenance.
- **None of these hashes is added to a frozen manifest.** None is an official reference unless the "reference"
  column says so.
- Registering any of them needs a separate owner decision.
- `model.jns` was **not** read; its integrity check is planned only at the start of a future authorised P0.

**Detection time:** 2026-11-24 14:44 CET (sha256 computed with `sha256sum`, size and mtime with `stat`).

| component | path | size (B) | mtime | sha256 (full) | provenance | reference status |
|---|---|---:|---|---|---|---|
| guarded launch wrapper | `scripts/rr1_guarded_scope.sh` | 9 061 | 2026-11-20 22:42:35 | `2515c103f8d0b4e3972aa2aeb2513746a87f865b96c3ea06c0f00e0144f98008` | project script | **no frozen reference.** Secondary evidence: byte-identical to the published repository (`~/Progetti/qwse-public`, last change in commit `ba3d4ee`, 2026-11-20 22:57) |
| rr1 regression runner (not used by P0) | `scripts/run_rr1_regression.sh` | 8 640 | 2026-11-20 22:39:27 | `eab00e6b2b0e172e36f9de29b83706fdcd86d38c3a86c3bb442c7b1178672504` | project script | **no frozen reference.** Secondary evidence: byte-identical to the published repository, commit `ba3d4ee` |
| private-record helper (imported by the guard, the wrapper and the P0 supervisor) | `scripts/qwse_private.py` | 7 818 | 2026-11-20 23:08:01 | `a727d388c953c8e9fa170d305dbe284f2439c6efda56a96efa05a981cf8cb443` | project script | **no frozen reference.** Secondary evidence: byte-identical to the published repository, last change in commit `a6bf818` (2026-11-20 23:30); the same value is pinned in the watcher v2 code (`PIN_CODE`), which is a project record, not a frozen manifest |
| thermal guard | `scripts/thermal_guard.py` | 30 562 | 2026-11-21 18:19:01 | `c1ba00a7b1d6785dad3b90d790fcd2c0f43b6e4a37d115ee1c277f39f5b7c6fc` | project, frozen | **frozen reference: FROZEN_test-safety-v2 and v3 — matches** |
| janas-bench | `~/janas/bin/x86_64-linux/janas-bench` | 5 879 496 | 2026-11-06 21:41:39 | `69b0e3b642ff9b869a78f32f18208774ab426f22beacafb2bbd6a60e6d5b3a63` | local build. Binaries are not tracked by the Janas repository. The tree is at `71f65eab89f411223baf644ab81dccaa8f84cb5c` (commit date 2026-11-04 21:43); the binary is newer than that commit, so it is consistent with a build from it, **not proven** | **no reference** |
| janas-server (not used by P0) | `~/janas/bin/x86_64-linux/janas-server` | 8 839 928 | 2026-11-06 21:42:22 | `a167001e9c4ca3603b94014980820df4e4ce90a2ddcdad062c4d673ebed9b649` | local build, same tree | **reference exists and matches:** the rr1 run records (`results/rr1_q36_35b/*.env.txt`, "janas-server sha256") |
| base model (Janas format) | `models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns` | 21 167 374 336 | 2026-11-14 18:33:33 | **not computed** | conversion of the base GGUF (2026-11-14) | **reference exists:** `da1fc9d1ed25d92f3fea93a44d35c76a2b6ad0d251fc72bc64c8f86f8c48d37d` in `model.jns.sha256` and in the rr1 records. To be checked at P0 start |
| Janas seed state (as in rr1) | `~/QWSE_phase4_state/janas-seed-20261118/` (184 KiB) | — | — | per file in `SEED_MANIFEST.sha256` | rr1 protocol | **reference exists:** the seed manifest, checked by the rr1 runner before every suite |

## P0 prototype files (new; synthetic use only)

The hashes of the prototype files are listed in `PHASE4_P0_SYNTHETIC_VERIFICATION_REPORT.md` §1, at the time of the
verified run.

---

## Update of 2026-11-24 15:22 CET: owner decision P0-D5

- The owner approved registering the current hashes of `rr1_guarded_scope.sh`, `run_rr1_regression.sh`,
  `qwse_private.py` and `janas-bench` as **identification fingerprints** (not a frozen manifest).
- They are recorded in `docs/phase4/PHASE4_P0_HASH_SNAPSHOT.md`.
- **The values are unchanged** from the table above (recomputed at 15:22:56 CET).
- `janas-server` and `thermal_guard.py` keep their existing references (rr1 records; FROZEN_test-safety-v2/v3).
- `model.jns` was not read.

**Prototype files after the final checks** (the hashes of the verified run, run3):

| file | sha256 |
|---|---|
| `analysis/phase4/p0_preparation/p0_supervisor.py` | `08c91319d0b586ad48f1d6673ff60b5f6ba0c7e831f83ffe3ce4c040dce935e1` |
| `analysis/phase4/p0_preparation/p0_layout.py` (new) | `9522765cb7a307c5aff4703127535ca63a02141a30d47d78fb04ee000e17d9cc` |
| `analysis/phase4/p0_preparation/test_p0_supervisor.py` | `03cbc4a710c69f52a9ac5fd0a45ba9e80001650b937936a73f5a049252f694fd` |

The earlier prototype hashes are recorded in `PHASE4_P0_SYNTHETIC_VERIFICATION_REPORT.md` (run2) and stay valid as
history.
