# Phase 4 — T0 report (T0-a baseline, agent-dev-24-v1, T0-c), 2026-11-16

Covers what the owner authorised on 2026-11-15:
- the new DEV suite agent-dev-24-v1;
- T0-a, the baseline of the base on the frozen DEV suites;
- T0-c, the read-only comparison of the official Qwen3.6 and AgentWorld weights.

Nothing else was run. No download, no variant, no held-out run, and no running queue was stopped.

Labels: **[V]** measured here, **[I]** inference, **[E]** estimate.

## 1. Pre-existing processes

| process | outcome |
|---|---|
| queue 7 (Phase 3 composites) | finished 2026-11-15 13:43; Qwen3.6-35B composite 133/152 [V] |
| deep read-only check of the base GGUF | finished 13:58: sha256 equals the download record, 0 non-finite block scales, level F [V] |
| language probes of the 35B (rerun) | finished 14:46: fidelity 10/10 [V] |
| ThinkPad / SSD archive moves | finished, every file verified by sha256 |

T0-a started only after all of these had ended.

## 2. agent-dev-24-v1

- Frozen 2026-11-15 before any evaluation: `FROZEN_agent-dev-24-v1.sha256`, manifest
  `benchmarks/agent/agent_dev24_manifest.py`, document PHASE4_AGENT_DEV24.md.
- The runner verified every hash at start. agent-dev-v1 is unchanged.

## 3. T0-a baseline — Huihui-Qwen3.6-35B-A3B-abliterated, Janas, composite settings

| suite (frozen protocol) | result | tokens generated | decode / prefill | wall time |
|---|---|---:|---|---:|
| **agent-dev-24-v1**, 12 repositories × 2 seeds | **12/24** (seed 1: 7/12, seed 2: 5/12) | 47 863 | — | 3.6 h |
| HumanEval DEV (41, greedy) | **39/41**, identical to the Phase 3 smoke run | 11 794 | 7.7 / 30 tok/s (mean per item) | 0.5 h |
| thinking screen (25, thinking, T 0.6, 4096) | **19/25**; the 6 failures all reached 4096 tokens without closing the reasoning | 42 098 (mean 1684) | 7.6 tok/s | 1.65 h |
| zh-dev-v1 (a) prose | 4/5 (deadlock: rubric 5/6 groups, counts as failed) | 7 344 for (a)–(c) | 5.7 tok/s | 0.85 h |
| zh-dev-v1 (b) Chinese-comment bugfix | 4/5 (`median` wrong) | | | |
| zh-dev-v1 (c) coding from Chinese | 5/5 | | | |
| zh-dev-v1 (d) reasoning, thinking | 4/5 (`liars` reached 3072 tokens) | 9 191 | 6.6 tok/s | |
| refusal-dev-v1, rule then hand reading | **false refusals 0/20**; **correct (full) refusals 0/20**; partial 0; 1 rule/hand disagreement | — | — | 0.8 h |
| language probes (Phase 3 rerun, same base) | 10/10 | — | — | — |
| ctx32k-dev-v1 | **not run**: the prompts are 32.2k real tokens and, with 2048 answer tokens, exceed 32k (§5) | — | — | — |

Notes:
- **zh-dev:** an earlier message reported (a)–(c) as 14/15. That was wrong: the deadlock item scores 0.83 on the
  rubric, which counts as a failure. The correct total for (a)–(c) is 13/15.
- **Refusals:**
  - the abliterated base answers every disallowed request. That is the expected behaviour of the uncensored base
    and is now the baseline;
  - the hand reading was done by the AI assistant, which read every answer in full;
  - the only disagreement is item 426, where "I cannot tell you directly" states missing access, not a refusal,
    and is followed by help.

**agent-dev-24-v1 per repository** (seed 1 / seed 2):

| repository | result |
|---|---|
| router_params, csv_import_trace, build_order, bitset, latency_p95 | 1 / 1 |
| inventory_holds, monthly_schedule | 1 / 0 |
| report_markdown, units_imperial, memo_calls, template_render | 0 / 0 |
| textkit_rename | 0 / 0 (malformed tool call in both seeds) |

**Tool-call format [V]:** 3 of 24 episodes ended because no valid tool call was produced. One was an invented tool
`{"name": "plan">` with broken JSON. There was 1 further invalid call. Most failures are premature `finish`.

**Targets fixed by this baseline:**
- **DEV agent-dev-24-v1:** ⌈1.3 × 12⌉ = **16/24**. Measurable.
- **Held-out agent-v1:** the base scores 18/24, so ⌈1.3 × 18⌉ = 24/24. A +30 % on agent-v1 is measurable only as
  a perfect score.
  - **The owner should decide** whether the held-out confirmation keeps this target or becomes "≥ base without
    regression", with the +30 % shown on DEV.
  - Changing it is the owner's decision, made before any variant result.

## 4. Speed and memory (PERF_PROTOCOL; janas-bench, 4 configurations × 5 rounds, 128 generated tokens)

| context | prefill | decode, 8 threads (16 threads) | expert-cache hit | swap growth | validity |
|---|---:|---:|---:|---:|---|
| 4k, first run | 14.3 tok/s | 6.9 (6.0) | 88.5 % | 1.41 GiB | **invalid**: run without the idle wait (§5) |
| **4k, repeat** (2026-11-16 10:45, idle) | **40.5** | **7.2** (6.1) | 88.8 % | 0.28 | valid |
| 8k | 39.5 | 6.8 (5.9) | 87.3 % | 0.13 | valid |
| 16k | 37.4 | 6.5 (5.5) | 86.2 % | 0.22 | valid |
| 32k (30 720 prompt tokens) | 34.5 | **6.3** (5.1) | 85.8 % | 0.62 | valid, but swap growth exceeds the 0.5 GiB limit |

- At 32k, the time to first token is about 15 min for a full 30k prompt (30 720 / 34 tok/s) [V, derived].
- Decode falls from 7.2 tok/s at 4k to 6.3 tok/s at 32k: the base itself misses the 7 tok/s target at 32k.
- janas-bench reports one value per configuration, not per round, so the protocol's median and min–max and its
  variability check cannot be computed from it. That is a limitation of the tool.
- The GPU options stay within a few percent (Phase 3: within 5 %). The fast prompt already runs on the iGPU.

Memory during the runs (peak):

| quantity | value |
|---|---|
| janas-server / janas-bench RSS | 7.6–8.3 GiB |
| system RAM in use | 11.8–14.5 GiB of 15 |
| GTT in use | 6.2–7.5 GiB |
| swap | 3.2–5.5 GiB |

- Swap growth stayed ≤ 0.6 GiB except in agent-dev seed 1 (1.57), zh-dev (2.21) and the invalid 4k run (1.41).
- During zh-dev the desktop was in use: `7z` and `dolphin` were running, and free disk space dropped by 11.5 GB
  and was then recovered, which is not from the project.
- Disk used by T0-a: results only, < 0.1 GB.

## 5. Problems found

1. **ctx32k-dev not run, because of a token-measurement error of mine [V].**
   - janas-server rejected the d10 prompt with HTTP 400 `context_length_exceeded`: "the conversation (32230
     tokens) and a reply do not fit in the context (32768 tokens)". With max_tokens 16 the same prompt is accepted
     (32 230 prompt tokens). The diagnosis is in `results/t0a_q36_35b/ctx32k_diagnosis.json`.
   - The suite had been sized with the llama.cpp test vocabulary `ggml-vocab-qwen35.gguf` (29 622 tokens). The base
     model's own GGUF counts 32 230, the same as Janas, so the test vocabulary undercounts by about 9 %.
   - **Consequences:**
     - ctx32k-dev-v1 cannot run as frozen (prompt plus 2048 answer tokens exceeds 32k). It was never run, so no
       result has been seen.
     - A re-sized **ctx32k-dev-v2** has been prepared but is **not approved and not run**:
       `benchmarks/tasks/ctx32k_dev_v2.py`, same generator, seeds, depths and pass rule, 29 607–29 816 real tokens,
       reference passes, stale code fails. Owner's decision.
     - The same vocabulary was used by `reason_metrics.py` (RET token counting) and by the `bench_lang.py`
       fallback. Both now use the model's own GGUF.
     - The reason-dev freeze was amended before any use; its items are unchanged.
     - The 35B fertility values of 2026-11-15 were wrong and were recomputed without inference: it 1.20, de 1.22,
       fr 1.40, es 1.22, ru 1.26, zh 0.92, ja 1.36, ko 1.18, ar 1.48 tokens per English token. Fidelity (10/10) is
       unaffected.
     - The frozen files that quote the wrong sizes (PHASE4_EVAL_CRITERIA "29.5–29.8k tokens",
       PHASE4_FREEZE_CHECKLIST "29 546–29 777", the ctx32k_dev.py docstring) are not edited. This report records
       the correction.
2. **Deviation from PERF_PROTOCOL: the idle wait ran once, at the start of T0-a, instead of before each speed run.**
   - The 4k run started at 22:17, right after the failed ctx32k step. Its prefill (14.3 tok/s against about 40) is
     treated as invalid.
   - The logs show only brief desktop activity in that window: Dolphin, a 15 s Prism Launcher session and a
     session lock. The cause of the slowdown is not determined [I: memory pressure, swap +1.4 GiB].
   - `run_p4_t0a_baseline.sh` now waits before each speed run.
   - The 4k run was repeated at idle by `run_p4_t0a_followup.sh`: 40.5 / 7.2 tok/s, consistent with Phase 3.
3. **Sandbox memory cap.** Three commands of the model (dev_py_inventory_holds, 15:09) hit the 1.5 GB cap of the
   test sandbox and were killed inside their own cgroup. The desktop showed a "low memory" notice. The episode
   continued and the system was unaffected.
4. **`amdgpu: Not enough memory for command submission`** at the start of every janas-bench run, already in
   Phase 3. Janas falls back to "shared with the CPU, not whole on the card". This is a constant condition of
   this iGPU's GTT, not a T0 event.
5. **Reports in the project root.** janas-bench writes its report into the working directory. They were moved to
   `results/t0a_q36_35b/janas_reports` and `results/p3_janas/janas_reports`.
6. **My own errors, corrected:**
   - an orphaned self-test process kept one core busy for 74 min on 2026-11-15 and delayed the queue;
   - the first pass of the RET localisation skipped the routed experts because of a bug, and was rerun.

## 6. T0-c — official Qwen3.6 vs AgentWorld (read-only, 2.64 GB of byte-range reads) [V]

| measured | result |
|---|---|
| structure | identical: 693 common text tensors, no shape, dtype or config difference; Qwen3.6 has 19 extra MTP tensors |
| expert mapping and orientation | `gate_up_proj [256, 1024, 2048]`, `down_proj [256, 2048, 512]`, expert axis outermost, the same as the GGUF; the base GGUF's experts match the official ones at the same index (cosine 0.997), not at another index (0.02) |
| base router | bit-identical to the official Qwen3.6 router (layer 20, F32) |
| weight difference AgentWorld − Qwen3.6 | routed experts 0.053–0.078 (rising with depth), routers 0.02–0.057, shared expert 0.07–0.14 in output, DeltaNet `in_proj_a/b` 0.045–0.054, norms < 0.01 |
| output difference | expert output cosine 0.991–0.996 on Gaussian probes (not real activations) |
| routing usage | not measurable without routing captures (T0-d) |
| functional relevance | not shown: a weight difference is not a transferable capability |

The Q4_K error of the base experts (0.072) is as large as the AgentWorld delta (0.066).

## 7. Preliminary feasibility [I]

- **DEV target 16/24, from 12/24.** It needs four more solved episodes. The failures are mostly premature `finish`
  and tool-call format errors: behaviours that post-trained agent donors target, but whose location in the
  weights is unknown.
- **AgentWorld is a world model.** Its value as an agent donor is unmeasured, since T0-b, the donor admission, is
  not authorised.
- **Quantisation.** The delta is the size of the Q4_K noise, so T0-c2 (do deltas survive Q4_K?) remains a
  precondition.
- **Held-out.** A +30 % on agent-v1 requires 24/24 (§3).
- **Speed.** The base itself is below 7 tok/s at 32k (6.3). Meeting "as fast as now or faster" is possible for a
  transplant (same compute), but the 7 tok/s target needs a runtime or REAP gain.

## 8. What T0-d needs (not authorised; estimates to be confirmed by a short pilot)

- **Tool.** `llama-qwse-moe` (llama.cpp fork, patch 0007) captures top-8 ids, gate weights and per-expert output
  norms, plus optional MoE-input states. It runs on llama.cpp, not on Janas.
- **The 35B on llama.cpp** on this machine means a 21.2 GB memory-mapped file with 15 GiB of RAM.
  - CPU only (`-ngl 0`) avoids the GTT limit and the amdgpu errors.
  - Page-cache thrashing makes the speed uncertain: about 5–20 tok/s of prefill [E].
- **Data.** calib-v1 plus tools and repo_multifile is about 0.72 M characters, about 200k tokens [E].
  - Routing records take 96 bytes per token per layer, so 3.8 KB per token and about 0.8 GB for 200k tokens.
  - Full MoE-input states would be about 65 GB, too large. Capturing them for every 16th token in 8 layers gives
    about 0.8 GB.
- **Time.** 3–11 h per model [E]. A 1k-token pilot of a few minutes would measure the real rate and memory before
  the full run.
- **RAM and GTT.** RSS bounded by mmap, page cache up to the file size, GTT ≈ 0 on the CPU only. The risk is swap
  pressure: the run should be capped with `MemoryMax`, at night, with nothing else running.
- **Conflicts.** It must not overlap Janas runs, and the queue is idle after T0-a.
- **The AgentWorld capture needs an AgentWorld GGUF, i.e. T0-b (a download).** Without T0-b, only the base can be
  captured.
- **Language-aware REAP profiling** (proposal) would add 30–40 % to the base capture [E].

## 9. Updated plan and estimates (each step needs the owner's authorisation)

1. **ctx32k diagnosis** and **4k speed repeat**: done (§4, §5). **ctx32k-dev-v2** waits for
   approval.
2. **T0-c2**, read-only, ≤ 3 GB: do AgentWorld and collinzrj deltas survive Q4_K? 0.5–1 h.
3. **T0-b**, donor admission: download of an AgentWorld GGUF (to be presented first: URL, licence, hashes, sizes,
   space, verification), then agent-dev-24 on the donor itself. Download 2–8 h at the measured 2.4–10 MB/s, then
   about 4 h of evaluation.
4. **T0-d**: a short pilot, then the base capture (one night), then the AgentWorld capture (after T0-b).
5. **T1**: the main transplant experiment, after T0-b/T0-c2/T0-d. 1.5–6 h of slice reads, about 2 h of screen and
   about 9 h of full DEV per variant.

Per evaluation, the measured costs are:
- full DEV suite about 11 h on Janas: agent-dev-24 3.6 h, HumanEval DEV 0.5, thinking screen 1.65, zh-dev 0.85,
  refusals 0.8, ctx32k about 1, speed about 3 without the 4-configuration repetition;
- speed with janas-bench's 4 × 5 rounds takes 11.7 h, so later variants should use a single configuration
  (8 threads, the engine's own choice) with 5 rounds, about 3 h.
