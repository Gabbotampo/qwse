# Phase 4 — Addendum: official adoption of the rr1 baseline (2026-11-20)

- **Decision by the owner on 2026-11-20.** Documentation only: no weight read, no benchmark, no Janas start, no
  variant.
- **Source of every number:** `PHASE4_BASELINE_REPRODUCIBLE_RERUN.md` (commit `408923f`), checked against the
  published file.
- **Unchanged:** t1a-spec-v1 and v2 (with JSON and freeze hashes), Addendum 1 to v2, the frozen Phase 4 plan, the
  historical baseline reports, the lineage and L1–L3 reports, the benchmarks and their seeds, the adapter,
  `gguf_patch.py` and `t0a_measure.py`.
- This addendum adds decisions. Where it differs from earlier documents for **new** evaluations, it applies.

## 1. rr1 is the official baseline

From now on, rr1 is the reference for every Phase 4 evaluation. The earlier baseline results stay as historical
data and are **not mixed** with rr1 results.

**Reasons:**
- a controlled Janas protocol: expert cache fixed at 6.1 GiB, isolated initial state per suite, no reuse of saved
  conversation states;
- documented run conditions;
- memory and speed collected with the updated tools (`t0a_measure.py` schema v2, cgroup peaks);
- **experimental evidence of reproducibility:** in this configuration, a first rr1 run and its re-run gave
  identical outcomes per episode and per item.
  - Shown for agent-dev-24 seed 1 (12/12 episodes) and code-hard-v1 (24/24 items).
  - It is not claimed for other machines, settings, Janas versions or conditions.

| benchmark | earlier baseline (historical) | rr1 baseline (official) |
|---|---:|---:|
| agent-dev-24-v1 | 12/24 | **11/24** (seed 1: **5/12**, seed 2: **6/12**) |
| code-hard-v1 | 10/24 | **11/24** |
| reason-dev-v1 at 512 | 19/96 | 19/96 |
| reason-dev-v1 at 1024 | 21/96 | 21/96 |
| reason-dev-v1 at 2048 | 24/96 | 24/96 |
| reason-dev-v1 at 4096 | 35/96 | 34/96 |
| 32k decode (janas-bench) | 6.3 tok/s | **6.2 tok/s** |
| 32k prefill (janas-bench) | 33.9 tok/s | 34.7 tok/s |

**Discrepancy noted:** the brief gives the agent-dev seeds as "5/24 and 6/24". Each seed has **12** episodes; the
report has 5/12 and 6/12, total 11/24. The report's figures are used.

## 2. New minimum targets: agentic and coding

The rule is unchanged: target = ⌈baseline × 1.30⌉.

| benchmark | rr1 baseline | **minimum target** |
|---|---:|---:|
| agent-dev-24-v1 | 11/24 | **15/24** (⌈14.3⌉) |
| code-hard-v1 | 11/24 | **15/24** (⌈14.3⌉) |

- **16/24 on agent-dev-24** is kept as a **secondary, more ambitious goal**, not a minimum requirement.
- The earlier targets (≥ 16/24 agentic from 12; ≥ 13/24 coding from 10) are superseded for new evaluations.
  Historical documents are not edited.
- Benchmarks, problems, seeds, scoring and test structure are unchanged.
- **No target has been reached.** No variant has been built or measured.
- The held-out agentic criterion (agent-v1 ≥ 18/24, no regression) is not part of this decision and stays as
  recorded.

## 3. Speed reference

- **Minimum 32k decode for a variant: 6.2 tok/s.**
  - Measured under rr1 with the same command as the baseline: `janas-bench <model.jns> --prompt 30720 --gen 128
    --ctx 32768 --rounds 5 --no-npu --cache 6.1`.
  - The value is the report's "result" line.
- **32k prefill 34.7 tok/s:** a diagnostic reference only, not a binding requirement.
- 6.3 and 33.9 tok/s remain documented as historical measurements.
- **7 tok/s** remains a development goal, not an acceptance threshold.

## 4. Reasoning: thresholds unchanged

| budget | rr1 baseline | minimum, total | minimum, hard tier (24 problems) |
|---|---:|---:|---:|
| 512 | 19/96 | 18/96 | 5/48 |
| 1024 | 21/96 | 20/96 | 8/48 |
| 2048 | 24/96 | 23/96 | 8/48 |
| 4096 | 34/96 | **34/96** | 11/48 |

- The thresholds are those of Addendum 1 to v2, unchanged.
- The comparison is paired by problem and seed: s_i ∈ {0, 1, 2}, `reason_metrics.paired`, the 48 problems as unit.
- The hard tier is the benchmark's own `tier == "hard"`, and the counting rules are the frozen ones.
- No held-out data are used in selection. Reasoning is a protected ability, not a +30 % target.

**Note:**
- The rr1 hard-tier counts are 5/8/8/11, identical to the earlier run. So the hard-tier minimums equal the rr1
  baseline (no loss allowed).
- At 4096 tokens the total minimum (34) **equals** the rr1 baseline (34). Against rr1, no loss is allowed there,
  i.e. D(4096) ≥ 0. At the other budgets one loss is allowed, D(b) ≥ −1.
- This follows from keeping the Addendum's absolute minimums, as instructed. It is recorded so that the asymmetry
  is visible.

## 5. Memory: rr1 references and how to compare

**Acceptance thresholds, unchanged from Addendum 1 §3:**
- peak RAM in use ≤ the equivalent rr1 baseline + 0.5 GiB;
- swap growth ≤ the equivalent rr1 baseline + 0.5 GiB;
- no OOM, kill or crash attributable to the variant.

**What is measured, and what each metric is for:**

| metric (schema v2) | role |
|---|---|
| cgroup `memory.peak` / `memory.swap.peak` of the suite's own scope | **overall impact of the suite** (all its processes, as the kernel accounts them) |
| Janas group: PSS and SwapPss summed over the server and its descendants | the server's own memory; PSS and SwapPss do not double count shared pages |
| single process: RSS, PSS, SwapPss, VmSwap | behaviour of the Janas process itself |
| whole measured command (`tree`) | everything the suite started, for context |
| system RAM in use, system swap growth (schema v1 fields) | system-wide, as in Addendum 1; **never the only measure of Janas's consumption** |

- RSS sums of several processes are not used as totals, because they can count shared pages twice.

**rr1 reference values (valid runs only):**

| suite | system RAM in use, peak | system swap growth | cgroup peak / swap peak | Janas RSS / PSS | Janas SwapPss / VmSwap | MemAvailable min |
|---|---:|---:|---:|---:|---:|---:|
| agent-dev-24 seed 1 (re-run) | 13.52 GiB | 0.01 GiB | 9.03 / 0.00 GiB | 8.85 / 8.85 GiB | 0.00 / 0.00 | 1.71 GiB |
| agent-dev-24 seed 2 (re-run) | 13.26 GiB | 0.07 GiB | 8.88 / 0.00 GiB | 8.75 / 8.74 GiB | 0.00 / 0.00 | 1.73 GiB |
| code-hard-v1 (re-run 2) | 13.46 GiB | 0.02 GiB | 8.69 / 0.00 GiB | 8.65 / 8.64 GiB | 0.00 / 0.00 | 1.59 GiB |
| janas-bench 32k | 13.32 GiB | 0.57 GiB | 8.87 / 0.00 GiB | 8.39 / 8.39 GiB | 0.00 / 0.00 | 1.80 GiB |
| reason-dev-v1 | 13.84 GiB | 0.00 GiB | 9.11 / 0.00 GiB | 8.80 / 8.79 GiB | 0.00 / 0.00 | 1.36 GiB |

**Open point:** the brief names the cgroup as the reference for the suite's overall impact, and keeps Addendum 1's
thresholds. Those thresholds are written on system RAM in use and system swap growth. Here the +0.5 GiB thresholds
stay on those metrics, as written, and the cgroup and process metrics are reported beside them. Whether the
+0.5 GiB margin should also, or instead, apply to cgroup `memory.peak` is the owner's decision. Nothing is relaxed.

**Operating margin, recorded:**
- in the valid rr1 runs Janas used no swap of its own;
- there was no OOM and no guard intervention;
- the minimum MemAvailable was **1.36 GiB**;
- the CPU averaged about 95–100 °C, at about 3.2–3.6 GHz.

**The margin is limited and the configuration is not risk-free.** Future runs:
- no other heavy application at the same time;
- one suite at a time;
- the verified guard (`scripts/rr1_guard.py`) active;
- no automatic reduction of the cache or any other parameter to avoid a stop.

## 6. Adapter cache: off by default (confirmed)

| mode | Qwen3.6 traffic per λ pass | extra memory |
|---|---:|---:|
| cache off (default) | 26.84 GB | none |
| cache on (≥ 1 GiB budget for the reference) | 16.11 GB | ≈ 1 GiB |

Source: PHASE4_T1_NETWORK_IO_ERRATUM_1.

- The cache saves network traffic, but 1 GiB is large against the 1.36 GiB minimum margin seen in rr1.
- It is **not** enabled automatically.
- Using it in a future real build is an explicit decision, and needs a new check of the available memory.
- The adapter code is unchanged.

## 7. The rr1 protocol to preserve

Details in PHASE4_JANAS_REPRODUCIBLE_PROTOCOL.md.
- Janas expert cache `--cache 6.1`; `JANAS_WARM=0`.
- No reuse of conversation states: `--keep-disk 0`, `--keep 2 --keep-memory 0.7`.
- `--quality high --no-store`, context 32768.
- An independent fresh copy of the Janas state per suite, as `XDG_CACHE_HOME`, from the verified seed
  `~/QWSE_phase4_state/janas-seed-20261118`:
  - 14 files, hashes verified, read-only;
  - excluded: `chat_history`, the MCP logs and the `keep-*` directories;
  - the `keep-*` directories held about 13 GB of persistent conversation states, a variability source found while
    preparing rr1.
  - The seed stays local. It is not published, not archived in the repository, and no personal data are copied.
- Mains power; an idle machine; the cooling base on.
- One systemd scope per suite (`MemoryMax=11G`); memory guard `scripts/rr1_guard.py`.
- Measurement with `t0a_measure.py` schema v2, process sampling every 2 s.

## 8. Not yet done: rr1 is not a complete regression evaluation

These DEV suites have **not** been repeated under rr1:
- HumanEval DEV;
- the thinking screen;
- zh-dev;
- refusal-dev;
- ctx32k-dev-v2.

Their earlier results are historical and must not be used as rr1 results. Repeating them needs a separate
authorisation; they were not run.

## 9. Still not authorised

C8, T1-a, any variant, any new benchmark run, held-out runs.
