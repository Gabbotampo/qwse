# Phase 4 — decision log (continuation of the frozen PHASE4_DECISIONS.md)

`PHASE4_DECISIONS.md` (2026-11-14) is part of the frozen Phase 4 plan (`FROZEN_phase4-plan.sha256`) and is not
edited. Later owner decisions were recorded where they were taken:
- PHASE4_TRANSPLANT_PROPOSAL §8;
- PHASE4_T0C2_T0B §1 and §6;
- the authorisation sections of the T1 documents.

This log indexes them and records new ones. It does not change the frozen plan.

| date | decision | recorded in |
|---|---|---|
| 2026-11-15 | AgentWorld expert transplant as Phase 4 direction; agent-dev-24-v1; T0-a; methodology approved as research direction; λ ∈ {0.5, 1.0} | PHASE4_TRANSPLANT_PROPOSAL §8 |
| 2026-11-16 | ctx32k-dev-v2 approved; criteria (agent-dev-24 ≥ 16/24, held-out ≥ 18/24); 0/20 correct refusals recorded as a safety limitation | PHASE4_T0C2_T0B §1 |
| 2026-11-16 | AgentWorld BF16 download; code-hard-v1 (coding target ≥ 13/24); Q8_0 for modified tensors, unchanged tensors byte for byte, Q6_K experimental | PHASE4_T0C2_T0B §6 |
| 2026-11-16 | REAP convention corrected: **A = Qwen3.6 → REAP → transplant, B = transplant → REAP recomputed**; disk strategy **S1** | PHASE4_T1_PREP_RESULTS §1, PHASE4_TRANSPLANT_PROPOSAL §8.8 erratum |
| 2026-11-17 | I0 (read only) authorised and passed; t1a-spec-v1 frozen | PHASE4_T1_SPEC_FROZEN.md |
| 2026-11-17 | lineage audit (read only): the current formula is not validated as an AgentWorld delta | PHASE4_AGENTWORLD_LINEAGE_AUDIT.md |
| 2026-11-17 | L1–L3 on Qwen3.5-35B-A3B-Base authorised and done | PHASE4_AGENTWORLD_BASE_INSPECTION_L1_L3.md |
| **2026-11-17** | **Outcome of L1–L3 accepted. F-B adopted (documentation): W' = W_base + λ(W_AW − W_Q36), described as an interpolation towards AgentWorld's expert weights. Plain F-A discarded. Orthogonalised F-A not implemented (unselected theoretical option). V2 kept as pertinent to F-B, within its sample and synthetic conditions. λ unchanged. T1-a not authorised. C8 not authorised.** | PHASE4_T1_SPEC_ERRATUM_1.md, PHASE4_T1_SPEC_V2.md (t1a-spec-v2) |
| **2026-11-17** | **T1 acceptance criteria (Addendum 1 to t1a-spec-v2).** Reasoning is protected, with no gain required: on reason-dev-v1, paired by problem, D(b) ≥ −1 at each budget (minimum 18/20/23/34 of 96 at 512/1024/2048/4096) and no loss on the hard tier (≥ 5/8/8/11 of 48). Memory relative to the same suite's baseline: RAM-in-use peak ≤ +0.5 GiB, swap growth ≤ +0.5 GiB, no OOM, kill or crash. Speed at 32k ≥ 6.3 tok/s with the baseline's janas-bench command; 7 tok/s remains the goal, not a threshold. The frozen absolute rows stay documented as the initial requirements. **Also authorised: the `gguf_patch` donor/reference adapter, synthetic tests only.** | PHASE4_T1_SPEC_V2_ADDENDUM_1.md |
| 2026-11-18 | **Network I/O Erratum 1:** the specifications' ≈ 16.1 GB per λ pass assumes the adapter's row cache is on (budget ≥ 1 GiB for the reference); without it ≈ 26.8 GB per pass. The cache stays off by default; its use is an explicit owner decision at build time. Specifications unchanged. | PHASE4_T1_NETWORK_IO_ERRATUM_1.md |
| **2026-11-20** | **rr1 adopted as the official Phase 4 baseline** (earlier baselines kept as historical, not mixed). Minimum targets: **agent-dev-24-v1 15/24** and **code-hard-v1 15/24** (⌈11 × 1.30⌉); 16/24 agentic as a secondary goal. 32k decode minimum **6.2 tok/s** (rr1 janas-bench command); prefill 34.7 tok/s diagnostic only; 7 tok/s remains a development goal. Reasoning thresholds unchanged (18/20/23/34 of 96, hard tier 5/8/8/11). Memory: rr1 references per suite; Addendum 1 thresholds unchanged; cgroup and per-process metrics recorded. Adapter cache stays off by default. Not yet under rr1: HumanEval DEV, thinking screen, zh-dev, refusal-dev, ctx32k-dev-v2. C8 and T1-a still not authorised. | PHASE4_RR1_BASELINE_ADOPTION_ADDENDUM_1.md |
| **2026-11-20** | **Memory acceptance: two simultaneous checks.** Check 1 (unchanged): system RAM-in-use peak and system swap growth ≤ same-suite rr1 + 0.5 GiB, no OOM/kill/crash. Check 2 (added): the run's cgroup `memory.peak` and `memory.swap.peak` (where exposed; never replaced by 0) ≤ same-suite rr1 + 0.5 GiB. A variant must pass both. Process/group RSS, PSS, SwapPss, VmSwap remain diagnostic. | PHASE4_RR1_MEMORY_CRITERIA_ADDENDUM_1.md |
| **2026-11-20** | **Thermal guard mandatory for heavy rr1 sessions** (owner's brief "Thermal Safety Audit and Automatic Thermal Guard"). Sensor: k10temp Tctl on the Ryzen 7 4800H (Tjmax 105 °C, AMD), no driver offset; no other sensor accepted. Thresholds (owner's, fixed in code): ≥ 90 °C warning, ≥ 95 °C for ≥ 10 s orderly stop, ≥ 100 °C immediate orderly stop; 2 s sampling; missing/stale/invalid readings stop or refuse. The guard runs as its own user service and the scope is BindsTo= it. Launch path `scripts/rr1_guarded_scope.sh`; `run_rr1_regression.sh` uses it, the four historical one-shot runners refuse to run. Audit finding: historical rr1 plateau 97–100 °C (60-s samples, max 109.4 °C isolated), so under those cooling conditions every heavy suite would be stopped within minutes. No target, threshold of acceptance, benchmark or result changed. C8 and T1-a still not authorised. | PHASE4_THERMAL_SAFETY_AUDIT.md, PHASE4_THERMAL_GUARD_SPEC.md, PHASE4_THERMAL_GUARD_TESTS.md |

Open items:
1. ~~the reasoning protection rule for T1~~ (Addendum 1);
2. ~~how the frozen memory and speed rows apply~~ (Addendum 1). Still open: baseline swap-growth variability exceeds
   0.5 GiB between comparable runs, and Janas's expert-cache auto-sizing changes between runs (Addendum 1 §3, gaps);
3. the `gguf_patch` adapter: authorised on synthetic data, 2026-11-17; **done**, 11/11 synthetic tests (PHASE4_GGUF_PATCH_ADAPTER.md). C8 and T1-a still not authorised.
