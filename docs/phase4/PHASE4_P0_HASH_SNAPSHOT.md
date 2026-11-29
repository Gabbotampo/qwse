# Phase 4 — P0 hash snapshot (P0-D5, 2026-11-24 15:22:56 CET)

**Status:**
- **Identification fingerprints approved by the owner** (decision P0-D5, `PHASE4_OWNER_DECISION_LOG.md`).
- **This is not a frozen manifest.** It does not change `FROZEN_phase4-plan`, `FROZEN_phase4-dev`, the test-safety
  manifests or any other frozen file.
- **P0 is NOT authorised.**
- The P0 procedure checks these values before a run (`PHASE4_P0_EXECUTION_PROCEDURE.md`, step 2).

| component | path | size (B) | sha256 (full) | provenance | commit | reference status |
|---|---|---:|---|---|---|---|
| guarded launch wrapper | `scripts/rr1_guarded_scope.sh` | 9 061 | `2515c103f8d0b4e3972aa2aeb2513746a87f865b96c3ea06c0f00e0144f98008` | project script; byte-identical to the published repository | `ba3d4ee` (qwse-public) | **owner-approved fingerprint (P0-D5)**; no frozen reference |
| rr1 regression runner (not used by P0) | `scripts/run_rr1_regression.sh` | 8 640 | `eab00e6b2b0e172e36f9de29b83706fdcd86d38c3a86c3bb442c7b1178672504` | project script; byte-identical to the published repository | `ba3d4ee` (qwse-public) | **owner-approved fingerprint (P0-D5)**; no frozen reference |
| private-record helper | `scripts/qwse_private.py` | 7 818 | `a727d388c953c8e9fa170d305dbe284f2439c6efda56a96efa05a981cf8cb443` | project script; byte-identical to the published repository | `a6bf818` (qwse-public) | **owner-approved fingerprint (P0-D5)**; no frozen reference |
| janas-bench | `~/janas/bin/x86_64-linux/janas-bench` | 5 879 496 | `69b0e3b642ff9b869a78f32f18208774ab426f22beacafb2bbd6a60e6d5b3a63` | local build (2026-11-06 21:41), Janas tree at the commit on the right; build from that commit consistent, not proven | `71f65eab89f411223baf644ab81dccaa8f84cb5c` (Janas) | **owner-approved fingerprint (P0-D5)**; no earlier reference |
| janas-server (not used by P0) | `~/janas/bin/x86_64-linux/janas-server` | 8 839 928 | `a167001e9c4ca3603b94014980820df4e4ce90a2ddcdad062c4d673ebed9b649` | local build, same tree | `71f65eab…` | **existing reference kept**: the rr1 run records (`results/rr1_q36_35b/*.env.txt`) — matches |
| thermal guard | `scripts/thermal_guard.py` | 30 562 | `c1ba00a7b1d6785dad3b90d790fcd2c0f43b6e4a37d115ee1c277f39f5b7c6fc` | project, frozen | published (qwse-public) | **existing frozen reference kept**: FROZEN_test-safety-v2 and v3 — matches |
| base model (Janas) | `models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns` | 21 167 374 336 | **not computed** (not read) | conversion of 2026-11-14 | — | **existing reference**: `da1fc9d1ed25d92f3fea93a44d35c76a2b6ad0d251fc72bc64c8f86f8c48d37d` (`model.jns.sha256`, rr1 records). Checked at P0 start, before the model is loaded |

**The P0 prototype files** (`analysis/phase4/p0_preparation/`) are listed with their hashes in
`PHASE4_P0_FINAL_READINESS_REVIEW.md` §3. They are project files under review, not fingerprints approved under P0-D5.
