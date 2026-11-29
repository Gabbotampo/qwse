# Phase 4 — thermal feasibility audit of the DEV evaluations (2026-11-23; read-only)

**Question:** can the DEV suites Phase 4 needs be completed on this PC while the frozen thermal guard is respected?

**Labels:**
- **[V]** verified in a named file or computed here from an existing log;
- **[D]** deduction;
- **[H]** hypothesis.

**What was done:**
- Only existing documents and logs were read.
- `results/rr1_q36_35b/thermal.log` was parsed read-only (sha256 `074723741dda1e444056b2049b9be738b294a8dd008e9a9a5971a374b36cdaf2`)
  to compute times to thresholds and cool-down.
- **No** model, Janas, benchmark, inference, load, test, watcher or system change was run or made.

## 1. Summary

**1. Under the recorded operating conditions, no heavy DEV suite can complete under the frozen guard** [V/D].
- In every rr1 unit the first 60-s sample was already 69–100 °C.
- The first two consecutive samples ≥ 95 °C came **1–3 minutes** after the start (0 min for the speed run).
- The sustained plateau is **97–100 °C**, with isolated samples up to 109.4 °C (§2).
- The guard stops at ≥ 95 °C held for 10 s, or at the first reading ≥ 100 °C, sampling every 2 s.
- **Every suite would be stopped within minutes.** That agrees with `PHASE4_THERMAL_SAFETY_AUDIT.md` §5.

**2. Splitting the suites does not solve this** [V/D].
- The machine cools to about 43–45 °C within 3–4 minutes after a unit.
- **But it is back above 90 °C within about 1 minute of the next load.** Cooling breaks do not lengthen the time
  available before a stop.
- **Resume is not supported:** an interrupted run is never resumed, only fully re-run (`PHASE4_RUN_RECOVERY_POLICY.md`
  §1, §3).
- The shortest heavy unit lasts about 30 minutes (HumanEval DEV, 1 795 s); the longest about 19.3 h (reason-dev,
  69 499 s).

**3. Feasibility therefore depends on different operating conditions** that keep the sustained Tctl clearly below
the stop levels.
- **Whether any non-destructive change achieves that is not known from the data** [D].
- The firmware appears to regulate on temperature: it boosts up to the thermal limit and holds there
  (`PHASE4_THERMAL_SAFETY_AUDIT.md` §3, §6).
- **Better cooling may therefore raise clock speed rather than lower Tctl** [H].

**4. Conclusion: answer 4 of the brief, with answer 3 as its likely form.**
- Feasibility cannot be determined without a controlled test.
- If it is reachable at all, it needs different operating conditions.
- **A test proposal is in §7. It needs a separate authorisation.**

**5. A second conflict follows** [D].
- The rr1 speed reference (6.2 tok/s at 32k) and all rr1 baselines were measured at 95–107 °C with boost on.
- A guard-compliant operating point is likely to run slower.
- Then the 6.2 tok/s threshold, and the comparability of variants with rr1, may need an owner decision (§8).

## 2. Historical thermal data [V]

**Sensor:**
- every value is k10temp **Tctl** of the Ryzen 7 4800H (Tjmax 105 °C);
- logged every 60 s by `scripts/rr1_thermal_log.sh` from `sensors`;
- the `edge` column is the integrated **GPU**, a different sensor, never mixed with Tctl
  (`PHASE4_THERMAL_SAFETY_AUDIT.md` §2–§3).

**Per unit, computed here from `thermal.log` (1 875 samples, 2026-11-18 19:37 → 2026-11-20 11:31):**

| unit | samples (min) | first sample °C | first ≥ 90 °C | first 2 consecutive ≥ 95 °C | first ≥ 100 °C | mean °C | max °C | GPU edge max °C | mean MHz |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| speed_30720 (janas-bench 32k) | 200 | 99.9 | 0 min | 0 min | 3 min | 100.4 | 109.4 | 82 | 3 233 |
| reason_dev | 1 157 | 87.8 | 1 | 1 | 27 | 98.3 | 108.8 | 84 | 3 542 |
| agent_dev24_s2_rerun | 75 | 81.0 | 1 | 1 | 15 | 98.7 | 107.0 | 83 | 3 507 |
| agent_dev24_s1_rerun | 69 | 87.5 | 1 | 1 | 2 | 98.6 | 108.6 | 83 | 3 533 |
| code_hard_dev_rerun (stopped by the user) | 6 | 78.0 | 1 | 1 | — | 94.1 | 98.5 | 83 | 3 606 |
| code_hard_dev_rerun2 | 73 | 79.4 | 1 | 1 | 27 | 94.7 | 104.1 | 85 | 3 585 |
| humaneval_dev | 30 | 69.5 | 1 | 3 | 6 | 96.5 | 103.9 | 82 | 3 648 |
| think_screen | 94 | 82.6 | 1 | 2 | 12 | 97.5 | 105.1 | 84 | 3 664 |
| zh_dev | 37 | 77.1 | 1 | 1 | 9 | 97.5 | 103.1 | 83 | 3 688 |
| refusal_dev | 48 | 82.5 | 1 | 1 | — | 97.7 | 99.0 | 84 | 3 662 |
| ctx32k_dev_v2 | 48 | 83.9 | 1 | 1 | 4 | 100.1 | 106.6 | 81 | 3 176 |

*Times are minutes from the unit's first logged sample, which is up to 60 s after the start.*

**Cool-down after a unit** (the "no unit active" samples, computed here) [V]:
- Tctl falls to **43–45 °C within 3–4 minutes**. The first idle minute reads 56–87 °C.
- The next unit's first sample was 69–88 °C, after the logged gaps.

**Throttling:**
- it cannot be measured: no MSR access, no throttle counters, and AMD does not log SMU throttling to the kernel;
- frequencies stayed at 3.2–3.7 GHz near 98 °C, consistent with temperature-limited boosting
  (`PHASE4_THERMAL_SAFETY_AUDIT.md` §3) [V/I].

**Throughput under these temperatures:**
- 32k decode 6.2 tok/s, prefill 34.7 tok/s (`PHASE4_BASELINE_REPRODUCIBLE_RERUN.md` §2);
- ctx32k prefill 31.7 tok/s (`PHASE4_RR1_REGRESSION_BASELINES_COMPLETE.md` §4) [V].

**CPU, GPU and mixed load:**
- **All logged runs are Janas runs** (CPU, with the iGPU reading prompts), so only the mixed profile was recorded.
- **No CPU-only or GPU-only profile exists.**
- GPU edge maxima were 81–85 °C.
- The iGPU shares the die with the CPU on this APU, so GPU load also heats Tctl [D].

**Not recorded** (and not inferred here):
- package power (PPT), fan speeds, ambient temperature;
- 2-s Tctl under load;
- the length of the isolated peaks.

**Other observations under the guard, all light loads:**
- **F2-A/B/C** (network-bound range reads): Tctl max 66.9, 68.9 and 77.6 °C.
- **F1 S2** was stopped by its guard at 92.8 °C (log row 2026-11-22). The cause of the heat is not recorded in
  the documents consulted here.
- **P5 watcher waiting period:** user builds alone held Tctl at a median 95.8 °C, max 104.5 °C
  (`docs/phase5/pre/PHASE5_PRE_EXECUTION_REPORT.md`, final section).
- **The machine also reaches the stop levels under the user's own workloads,** which a QWSE session cannot
  control [V].

## 3. Suite durations [V, rr1 wall times unless marked]

| suite | unit(s) in rr1 | wall time | source |
|---|---|---:|---|
| agent-dev-24-v1 | 2 units (seed 1, seed 2) | 4 151 s + 4 500 s (about 2.4 h) | BASELINE_REPRODUCIBLE_RERUN §2 |
| code-hard-v1 | 1 | 4 425 s (1.2 h) | same |
| reason-dev-v1 (budgets 512–4096, one unit) | 1 | **69 499 s (19.3 h)** | same |
| janas-bench 32k (speed) | 1 | 19 200 s (5.3 h) | same |
| HumanEval DEV | 1 | 1 795 s | RR1_REGRESSION §4 |
| thinking screen | 1 | 5 687 s | same |
| zh-dev | 1 | 2 220 s | same |
| refusal-dev | 1 | 2 908 s | same |
| ctx32k-dev-v2 | 1 | 2 905 s | same |
| language probes | — | not timed under rr1; T0-a only (10/10) | T0_REPORT §1 |
| T1 screen per variant (agent-dev seed 1 + HumanEval DEV + 20 benign refusals + leakage) | — | about 1.5 h **[estimate]** | TRANSPLANT_PROPOSAL §4 |
| held-out confirmation T3, per finalist | — | about 8–9 h **[estimate]** | TRANSPLANT_PROPOSAL §4 |

**How the durations combine (not summed blindly):**
- Every suite runs in **its own scope**: one at a time, a machine-idle wait, a fresh Janas cache copy
  (`PHASE4_RR1_REGRESSION_BASELINES_COMPLETE.md` §1).
- **No suite shares a session with another, and none can be split inside**, because resume is not supported (§5).
- The full rr1 set is about 117 290 s, roughly **32.6 h** of unit time, and every unit must run without a stop.
- The binding unit is **reason-dev**: 19.3 h in one scope.
- The T1 estimates (1.5 h screen, about 8 h full DEV) predate the Addendum 1 reasoning rule. A full DEV that
  includes reason-dev is about 19 h longer [D].

## 4. Scenarios

| | 1. current conditions | 2. split sessions with cool-down | 3. improved operating conditions |
|---|---|---|---|
| **feasibility** | **No** [V/D]: the stop at 95 °C held 10 s comes 1–3 min into every unit; the first ≥ 100 °C sample 2–27 min in | **No, as specified** [V/D]: (a) re-heat above 90 °C within about 1 min, whatever the cool-down; (b) no resume: an interrupted suite is fully re-run (RUN_RECOVERY_POLICY §1, §3); (c) the smallest natural split is a whole suite or seed (≥ 30 min), far longer than the minutes before a stop | **Unknown** [D]; needs a controlled test (§7) |
| **estimated duration** | not applicable: nothing completes | not applicable | if a guard-compliant point exists, the same wall times or longer (lower clocks) [H] |
| **stop risk** | certain | certain per session | unknown |
| **missing data** | — | 2-s Tctl profile of the first minutes | 2-s Tctl and frequency under the real workload at candidate operating points; whether cooling lowers Tctl or only raises clocks; speed at that point |
| **reliability of the estimate** | high: every heavy unit logged, consistent across 11 units | high for "no", given the no-resume rule | — |

**Scenario 3: candidate non-destructive changes (evaluation only; none applied)**

| change | who could apply it | effect expected | conflicts with project rules |
|---|---|---|---|
| physical checks and cleaning (`PHASE4_THERMAL_HARDWARE_CHECKLIST.md` A/B, `…INSPECTION_GUIDE.md`: U1–U7 not verified except U6a, technician items T1–T6 not verified) | owner / technician | may lower the plateau, **or only raise clocks at the same Tctl** if the firmware regulates on temperature [H] | none |
| cooling-base alignment, room temperature | owner | as above | none |
| a CPU limit on the QWSE scope only (systemd `CPUQuota=` on the run's scope or slice) | project configuration, not OS-global | lower average power and heat [H] | **changes run timing:** the agent harness has wall-time and command time-outs (`benchmarks/agent/harness.py` LIMITS), so outcomes could change; rr1 comparability is lost, so a re-baseline is needed [D] |
| fewer Janas threads (the engine's tuner and its `tuning.txt`) | project runtime setting | as above | changes engine state "that changes measurements" (`PHASE4_JANAS_REPRODUCIBLE_PROTOCOL.md`); same comparability issue [D] |
| CPU boost off, or a governor change | owner only (a global system setting) | likely the largest temperature drop [H] | global system change: owner's decision. The thermal hardware checklist excludes raised limits and undervolting, not lower limits. Speed drops, probably below 6.2 tok/s [H]; re-baseline needed |
| different guard thresholds | **owner decision** (the thresholds are fixed in the frozen code and spec) | — | not proposed here; changing them needs a technical motivation and a new decision. Note: the guard's stop levels sit below the firmware's apparent regulation plateau (97–100 °C under all-core load), which is the root of the conflict [D] |

## 5. Infrastructure [V]

**Hashes checked, nothing modified:**

| file | sha256 | reference |
|---|---|---|
| `scripts/thermal_guard.py` | `c1ba00a7b1d6785dad3b90d790fcd2c0f43b6e4a37d115ee1c277f39f5b7c6fc` | **equal** to FROZEN_test-safety-v2 and v3 |
| `analysis/phase5/pre/p5_thermal_watcher.py` (v2) | `74f1023732904d7204a9105c6d6295e4702104dbf316c1b64cfae5d6615331ce` | **equal** to the value recorded in PHASE5_TECHNICAL_AUDIT_AND_ROADMAP §F2 |
| `analysis/phase5/pre/test_p5_thermal_watcher.py` | `271568f3c4f315b8518f9cf5518a04597a6075eb91c8216af99ab9248f0d1a6a` | **equal** to the same record |
| `scripts/rr1_guarded_scope.sh` | `2515c103f8d0b4e3972aa2aeb2513746a87f865b96c3ea06c0f00e0144f98008` | **not pinned** in any FROZEN manifest or document found |
| `scripts/run_rr1_regression.sh` | `eab00e6b2b0e172e36f9de29b83706fdcd86d38c3a86c3bb442c7b1178672504` | **not pinned**, as above |
| `scripts/qwse_run_status.py`, `scripts/rr1_private_suite.py` | `fd7d2e7d…`, `08bce7a6…` | not checked against a pin |

**Thresholds** are read from the frozen code: `WARN_C = 90.0`, `PERSIST_C = 95.0`, `PERSIST_S = 10.0`,
`IMMEDIATE_C = 100.0`, `INTERVAL_S = 2.0`, `STALE_S = 60.0` (`thermal_guard.py` lines 43–52). They are not duplicated
in any new system.

| capability | status | basis |
|---|---|---|
| orderly stop at the thresholds | **yes** | the guard runs as its own user service; the scope is `BindsTo=` it; it stops exactly the run's transient scope, after name, description and BindsTo ownership checks; SIGKILL only after the stop timeout and a cgroup check (`thermal_guard.py` docstring and `stop()`; THERMAL_GUARD_E2E_VALIDATION §1, §3 at level E with harmless commands) |
| guard failure or crash | **fail-safe**: systemd stops the scope when the guard service ends | thermal_guard docstring; E2E validation |
| partial results kept | **kept as files, not usable**: interrupted runs keep their workspace; no valid public summary is written | RUN_RECOVERY_POLICY §2–§3 |
| safe resume | **not available by design**: per-item resume is not implemented, and the native resume of the agent and reason-dev harnesses is not adopted (non-atomic writes) | RUN_RECOVERY_POLICY §1 |
| interrupted sessions recognised | **yes**: state `interrupted` (exit 24) through `qwse_run_status.py` | RUN_RECOVERY_POLICY §2 |
| no unintended repetition | **yes**: a retry must name the latest attempt (`--retry-of`); published or superseded runs are refused | RUN_RECOVERY_POLICY §3 |
| QWSE process isolation | **yes**: one slice per run (MemoryMax 11G), per-program limits through the task broker | log 2026-11-21; PHASE4_TASK_BROKER_DESIGN |
| user processes protected | **yes**: the guard "never stops a process by name"; it can stop only the one scope that its checks prove belongs to its run (docstring). The P5 watcher v2 signals only its own process group and verified descendants (21/21 synthetic tests) | thermal_guard.py; PHASE5_TECHNICAL_AUDIT_AND_ROADMAP §A2–A3 |
| real heavy run under the guard | **never done**: E2E validation used harmless commands only | E2E validation §1 ("not executed: the runner's top level … real suites") |

**Notes:**
- **The watcher v2 is not the Phase 4 evaluation path.** Its phases are fixed to the three P5-PRE activities.
  Phase 4 suites go through `run_rr1_regression.sh` and `rr1_guarded_scope.sh` with `thermal_guard.py`.
- The watcher was not started.
- The guard's preflight waits up to 900 s for the machine to cool before a scope starts (E2E validation §1, step 2).
- **The preflight does not protect against the re-heat within about 1 minute.**

## 6. Missing data

1. **Tctl at 2-s resolution under the real workload**, especially the first 10 minutes. Without it, the exact time to
   the first stop and the length of the 105–109 °C spikes are unknown.
2. **Package power (PPT) and any throttle indication under load.** Neither was logged.
3. **Fan state** (internal fan invisible to the OS) and **ambient temperature**. Neither was recorded.
4. **Results of the physical checks** (inspection guide U1–U7 except U6a, T1–T6): all not verified.
5. **Behaviour at candidate operating points:** CPU quota, fewer threads, boost off.
   - Their Tctl plateau, their speed, and whether outcomes stay identical, for example greedy determinism and the
     time-outs.
6. **A CPU-only against a mixed CPU+iGPU profile.**
7. Pins for `rr1_guarded_scope.sh` and `run_rr1_regression.sh`. Their current hashes are recorded in §5 but have no
   frozen reference.

## 7. Proposal: controlled thermal test (NOT run; needs a separate authorisation)

**Purpose:** decide whether any operating point keeps a real Phase 4 workload below the guard's stop levels long
enough, and at what speed. It is not a benchmark.

| item | proposal |
|---|---|
| workload | **janas-bench**, short configuration, on the base only. For example a 4 096-token prompt and 64 generated tokens, repeated in rounds. It is the frozen speed tool and the hottest recorded profile (§2). **No DEV, held-out or calibration data** |
| model and files | the existing local `models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns` (sha256 checked against `model.jns.sha256` before the start). No other model, and no variant |
| weight reads | local memory-mapped reads of that file by Janas only. **No network, no download, no conversion** |
| duration | **at most 20 minutes per operating point**, plus at most 15 minutes of passive cool-down observation after each |
| operating points | **P0:** the current conditions (control). Optional, each only if the owner approves it explicitly: **P1** after the physical checks; **P2** with `CPUQuota=` on the test scope only; **P3** with boost off, applied by the owner |
| stop criteria | the frozen thermal guard unchanged (90 / 95 for 10 s / 100 °C, 2 s); plus the 20-minute cap; plus the rr1 memory guard (MemAvailable < 1 GiB for 60 s) |
| processes | only the guarded scope `qwse-…` with janas-bench, launched through the existing `rr1_guarded_scope.sh` path; no tmux, no watcher; the user's processes are untouched, and the test does not start while the user's builds run (preflight plus idle wait) |
| resources | RAM as rr1 janas-bench (about 8.4 GiB RSS); disk: logs only; network: none |
| data collected | the guard's 2-s Tctl record and events; per-core frequency; GPU edge; PPT where hwmon exposes it; tokens/s from janas-bench; time to first warning, first stop and peak; cool-down curve |
| sufficient if | **P0:** a stop within ≤ 5 min confirms the infeasibility of the current conditions. **A candidate point is promising only if** it runs 20 minutes with no stop, its 99th-percentile Tctl is ≤ 92 °C and no reading is ≥ 97 °C (margin for the spikes seen in §2). Its decode speed is then compared with 6.2 tok/s |
| not sufficient for | declaring any suite feasible. A promising point would next need a **pilot of the shortest full suite** (HumanEval DEV, about 30 min) under the guard, with its own authorisation, before any 19-h reason-dev run |
| recovery | on a stop, the guard ends the scope; nothing is resumed; a 15-minute idle observation; any operating-point change is reverted by the owner. **Results are diagnostics, not baselines** |

## 8. Operational recommendation [D]

1. **Do not authorise C8, T1-a or any evaluation run yet.** Under current conditions every heavy DEV unit would be
   stopped within minutes, and a stopped unit is lost (no resume).
2. **First:** the owner's physical checks (U1–U7). Optionally the technician's items. They need no software
   authorisation.
3. **Then authorise the controlled test of §7**, P0 first. Add P1–P3 only as the owner chooses.
4. **Expect a policy decision if a guard-compliant point is slower.** The owner would then decide:
   - re-baselining rr1 under the new operating conditions (about 32.6 h of unit time; agentic, coding, reasoning
     and speed references would change);
   - **or** a technically motivated change to the guard's thresholds, through a new decision;
   - **or** accepting that Phase 4 evaluations cannot run on this machine as it is.
5. **Pin `rr1_guarded_scope.sh` and `run_rr1_regression.sh`** in a manifest before any real guarded run, through a
   separate decision.

## 9. Next step that requires authorisation

- **The controlled thermal test, P0, as specified in §7**, with its scope, cap and data list.
- No other step is proposed until its results are known.
- C8, T1-a, T1-full, REAP, T3, M1 and E0–E9 stay not authorised (P4-OD-1, P4-OD-3).

---

## Annex — files consulted (read-only)

**Phase 4 documents:**
- `PHASE4_THERMAL_SAFETY_AUDIT.md`, `PHASE4_THERMAL_GUARD_SPEC.md` (via the guard's docstring),
  `PHASE4_THERMAL_GUARD_E2E_VALIDATION.md`;
- `PHASE4_THERMAL_HARDWARE_CHECKLIST.md`, `PHASE4_THERMAL_HARDWARE_INSPECTION_GUIDE.md`;
- `PHASE4_RUN_RECOVERY_POLICY.md`, `PHASE4_TASK_BROKER_DESIGN.md` (via the log row);
- `PHASE4_RR1_REGRESSION_BASELINES_COMPLETE.md`, `PHASE4_BASELINE_REPRODUCIBLE_RERUN.md`, `PHASE4_T0_REPORT.md`;
- `PHASE4_TRANSPLANT_PROPOSAL.md` §4, `PHASE4_JANAS_REPRODUCIBLE_PROTOCOL.md`, `PHASE4_DECISION_LOG.md`,
  `PHASE4_COMPLETION_AUDIT.md`.

**Logs and records:**
- `results/rr1_q36_35b/thermal.log` (`07472374…`, parsed read-only) and the directory listing of
  `results/rr1_q36_35b/`.

**Code, read and hashed (§5):**
- `scripts/thermal_guard.py`, `scripts/rr1_guarded_scope.sh`, `scripts/run_rr1_regression.sh`;
- `analysis/phase5/pre/p5_thermal_watcher.py` and its test;
- `benchmarks/agent/harness.py` (LIMITS).

**Other:**
- `FROZEN_test-safety-v2.sha256`, `FROZEN_test-safety-v3.sha256`;
- `docs/phase5/pre/PHASE5_PRE_EXECUTION_REPORT.md`, `docs/phase5/research/PHASE5_TECHNICAL_AUDIT_AND_ROADMAP.md`;
- `claude.md` (search only).
