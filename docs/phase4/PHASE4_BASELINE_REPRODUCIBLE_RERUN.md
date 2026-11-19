# Phase 4 — reproducible baseline rerun rr1 (original base model only) — FINAL (2026-11-19)

- Authorised by the owner on 2026-11-18 (priority G): **original base model only**, frozen DEV suites only, under
  protocol rr1 (`PHASE4_JANAS_REPRODUCIBLE_PROTOCOL.md`).
- **These are baseline measurements, not results of any variant.** C8 and T1-a are not authorised.
- Old baseline files are untouched. New results are in `results/rr1_q36_35b*` (the first runs) and
  `results/rr1r_q36_35b*` (the re-runs).
- Thermal log: `results/rr1_q36_35b/thermal.log`.

**Model:** `Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf`, sha256 `17409d9b…f34b5`, and `model.jns` (`da1fc9d1…`),
checked before every run script.

**Settings:**
- `--cache 6.1 --keep-memory 0.7 --keep-disk 0 --keep 2 --quality high --no-store`, context 32768;
- `JANAS_WARM=0`;
- a fresh copy of the read-only Janas seed per suite;
- mains power; idle gate; each suite in its own systemd scope (`MemoryMax=11G`);
- `t0a_measure.py` schema v2 (2 s process sampling).

**The guard checked every engine startup line:** "expert cache 6.1 GiB" and no warm loading. The protocol was
applied in every suite.

## 1. Run log

| run | when | outcome | used as reference? |
|---|---|---|---|
| agent-dev-24 seed 1 | 11-18 14:25–15:37 | 5/12; a browser was open ~12 of 72 min | scores yes (identical to the re-run); memory **no** |
| agent-dev-24 seed 2 | 11-18 15:41–16:15 | **stopped by the guard** (MemAvailable < 1 GiB for 60 s) after 5 episodes; browser open throughout | **no** |
| code-hard-v1 | 11-18 16:20–17:33 | 11/24; browser open throughout | scores yes (identical to the re-run); memory **no** |
| janas-bench 32k | 11-18 17:37–22:57 | valid; the browser was open only in the first ~1.5 min of warm-up | **yes** |
| reason-dev-v1 (runner v2) | 11-18 23:01 – 11-19 18:19 | valid | **yes** |
| agent-dev-24 seed 2, re-run | 11-19 18:23–19:38 | valid | **yes** |
| agent-dev-24 seed 1, re-run | 11-19 19:42–20:51 | valid | **yes** |
| code-hard-v1, re-run 1 | 11-19 20:55–21:01 | **stopped on the owner's request** (an application was to be used); no result | no |
| code-hard-v1, re-run 2 | 11-19 22:01–23:14 | valid | **yes** |

- **External loads, from the user journal:**
  - LibreWolf at 11-18 14:58–14:59 and 15:26–17:38, opened by mistake (owner);
  - Discord at 11-19 20:59–21:57. It overlapped the first code-hard re-run, which was stopped at 21:01 and is not
    used.
- No browser or Discord window overlapped any run marked valid, except the first ~1.5 min of the speed run's
  warm-up.

## 2. Reference values under rr1 (valid runs)

| suite | score | wall | RAM in use, peak (system) | swap growth (system) | Janas RSS / PSS, peak | Janas SwapPss | cgroup `memory.peak` / swap peak | MemAvailable min | CPU Tctl mean / max, mean MHz |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| agent-dev-24 seed 1 (re-run) | **5/12** | 4 151 s | 13.52 GiB | 0.01 GiB | 8.85 / 8.85 GiB | 0.00 | 9.03 / 0.00 GiB | 1.71 GiB | — |
| agent-dev-24 seed 2 (re-run) | **6/12** | 4 500 s | 13.26 GiB | 0.07 GiB | 8.75 / 8.74 GiB | 0.00 | 8.88 / 0.00 GiB | 1.73 GiB | — |
| **agent-dev-24-v1 total** | **11/24** | | | | | | | | |
| code-hard-v1 (re-run 2) | **11/24** | 4 425 s | 13.46 GiB | 0.02 GiB | 8.65 / 8.64 GiB | 0.00 | 8.69 / 0.00 GiB | 1.59 GiB | 94.7 / 104.1 °C, 3 585 MHz |
| janas-bench 32k | **decode 6.2, prefill 34.7 tok/s** (hits 85.8 %) | 19 200 s | 13.32 GiB | 0.57 GiB | 8.39 / 8.39 GiB | 0.00 | 8.87 / 0.00 GiB | 1.80 GiB | 100.4 / 109.4 °C, 3 234 MHz |
| reason-dev-v1 | **19 / 21 / 24 / 34 of 96** at 512/1024/2048/4096; 54/96 unclosed | 69 499 s | 13.84 GiB | 0.00 GiB | 8.80 / 8.79 GiB | 0.00 | 9.11 / 0.00 GiB | 1.36 GiB | 98.3 / 108.8 °C, 3 542 MHz |

- Thermal figures come from the 60 s log. It started at 19:37 on 11-18, so the agent runs have none.
- **No valid run triggered the guard, and no OOM occurred.**

## 3. Comparison with the earlier baseline

The earlier baseline used an automatic cache (5.5–6.1 GiB), the warm profile and disk-kept conversation states.

| suite | earlier | rr1 | difference | attributed to |
|---|---|---|---|---|
| agent-dev-24 seed 1 | 7/12 | 5/12 | 4 episodes changed (3 lost, 1 gained) | runtime configuration (see below), not chance |
| agent-dev-24 seed 2 | 5/12 | 6/12 | 1 changed | same |
| code-hard-v1 | 10/24 | 11/24 | 1 item (`ch_E4`, fail → pass) | same |
| reason-dev-v1 | 19/21/24/35 | 19/21/24/34 | −1 at 4096 | same; very stable |
| 32k decode / prefill | 6.3 / 33.9 tok/s | 6.2 / 34.7 tok/s | −0.1 / +0.8 | not the cache (6.1 GiB in both, same 85.8 % hits); warm profile off, thermal state, noise |
| Janas RSS (server suites) | 7.7–8.6 GiB | 8.6–8.85 GiB | +0.2–0.9 GiB | **cache**: fixed 6.1 GiB against an automatic 5.5–6.0 GiB in the server suites |
| system swap growth | 0.09–2.21 GiB | 0.00–0.07 GiB (0.57 in the speed run) | much lower and steadier | idle gate held; no disk-kept states; and in the old runs the desktop's own state |
| agent-dev-24 wall time | 8 755 / 4 326 s | 4 151 / 4 500 s | seed 1 much shorter | different episode trajectories, not speed |

**Key finding: under rr1 the outcomes are reproducible.**
- The first rr1 run and its clean re-run gave **identical per-episode and per-item outcomes**: seed 1 12/12
  episodes, code-hard 24/24 items. That held even though the first runs had a browser open.
- So, under a fixed runtime configuration, scores do not drift from run to run.
- The changes against the earlier baseline therefore come from the **runtime configuration**: cache size, no warm
  profile, no disk-kept states, and the tuner's thread choices from the seed. These change floating-point order
  and hence the generated text [I], not chance within a configuration.
- **Consequence:** a variant must be compared with the baseline measured under the **same** protocol, i.e. rr1
  against rr1. A difference of a few tasks against the old baseline could be the runtime alone.

**Memory:**
- In every valid rr1 run Janas itself used **no swap**: SwapPss and VmSwap 0, cgroup swap peak 0.
- The small system swap growth came from other processes. In the speed run, 0.57 GiB was pushed out of the desktop.
- The minimum MemAvailable was 1.36 GiB (reason-dev): **the margin with a 6.1 GiB cache is narrow** on this 15 GiB
  laptop. Any other application during a run can cross the 1 GiB guard, as LibreWolf did.

## 4. What can be used as references from now on

- **The rr1 values in §2** are the references for any future comparison under protocol rr1. That requires the same
  seed, settings, power, idle machine, the cooling base on, and no other heavy application.
- The Addendum 1 references (the earlier baseline) stay documented. They were measured under different runtime
  conditions.

**Not decided here (owner's decisions):**
- **Agentic:** rr1 gives **11/24**, against 12/24 earlier.
  - The frozen target is ≥ 16/24, derived from 12. ⌈1.3 × 11⌉ would be 15.
  - The target is not changed here.
- **Coding:** rr1 gives **11/24**, against 10/24 earlier. The frozen target is ≥ 13/24; ⌈1.3 × 11⌉ would be 15.
- **Reasoning protection:** the Addendum 1 minimums (18/20/23/34, hard tier 5/8/8/11) were derived from the earlier
  run. The rr1 run gives 19/21/24/34, with **hard tier 5/8/8/11**, identical to the earlier run.
- **Speed:** rr1 gives 6.2 tok/s, against the Addendum's 6.3.
- Memory references per suite: §2.

## 5. Not repeated under rr1

HumanEval DEV, the thinking screen, zh-dev, refusal-dev, ctx32k-dev-v2, the language probes, and janas-bench at
4k/8k/16k (not in this session's list).
