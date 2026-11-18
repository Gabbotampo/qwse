# Phase 4 — reproducible baseline rerun rr1 (original base model only) — INTERIM (2026-11-18 23:00)

- Authorised by the owner on 2026-11-18 (priority G): **original base model only**, frozen DEV suites only, under
  protocol rr1 (`PHASE4_JANAS_REPRODUCIBLE_PROTOCOL.md`).
- **These are baseline measurements, not results of any variant.** C8 and T1-a are not authorised.
- Old baseline files are untouched. New results are in `results/rr1_q36_35b*` and `results/rr1r_q36_35b*`.
- This document is updated when the queue ends (reason-dev and the three re-runs).

**Model:** `Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf`, sha256 `17409d9b…f34b5`, and its `model.jns`
(`da1fc9d1…`), both checked by the run script before the first suite.

**Tools:**
- janas-server and janas-bench at Janas commit `71f65ea` (sha256 in each `<suite>.env.txt`);
- `t0a_measure.py` schema v2 (`fce37fcd…`), `rr1_guard.py`, `run_rr1_baseline.sh`;
- the read-only seed `janas-seed-20261118` (manifest `5e2de857…`), copied fresh for each suite.

**Settings:**
- `--cache 6.1 --keep-memory 0.7 --keep-disk 0 --keep 2 --quality high --no-store`, context 32768;
- `JANAS_WARM=0`; mains power;
- an idle gate before each suite; each suite in its own systemd scope.

**Every suite's engine startup line was checked by the guard:** "expert cache 6.1 GiB" and no warm loading. The
protocol was applied in all suites.

## 1. External-load incident: a browser during the runs

- The user journal shows **LibreWolf** running at 14:58–14:59 and 15:26–17:38. The owner confirmed it had opened by
  mistake.
- Affected:
  - agent-dev-24 seed 1: about 12 of its 72 minutes;
  - seed 2: all of it;
  - code-hard: all of it;
  - the 32k speed run: its first ~1.5 minutes, in the warm-up before the measured rounds.
- **Memory figures of seed 1, seed 2 and code-hard are therefore contaminated** and are not used as references.
  Their scores are reported, but they may have been affected too, through timing.
- **Seed 2 was stopped by the guard** at 16:15:41: MemAvailable stayed below 1 GiB for 60 s (0.99 GiB), after 5 of
  12 episodes, 3 solved. The guard stopped only that suite's own scope.
- **Re-runs queued** with the identical protocol, under new names (nothing overwritten): seed 2 (`qwse-rr1-s2rerun`),
  then seed 1 and code-hard (`qwse-rr1-rerun2`), after reason-dev.

## 2. Results so far

| suite | rr1 | earlier baseline (automatic cache, warm profile, disk-kept states) | status |
|---|---|---|---|
| **janas-bench 32k** (`--prompt 30720 --gen 128 --ctx 32768 --rounds 5 --no-npu`, + `--cache 6.1`) | **decode 6.2 tok/s, prefill 34.7 tok/s** (engine's choice); 8 threads 6.2/34.7; 16 threads 4.8/34.5; cache hits 85.8 % | decode 6.3, prefill 33.9 (cache 6.1 GiB automatic, hits 85.8 %) | **valid** (browser only during warm-up) |
| agent-dev-24 seed 1 | 5/12 | 7/12 | memory contaminated (partly); re-run queued |
| agent-dev-24 seed 2 | stopped after 5 episodes (3 solved) | 5/12 | invalid (external load); re-run queued |
| code-hard-v1 | 11/24 | 10/24 | memory contaminated; re-run queued |
| reason-dev-v1 (runner v2) | running since 22:57 | 19/21/24/35 of 96 | — |

**Memory and time of the valid speed run:**

| quantity | rr1 | earlier |
|---|---:|---:|
| wall time | 19 200 s | 19 352 s |
| system RAM in use, peak | 13.32 GiB | 13.49 GiB |
| system swap growth | 0.57 GiB | 0.62 GiB |
| janas-bench RSS / PSS, peak (single process) | 8.39 / 8.39 GiB | RSS 8.34 GiB |
| janas-bench SwapPss / VmSwap | 0.00 / 0.00 GiB | not measured |
| cgroup `memory.peak` / `memory.swap.peak` (the suite's scope) | 9.52 GB / 0 | not measured |
| MemAvailable minimum (guard) | 1.80 GiB | not measured |
| CPU Tctl during the run (thermal log, 200 samples) | mean 100.4 °C, max 109.4 °C; cores at 3.23 GHz on average | not recorded |

## 3. Reading so far

- **Speed: 6.2 against 6.3 tok/s.** The old 32k run happened to have an automatic cache of exactly 6.1 GiB with the
  same 85.8 % hit rate. The cache size is therefore not a cause of difference here.
  - Possible causes, which cannot be separated: no warm profile and no disk-kept states, both off under rr1;
    thermal state (the CPU is at its 105 °C limit and boosts only to about 3.2 GHz, and temperature was not
    recorded in the old run); run-to-run noise.
  - The 32k decode speed reference for future rr1 comparisons is **6.2 tok/s, under rr1**, with the old 6.3 kept
    as the original Addendum 1 reference. Which one applies to a variant is the owner's decision. Under the
    Addendum's rule (variant ≥ baseline), comparing like with like means rr1 against rr1.
- **The janas-bench process used no swap of its own** (VmSwap 0). The 0.57 GiB of system swap growth came from
  other processes being pushed out, which the old metric could not show.
- **Quality scores move between runs even with identical prompts and seeds:**
  - agent-dev-24 seed 1 samples at temperature 0.6 with a fixed seed: 4 of 12 episodes changed outcome (3 lost,
    1 gained);
  - code-hard is greedy and went from 10 to 11/24.
  - Same model and weights, different runtime configuration: cache size, threads chosen by the tuner, no warm
    profile. Floating-point order changes the logits slightly, and long generations diverge [I].
  - **Consequence:** differences of ±2 on agent-dev-24 or ±1 on code-hard can arise from the runtime alone. That
    matters for the 16/24 and 13/24 targets, and is a strong reason to compare a variant with a baseline measured
    under the **same** protocol (paired, rr1 against rr1).

## 4. Not repeated in rr1 (not in this session's list)

HumanEval DEV, the thinking screen, zh-dev, refusal-dev, ctx32k-dev-v2, the language probes, and janas-bench at
4k/8k/16k.

*To be completed: reason-dev-v1 under rr1; the re-runs of seed 2, seed 1 and code-hard; the final reference table.*
