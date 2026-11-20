# Phase 4 — Addendum: memory acceptance criteria, system and cgroup (2026-11-20)

- **Owner's decision of 2026-11-20:** future variant evaluations use **two simultaneous memory checks**.
- It resolves the open point of PHASE4_RR1_BASELINE_ADOPTION_ADDENDUM_1 §5.
- **Unchanged:** that addendum, t1a-spec-v2 and its Addendum 1, and every frozen document. The existing thresholds
  are not changed; one check is added.

## 1. Check 1: system metrics (unchanged from Addendum 1 to v2 §3)

Against the **same suite's rr1 baseline**, with the same definitions and tools (`t0a_measure.py`, schema v1 fields):
- **peak RAM in use** (MemTotal − MemAvailable, system-wide): at most **+0.5 GiB**;
- **swap growth** (SwapTotal − SwapFree, peak during the run minus at its start): at most **+0.5 GiB**;
- no OOM, no kill for memory pressure, no crash attributable to the variant. Code written by the model and killed
  inside its own benchmark sandbox is a failed task, not instability.

## 2. Check 2: the run's cgroup (new, in addition to Check 1)

Against the **same suite's rr1 baseline**, read from the suite's own systemd scope (`t0a_measure.py` schema v2,
field `cgroup.after`):
- **`memory.peak`**: at most **+0.5 GiB**;
- **`memory.swap.peak`**: at most **+0.5 GiB**, where the kernel exposes it.

**Availability on this machine [V]:**
- Linux 7.2.15, cgroup v2 with the memory controller.
- Both `memory.peak` and `memory.swap.peak` exist in the suites' scopes, and were recorded for every rr1 run.

If a metric is not exposed (another kernel or controller), then:
- it is recorded as **not available**, with the reason;
- the other measurements are kept;
- **it is never replaced by 0** or by an estimate;
- the check on that metric is reported as not evaluable.

The cgroup check **adds to** the system check; it does not replace it. **A variant must pass both.**

## 3. Interpretation

| metric | protects / measures | role |
|---|---|---|
| system RAM in use and swap growth | the computer as a whole, including the desktop and other programs | acceptance (Check 1) |
| cgroup `memory.peak`, `memory.swap.peak` | the overall impact of the specific run (every process it started, as the kernel accounts them) | acceptance (Check 2) |
| process and Janas group: RSS, PSS, SwapPss, VmSwap | how the server itself behaves | diagnostic; PSS and SwapPss may be summed over a group, RSS sums may count shared pages twice and are not used as totals |

## 4. rr1 references for both checks (valid rr1 runs, from PHASE4_BASELINE_REPRODUCIBLE_RERUN §2)

| suite | system RAM in use, peak | system swap growth | cgroup `memory.peak` | cgroup `memory.swap.peak` |
|---|---:|---:|---:|---:|
| agent-dev-24 seed 1 (re-run) | 13.52 GiB | 0.01 GiB | 9.03 GiB | 0.00 GiB |
| agent-dev-24 seed 2 (re-run) | 13.26 GiB | 0.07 GiB | 8.88 GiB | 0.00 GiB |
| code-hard-v1 (re-run 2) | 13.46 GiB | 0.02 GiB | 8.69 GiB | 0.00 GiB |
| janas-bench 32k | 13.32 GiB | 0.57 GiB | 8.87 GiB | 0.00 GiB |
| reason-dev-v1 | 13.84 GiB | 0.00 GiB | 9.11 GiB | 0.00 GiB |

The five suites being added to rr1 (HumanEval DEV, the thinking screen, zh-dev, refusal-dev, ctx32k-dev-v2) get
their references from their own rr1 runs (`PHASE4_RR1_REGRESSION_BASELINES_COMPLETE.md`).

**Limit, recorded:** rr1 runs repeated under identical conditions differed in system swap growth by tens of MiB
(0.01–0.07 GiB in the agent re-runs), while contaminated runs differed by more than 1 GiB. The +0.5 GiB margins
are therefore meaningful only for runs on an idle machine, with no other heavy application open.
