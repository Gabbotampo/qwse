# Phase 2 — state on 2026-11-12, 07:30: FINAL CANDIDATE = E16 λ 0.15 (Qwen3-8B + 0.15 · Nemotron-Cascade, abliterated)

*English translation of `PHASE2_STATUS.md` (2026-12-03). The Italian original is the reference. The file keeps its
earlier states below, newest first, as the original does.*

| | coding-v1 thinking (2 seeds) | coding-v2 (greedy + 2 seeds) | v2 repositories | HumanEval held-out | HE dev | thinking time | languages | Ollama |
|---|---:|---:|---:|---:|---:|---:|---|---|
| original | 20/32 | 55/96 | 10/18 | 101/123 | 31/41 | 290 min | 10/10 | yes |
| E15a | 20/32 | 20/32 (greedy only) | 4/6 | 103 | — | 224 min | — | no |
| E15b | 21/32 | 48/96 | 11/18 | 102 | — | 159 min | — | no |
| **E16 λ 0.15** | **22/32** | **57/96** | **14/18** | **105** | **36/41** | 226 min | **10/10** | **yes** |

- Better than the original on every benchmark, with the largest gain on the multi-file repositories (+40 %: 14
  against 10 of 18).
- Same speed per token, same memory and same size (Q4_K_M, identical types). Lower PPL on code, Italian and Chinese.
- The differences on any single benchmark are small (limited n); the consistency across all tests is the most solid
  fact.
- File: `models/experimental/e16_nemotron_lam0.15/model.gguf` (sha `931ca6faabaa…`).
- Licence: derived from Nemotron-Cascade (NVIDIA Open Model License) and Qwen3 (Apache-2.0). To be checked before
  publishing. (Later decision: not distributed; `analysis/licenses/LICENSES.md`.)

---

# Phase 2 — state on 2026-11-11, 13:05

Details in `claude.md` (P2-0 … P2-7). [V] measured · [I] interpretation.

## Current candidates (all built once from Qwen3-8B's BF16 weights, abliteration reproduced, Q4_K_M with the DEV imatrix)

| | thinking coding-v1 (8192 tokens) | mean tokens | HumanEval held-out | coding-v2 (repositories) | speed (short / long) | file |
|---|---|---:|---:|---|---:|---:|
| original | 20/32 (seeds 1–2) | 3395 | 101/123 | 20/32 (4/6) | 7.34–7.50 / 6.63 | 5.03 GB |
| λ0 (re-quantisation only) | — | — | 104/123 | 19/32 (4/6) | 7.50 / 6.63 | 5.03 GB |
| **E15a** = λ0 + E12 | **20/32** | **about 2700 (−20 %)** | **103/123** | 20/32 (4/6) | 7.50 / 6.63 | 5.03 GB |
| **E15b** = E15a − E5b ∪ E6r neurons | **21/32** | **about 2110 (−38 %)** | 102/123 | 16/32 (4/6); greedy + 2 seeds 48/96 against 55/96 ⚠️ | **7.93 / 6.96 (+5.7 %)** | 4.74 GB |

- **E15a**: same accuracy, thinking tasks completed in about a quarter less time, HumanEval +2. The "quality"
  candidate.
- **E15b**: in addition 5.7 % faster per token; time per thinking task −37 % (seed 1). The "speed" candidate for use
  **with thinking** (equal or better, −38 % tokens, +5.7 % tok/s). Without thinking it loses about 7 % on v2 (48/96
  against 55/96).
- Both need the project's llama.cpp (`QWSE_LLAMA_BIN=local`, branch `qwse-p2`): the `ffn_down` bias, and for E15b
  non-uniform FFNs. Ollama 0.40.14 does not load them.
- **Goal of +20–30 % quality: not reached.** The gain obtained is in efficiency (time per task −23/−37 %), with equal
  or slightly better quality (+2–3 % on HumanEval).

## What we learned in this session
1. The original Q4_K_M was quantised worse than possible: rebuilding it from BF16 with an imatrix improves PPL and
   HumanEval at no cost.
2. Pruning must use an importance that sees reasoning text (E6r: −57 % divergence on thinking).
3. The "less second-guessing" steering (E12) shortens thinking without losing accuracy; it may cost something on bug
   fixes with several bugs.
4. SWE-Lego (an SWE fine-tune of Qwen3-8B) does not transfer by interpolation: no measurable gain.
5. The USB disk works only with the quirk `174c:1153:u` (usb-storage instead of UAS), to be set again at every boot.

## Proposed next steps
1. Seed 3 for E15a/E15b and thinking on coding-v2, for a statistical conclusion.
2. A second donor, **Nemotron-Cascade-8B** (LCB 71 against Qwen3-8B's 58): needs a 16 GB download, **your consent is
   needed**.
3. Ollama compatibility: E12 without the bias (partial projection) and E15a without pruning; or propose the per-layer
   FFN and bias patch upstream (a public action, your consent is needed).
4. Quantisation quality: a Q8_0 reference from BF16 to measure the real KLD and try "free" upgrades (token_embd in
   Q8_0 costs no speed).

---

# Archive
# Phase 2 — state on 2026-11-10, 13:20 (brief of 2026-11-09)

Details, commands and paths in `claude.md` (sections P2-0 … P2-5). [V] measured · [I] interpretation.

## Main results of the night
1. **The 27 tok/s explained** [V]. In Ollama's logs the maximum generation speed is 13.7 tok/s (Coder-30B-A3B, MoE);
   the 8B does 5–7.5. The 8B's 21–35 tok/s are the prompt processing of short prompts.
2. **Cause of the thinking losses found** [V].
   - New metric: KLD on the original's thinking traces (nll-think-v1).
   - E6/E6c pruning diverges 1.1–1.3× more on reasoning than on code. E5b, ja/ko-off and E10 do not (0.5–0.75×).
   - The neurons removed by E6 carry 1.5× more energy on reasoning than on code (up to 6× in layer 1). E6's importance
     did not see reasoning text.
   - The correction E6r (importance on reasoning too) is queued.
3. **E12, the first intervention that improves the model instead of shrinking it** [V, small n].
   - It is the residual direction "execution − reflection" (difference of means on DEV traces, held-out AUC 0.84),
     built into the weights as `blk.28.ffn_down.bias` (α = 0.5).
   - Outputs identical to the runtime control vector; every other tensor byte-identical.

   | | DEV HumanEval (25, thinking) | held-out coding-v1 thinking 8192 |
   |---|---|---|
   | original | 20/25, 2362 mean tokens | 11 / 9 / 11 of 16 (3 seeds), about 3330 tokens, about 145 min |
   | **E12** | **21/25, 1853 tokens (−22 %)** | seed 1: 10/16, seed 2: 11/16 (original 9) → **21/32 against 20/32, tokens −23 %, 0 truncated against 3, time −26 %** |

   - [I] Equal accuracy, much shorter reasoning: thinking tasks finish about a third earlier, at the same speed per
     token.
   - Possible cost on fixes with several bugs: `py_fix_chunk` finds one of two.
   - Still needed: seed 3, v2 multi-file and HumanEval held-out.
   - Needs the project's runtime (`qwse-p2`): Ollama does not load the bias.
4. **Qwen3.8 / Flash-Next / Qwen4** [V].
   - Qwen4 announced as "in training" (Alibaba, 22/09), not released; no official Qwen4-27B.
   - Qwen3.8-27B and Flash-Next are published, but with incompatible architecture and tokenizer: no direct transfer is
     justified.
   - Useful resource: the official Qwen-Scope SAEs for Qwen3-8B (`analysis/nextgen/NEXTGEN_ANALYSIS.md`).

## Queues still active after 14:00 (they can be stopped with `systemctl --user stop qwse-p2he qwse-p2e6r`)
- `qwse-p2he`: greedy HumanEval (original dev + held-out, E5b held-out), about 3 h.
- `qwse-p2e6r`: E6r build and KLD, about 1 h. The build uses about 4 GB of RAM.

## Proposed next steps
1. E12: seed 3 in thinking, coding-v2 (multi-file) and HumanEval held-out. Then E12 + E5b (+3 % speed per token),
   which E11 indicates is harmless for reasoning.
2. E6r: if the KLD on nll-think drops at equal bytes, redo the fast variant (E6c) with the new importance.
3. A variant of E12 without the bias (partial projection in the matrices), for Ollama compatibility.
4. Use the Qwen-Scope SAEs (2.15 GB per layer, only the layers needed) for a cleaner direction of "circular
   second-guessing" alone.

---

# Archive: state on 2026-11-09, 13:00

Summary for the user's return. Details, paths and commands are in `claude.md`.
Legend: [V] measured · [I] interpretation.

## Summary table of the variants (relative to the original model)

| variant | what it does | bytes | speed* | KLD (code) | coding no-think (80) | coding thinking (32) |
|---|---|---:|---:|---:|---|---|
| original | — | — | 7.51 tok/s | — | 43/80 | 19/32 |
| **E5b** | removes 20k dead neurons (layers 1–4) | −3.2 % | +3.3 % | 0.016 (0.010) | 48/80 | 14/32 (reasons longer) |
| E5c | E5b + ja/ko off | −3.2 % | about +3 % | 0.02 (0.02) | 45/80 | — |
| **E6c** | E6 at 5 % + ja/ko off | −5.7 % | +5.4 % | 0.056 (0.055) | 47/80 | 13/32 ⚠️ |
| E6 at 10 % | activation-guided pruning | −8.3 % | +8.6 % | 0.092 (0.077) | 35/80 ⚠️ | — |
| E6 at 20 % | | −14.7 % | +16 % | 0.189 (0.165) | 22/80 ✗ | — |
| E10a | E6c + gate/up in Q3_K (imatrix) | −13.9 % | +8.0 % | 0.106 (0.109) | to measure | to measure |
| E10b | E6c + the whole FFN in Q3_K | −16.2 % | +8.4 % | 0.122 (0.126) | to measure | to measure |

\* Mean of short and long prompt, A/B on an idle PC, same build and configuration.

## What we learned
1. [V] **Dead neurons come off for free** (E5b): −3 % bytes, +3 % speed, no loss without thinking.
2. [V] **Selectively switching off Japanese and Korean works** (E5): 1248 neurons, ja/ko destroyed, code/it/en/zh
   intact, verified on unseen texts.
3. [V] **Beyond the dead neurons nothing is free**: every 1 % of bytes removed costs KLD regularly. Removing whole
   layers is worst of all (E2/E3).
4. [V] **Thinking mode is more sensitive** to changes than the mode without thinking:
   - original 19/32;
   - E5b 14/32, because it reasons longer and is truncated more often;
   - E6c 13/32, with lower accuracy also on the complete answers.

   Not significant with n = 32, but a consistent direction. **Thinking is Ollama's default.**
5. [V] **Q3_K quantisation with an imatrix**: at equal bytes it costs half the KLD of pruning. But on the Vulkan iGPU
   bytes do not turn into speed 1:1 (Q3_K weighs more in compute). It is useful for memory.

## Current recommendation [I]
- **Use without thinking** (e.g. `/no_think` or `"think": false`): **E6c**. Speed +5 %, coding unchanged, it/en/code
  only.
- **Use with thinking** (Ollama's default): stay on the original or on E5b, until a check with a budget ≥ 8192 tokens
  and ≥ 3 seeds makes clear whether the drop is real.
- Every non-uniform variant needs the project's llama-server (`QWSE_LLAMA_BIN=local scripts/run_llama_server.sh
  <gguf>`): Ollama 0.40.14 does not load them.

## New infrastructure
- The **coding-v2** suite (37 tasks, 32 executable, 6 multi-file repositories), validated.
  - Greedy: original 20/32 executable (rubrics 1.00, repositories 4/6); E6c 16/32 (rubrics 0.87, repositories 2/6).
  - Sampled seed 1: original 18/32, E6c 18/32 (repositories 4/6 against 3/6).
  - Total: 38/64 against 34/64, not significant. But on the **multi-file repository tasks** the original makes 8/12
    and E6c 5/12. [I] Consistent with thinking: long tasks with more context are where E6c gives way.
- Test sandbox with a memory cap (cgroup), after an OOM caused by model-generated code.
- Every queue runs as a `systemd --user` unit (`qwse-*`), outside the Claude app.

## Proposed next steps
1. **Thinking at 8192 tokens, 3 seeds**, original against E5b against E6c (at night, about 6 h). Decides which variant
   can be used with thinking.
2. Sampled coding and possibly thinking for E10a.
3. **E9-loop step 2**, only if step 1 shows more loops or longer reasoning in the variants: E5b reasons longer, so a
   "reasoning length" direction might be correctable.
4. Propose the non-uniform FFN patch to official llama.cpp (a public action: your consent is needed).
