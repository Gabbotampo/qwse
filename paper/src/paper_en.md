---
title: "QWSE: Improving Local Coding Models on a Laptop Through Weight-Space Engineering and Runtime Optimisation, Without Training"
subtitle: "A step-by-step account of six phases of experiments"
author: "Gabbotampo and Claude (Claude Opus 5.5, Anthropic)"
lang: en-GB
date: "Version 1.0.0, 4 December 2026 (Phases 1–6 complete) — DOI [10.5281/zenodo.24843949](https://doi.org/10.5281/zenodo.24843949)"
abstract: |
  We study how far a quantised 8-billion-parameter coding model can be improved on a consumer laptop with no
  discrete GPU — an AMD Ryzen 7 4800H with an integrated Radeon Vega (7 compute units) and 16 GB of shared
  DDR4 — under one hard rule: **no training of any kind**. Fine-tuning, LoRA, gradient descent, reinforcement
  learning and training-based distillation are excluded. Every change is a closed-form edit of the weights or a
  change of the inference runtime, and the two are always measured and reported separately. Starting from an
  abliterated Qwen3-8B in GGUF Q4_K_M, we describe step by step every experiment we ran, including the failed
  ones. Six findings stand out:

  1. Activation-guided pruning trades fidelity for size almost linearly. Only provably dead neurons are free,
     and pruning damages long reasoning more than plain code.
  2. Re-quantising from the BF16 parent with an importance matrix beats the distributed file at the same size
     (HumanEval 85.4 % vs 80.5 %).
  3. A closed-form steering bias shortens reasoning by 20–23 % at equal accuracy.
  4. Interpolating towards a sibling fine-tune improves every benchmark we ran (HumanEval 86.0 %, multi-file
     repositories 14/18 vs 10/18).
  5. On this GPU the runtime is the largest speed lever: a one-parameter flash-attention fix gives +66 % at
     32k context, and speculative decoding doubles throughput, both without changing the output.
  6. In an agentic benchmark with hidden tests, the improved model solves 4/12 unseen repository tasks against
     0/12 for the original.

  In Phase 4 the base becomes an abliterated Qwen3.6-35B-A3B mixture-of-experts model (133/152 on our held-out
  composite, +73 % on the original 8B), run on the same laptop by streaming experts from the SSD. Two further
  findings:

  7. Huihui's abliteration of Qwen3.6 is one global rank-1 projection of the residual writers. Applying half of it,
     in closed form, to a lineage-internal RL fine-tune (Logics-SWE) gives a model that solves **15/24** agentic DEV
     episodes against 11/24 for the base (**+36 %**), with coding unchanged (code-hard 11/24), and with no regression on the sealed held-out agentic suite (18/24, as the base).
  8. Negative results with the same care: none of the 8 public coding fine-tunes of the lineage beats the base on
     code-hard, a soup of them cannot select the items they gain, and a linear map between independently trained
     models reaches R² ≤ 0.27 on 45k tokens, so experts cannot be transplanted across architectures without training.

  Phases 5 and 6 tried to recover the finalist's speed and to add the remaining training-free techniques:

  9. Borrowing the base model's own multi-token-prediction block makes the finalist reply as fast as the base
     (12.2 vs 12.4 tok/s with drafts, identical output); expert pruning (REAP, 12.5–25 %), per-layer re-quantisation
     of the experts, RegMean, MPOA and an orthogonalised AgentWorld delta all failed the agentic row although most
     kept perplexity within 2 %.
  10. Only 26 of 10 240 experts are specific to languages the owner does not use; language capacity is shared, not
      isolated in whole experts.
  11. On the same 16 GB laptop, the final 35B model reads a 114 132-token prompt (a 128k context) under Janas and
      retrieves all three codes planted at 10, 50 and 90 % depth, with 1.9 GiB of RAM still free. The 8B models use
      their full 32k window on the integrated GPU.

  Sample sizes are small, and we state where differences are not statistically significant.

  **Code, benchmarks, results and this paper:** <https://github.com/Gabbotampo/qwse>. **Final models:** <https://huggingface.co/Gabbotampo/qwen3-QWSE-E17-deepseek-8b-uncensored>, <https://huggingface.co/Gabbotampo/qwen3.6-QWSE-E18-logicsswe-35b-a3b>.
---

# Introduction

Local language models are attractive coding assistants: private, free to run, and available offline. On a
laptop without a discrete GPU, however, they are slow, and models small enough to fit are noticeably weaker than
cloud models. The usual ways to make a small model better at a task are fine-tuning, distillation or
reinforcement learning. All of them need training compute and curated data, and all of them are excluded here
by design.

The question of this work is narrow and practical: **with direct manipulation of the weights and with the
inference engine alone, how much better and faster can a given local coding model become, on a given
machine?** Weight-space operations include:

- pruning;
- ablation;
- projection;
- interpolation between models that share an ancestor;
- re-quantisation;
- steering vectors baked into biases.

They are cheap and reversible, and they need only a few hundred megabytes of memory at a time. Their usefulness
is rarely measured end to end on consumer hardware, with the same model, the same tests and honest reporting of
the failures.

The project (QWSE, "Qwen Weight-Space Engineering") ran in three phases:

- **Phase 1**: analysis and baseline. We identify the model, make verified copies, build a test harness and
  measure the baseline.
- **Phase 2**: weight interventions. Pruning, language ablation, steering, re-quantisation and interpolation
  towards donor models.
- **Phase 3**: speed, agents and interpretability. Bottleneck analysis, runtime optimisation, speculative
  decoding, an agentic benchmark, a permissively licensed donor and sparse-autoencoder analysis. It ends with a
  change of base to Qwen3.6-35B-A3B.
- **Phase 4**: capability beyond that strong base. Lineage-internal donors, a closed-form decomposition of the
  base's abliteration, a screen of every public coding fine-tune of the lineage, and a cross-architecture gate.

This document is written to be followed step by step: for every experiment it gives the motivation, the
method, the measurements and the decision taken.

# The machine

All measurements were taken on a single laptop. Its characteristics matter for interpreting every speed
number, because a model running on an integrated GPU is limited by memory bandwidth and by how well the
inference kernels map onto a small GPU.

| component | details |
|---|---|
| CPU | AMD Ryzen 7 4800H (Zen 2, "Renoir"), 8 cores / 16 threads, 1.4–4.3 GHz, AVX2/FMA/F16C, no AVX-512 or AVX-VNNI; L2 4 MiB, L3 8 MiB (2 × 4 MiB); 1 NUMA node; governor `schedutil`; mains power during measurements |
| GPU | integrated AMD Radeon Graphics (Vega, gfx90c "Renoir"), **7 compute units**, up to 1600 MHz; no discrete GPU, no NPU |
| Memory | 16 GB DDR4-3200 dual channel (theoretical peak 51.2 GB/s), 14.99 GiB visible; 512 MiB reserved as VRAM; the GPU maps system memory through **GTT, limited to 7.49 GiB** (half of RAM) |
| Swap | zram 7.5 GiB (zstd, priority 100) + 4 GiB swap file; `vm.swappiness` = 10 |
| Storage | NVMe WD SN530 512 GB (DRAM-less) for system and work; external USB SSD 128 GB (ASMedia ASM1153 bridge) as archive, used with the usb-storage driver because the bridge hangs in UAS mode |
| OS | Arch Linux, kernel 7.2.14 → 7.2.15 (rebooted during Phase 3) |
| Graphics stack | Mesa RADV 26.2 (Vulkan 1.4, fp16 shaders, **no integer dot product**, no cooperative matrices, subgroup size 64) |
| Inference | llama.cpp built from source with Vulkan, at the exact commit shipped with Ollama 0.40.14 (bit-identical outputs verified, 176/176 tokens); Ollama 0.40.14 → 0.40.16 |
| Toolchain | Python 3.14, gcc/g++ 16.2, rustc 1.99, OpenJDK 21, Node 26 (also runs TypeScript); bubblewrap sandbox |

Table: Hardware and software environment.

Three consequences shape the whole work:

1. **Memory bandwidth is the speed ceiling.** One generated token reads all the weights once (4.67 GB for our
   model). At the measured 7.5 tokens/s this is about 35 GB/s, close to the practical bandwidth of shared DDR4.
2. **The GPU memory map is the capacity ceiling.** The model alone at 32k context occupies 7.46 of the
   7.49 GiB the GPU can map. Nothing else fits next to it on the GPU, not even a small draft model.
3. **Kernels tuned for large GPUs can be inefficient on 7 compute units.** This turned out to be the largest
   speed lever (§7.3).

# The model

The starting model is *Huihui Qwen3-8B Abliterated v2* in GGUF format, quantised Q4_K_M: a Qwen3-8B whose
refusal behaviour was removed ("abliterated") by its uploader.

| property | value |
|---|---|
| parameters | 8 190 735 360 |
| layers | 36 transformer blocks, d_model 4096 |
| feed-forward | SwiGLU, 12 288 hidden units per layer |
| attention | grouped-query, 32 query heads and 8 key/value heads (ratio 4:1), head dimension 128, QK normalisation, RoPE NeoX with θ = 10⁶ |
| context | trained to 40 960 tokens |
| vocabulary | 151 936 (151 643 regular, 26 special, 267 padding); untied input/output embeddings |
| file | 5 027 779 392 bytes, 399 tensors, Q4_K_M = 4.90 bits/weight on average (Q4_K for most matrices, Q6_K for the output matrix and half of `attn_v`/`ffn_down`, F32 for the norms) |

Table: Model under study.

**Identifying the abliteration.** Abliteration usually projects a "refusal direction" out of the weights. We
checked this analytically on the quantised file. For each of the 72 matrices that write into the residual
stream (`attn_output` and `ffn_down` of the 36 layers), we searched for a direction r such that the projection
of the matrix onto r is almost zero.

- One common direction exists, with |cos| = 0.998 between layers.
- Along it, the projection ratio is 0.02–0.08, against ~1.0 for untouched matrices.
- Embeddings, the LM head, q/k/v/gate/up and the norms are intact.

Our model is therefore W' = (I − r rᵀ) W on those 72 matrices. In Phase 2 we confirmed this against the BF16
parent, Qwen3-8B: applying the same projection reproduces our matrices, with the principal direction of the
difference aligned to r (|cos| 0.997–0.9999). This closed-form description of the abliteration is what later
allowed us to rebuild the model from BF16 weights and to "re-abliterate" interpolated models.

# Method

## Constraints

The rules were fixed before any experiment and never relaxed:

- The original files are never modified, overwritten or deleted. This covers the Ollama blob and a reference
  copy, which is read-only.
- Copies are verified by sha256, separate inodes and different physical extents; no hard links.
- No training, fine-tuning, LoRA, gradient descent, RL or training-based distillation, under any name.
- No cloud or paid compute.
- Held-out tests are never used to choose parameters.
- Every gain is attributed to exactly one source: weights, quantisation or runtime.
- Speed is measured only on an idle machine: load below 2.0 and at least 9 GiB available for 120 s, checked by
  a script before every measurement.

## Benchmarks

| suite | content | use |
|---|---|---|
| coding-v1 | 16 executable tasks (Python, C, C++, Rust, Java, Bash, TypeScript; implement / fix / terminal / Italian prompt) with hidden tests, plus 5 rubric tasks | test (greedy, sampled, thinking) |
| coding-v2 | coding-v1 + 6 multi-file repositories + 2 stack-trace tasks + 8 single tasks = 32 executable | test |
| HumanEval (MIT) | 164 problems, split once into DEV (41, index mod 4 = 0) and HELD-OUT (123) | DEV for selection, HELD-OUT for verification |
| calib-think-v1 | 16 DEV prompts + 16 HumanEval-DEV prompts, used to generate thinking traces | analysis and selection only |
| nll-v1 | teacher-forced perplexity and paired KL divergence on code (7 languages), Italian man pages and UI strings, parallel UI strings in English/Italian/Chinese/Japanese/Korean | fidelity |
| nll-think-v1 | the original model's own thinking traces | fidelity on reasoning |
| lang-v1 | answer-language fidelity in 10 languages | language preservation |
| agent-v1 | 12 unseen repositories, tool-using agent, hidden tests (§7.6) | agentic capability |

Table: Benchmarks. All suites are frozen with checksums.

Generated code runs in a bubblewrap sandbox: read-only system, private `/tmp`, no network, and a cgroup cap of
1.5 GB memory and 256 tasks. The cap was added after generated code exhausted the RAM twice (§9).

## Statistics and decisions

With 16–123 tasks per suite, most single differences are not statistically significant. We report Fisher or
exact sign tests where relevant, and we rely on the **consistency of a change across independent suites**. When
a choice has to be made between variants, the decision rule is written down before the deciding measurement.
Once (§6.13) a pre-registered rule turned out inconsistent; the revision was declared before measuring, and
both versions are reported.

## Tooling

- **llama.cpp**, built from source with Vulkan, with small patches on separate branches:
  - per-layer FFN width, for structurally pruned models;
  - `--parse-special` in the perplexity tool;
  - a hidden-state dump tool (`llama-qwse-hidden`);
  - an optional `ffn_down` bias, for baked steering vectors;
  - in Phase 3, a flash-attention work-split parameter.

  Every patch is off by default and verified to leave outputs unchanged when off.
- **A GGUF writer** for byte-exact edits: row zeroing, row removal, layer removal, bias insertion.
- **A streaming builder** for BF16 checkpoints. It reads row blocks from memory-mapped safetensors, interpolates
  and projects, writes one F16 intermediate, and quantises once with pinned per-tensor types and an importance
  matrix.
- **Queues** run as systemd user units outside the interactive session, with a GPU-memory watchdog (§9).

# Phase 1 — analysis and baseline

1. **Identification and copies.** The model was located in the Ollama store, copied twice and verified:
   identical sha256, independent inodes and extents. Ollama's exact runtime command was recovered from the
   journal: 32k context, KV cache q8_0, flash attention, 34/37 layers on the GPU.
2. **Runtime equivalence.** The project's llama.cpp build at Ollama's commit produces identical tokens (176/176)
   and identical log-probabilities at the same speed. All later measurements use it.
3. **Baseline speed.** 6.5–7.5 tokens/s with full offload. Ollama as configured gives 5.8–6.7, CPU-only
   5.1, and prompt processing 40–73 tokens/s. A numpy reference forward pass was validated against llama.cpp
   (top-1 identical on 24/24 tokens).
4. **Baseline quality.**
   - coding-v1 greedy, no thinking: 9/16 executable, every failure checked by hand;
   - thinking mode (8192 tokens): 31/48 over 3 seeds;
   - coding-v2 sampled: 51/96;
   - language fidelity: 10/10.
   - Tokenizer fertility relative to English: Chinese 1.10, Italian 1.52, Japanese 1.68, Korean 1.72.

# Phase 2 — weight interventions

## Where the time goes, and what can be removed

![Weights read for every generated token. The feed-forward matrices are 70 % of the traffic; the Q6_K output matrix alone is 11 %.](build/figs/fig9_bytes_per_token.pdf){width=100%}

Since speed is bound by bytes read per token, removing weights is the natural first idea. We measured fidelity
with the paired KL divergence (KLD) against the original on identical tokens. It is far more sensitive than
comparing perplexities.

## E5b — dead neurons (free)

**Motivation.** The weight statistics showed 20 655 feed-forward neurons in layers 1–4 whose
‖gate‖·‖up‖·‖down‖ is below 0.1 × the global median.

**Method.**

1. Zero them byte-exactly (E5b-a).
2. Remove them structurally, in multiples of 256 per layer (20 224 neurons: 6912 / 7168 / 5120 / 1024). This
   needs a per-layer FFN width (E5b-b).

**Result.**

| variant | mean KLD | top-1 agreement | ΔPPL |
|---|---:|---:|---:|
| re-quantisation of `ffn_down` only (control) | 0.0051 | 97.8 % | −0.07 % |
| dead neurons zeroed | 0.0166 | 96.5 % | +0.07 % |
| **dead neurons removed** | **0.0155** | **96.5 %** | **+0.06 %** |
| same number of random neurons | 0.1408 | 89.2 % | +3.87 % |

Table: E5b on 14 corpora.

- File −3.2 %, speed +3.2 to +4.7 % on an idle machine.
- Coding unchanged: 48/80 sampled attempts against 43/80, Fisher p = 0.52.
- The random control is 8.5× worse, which validates the selection criterion. This was the first speed gain
  obtained from the weights alone.

## E4, E5 — languages live in the outer layers; Japanese and Korean can be switched off

**E4 (analysis).** Per-corpus FFN activation energies (from llama.cpp's importance matrix) identify
language-specific neurons: English 671, Italian 2455, Chinese 774, Japanese 746, Korean 502. They sit only in
layers 0–4 and 21–35; layers 5–20 are shared. Centred similarity between languages peaks in layers 9–18, and
English is closer to Chinese (0.77–0.81) than to Italian (0.59–0.68).

**E5 (ablation).** Zeroing the 1248 Japanese ∪ Korean neurons (0.28 % of the FFN):

- Japanese UI perplexity 6.05 → 22.6, Korean 6.95 → 40.8;
- code, English, Italian and Chinese essentially intact (KLD 0.003–0.017);
- unseen man pages confirm it (Fig. 2);
- 1248 random neurons in the same layers have no effect on Japanese/Korean: about 100× selectivity.

The project allowed sacrificing these two languages in separate variants. We kept them in the final model,
because removing them gives no speed.

![Selective removal of Japanese and Korean, measured on man pages never used for selection.](build/figs/fig11_language_ablation.pdf){width=80%}

## E2, E3 — removing whole layers is expensive

Each layer was removed in turn and the KLD measured (Fig. 3):

- layer 0 collapses the model;
- the cheapest layer, 21, still costs 0.105, 6.8× the KLD of E5b for only 2.4 % of the bytes.

E3 combined E5b with the removal of layer 21: speed +6.4 %, but KLD 0.101 and up to +11 % perplexity.
**Discarded.** Pruning inside layers is always cheaper than removing layers.

![KL divergence after removing one layer at a time.](build/figs/fig10_layer_sensitivity.pdf){width=100%}

## E6, E6c — activation-guided pruning costs fidelity linearly

**Method.**

- Importance = feature-energy mix of 0.6 code + 0.2 English + 0.2 Italian.
- Uniform cut in layers 1–34, on top of E5b.
- E6c also switches off the Japanese/Korean neurons.

| variant | bytes | KLD (code) | sampled coding (80) | speed |
|---|---:|---:|---:|---:|
| E6 5 % | −5.7 % | 0.047 | 47 | +5.6 % |
| E6 10 % | −8.3 % | 0.077 | 35 | +9.2 % |
| E6 20 % | −14.7 % | 0.165 | 14/48 (p = 0.01) | +17.2 % |
| random 10 % | −8.3 % | 0.282 | — | — |

Table: E6 pruning levels (original: 43/80 sampled).

Beyond dead neurons, every 1 % of bytes costs about +0.015 KLD (Fig. 4), and speed follows bytes almost 1:1.
At 5 % coding is unchanged; at 20 % it collapses.

## E10 — 3-bit quantisation of the FFN

With an importance matrix computed on a calibration corpus disjoint from all evaluation texts, moving
`ffn_gate`/`ffn_up` (E10a) or the whole FFN (E10b) from Q4_K to Q3_K:

| | bytes | KLD |
|---|---:|---:|
| E10a | −13.9 % | 0.106 |
| E10b | −16.2 % | 0.122 |
| E6 20 % (for comparison) | −14.7 % | 0.189 |

At equal bytes this costs about half the fidelity of pruning. On this iGPU, however, Q3_K blocks cost more
compute, so −13.9 % of bytes gave only +8 % speed.

![Bytes removed against fidelity for the pruning and 3-bit variants.](build/figs/fig2_pruning_tradeoff.pdf){width=85%}

## E9, E11 — thinking is more fragile, and why

Thinking mode is Ollama's default. At 4096 thinking tokens:

| | passed (of 32) | truncated | accuracy on completed answers |
|---|---:|---:|---:|
| original | 19 | 7 | 76 % |
| E5b | 14 | 13 | 74 % |
| E6c | 13 | 10 | 59 % |

E5b reasoned longer (+16 % tokens) and was truncated more often. E6c was also less accurate on complete
answers. To explain the difference we built a new fidelity measure: KLD on the original model's own thinking
traces (`nll-think-v1`, 16 traces in chat format).

| variant | KLD thinking | KLD code | ratio |
|---|---:|---:|---:|
| E5 (ja/ko off) | 0.0054 | 0.0113 | 0.48 |
| E5b | 0.0061 | 0.0103 | 0.59 |
| E6 5 % | 0.0596 | 0.0466 | **1.28** |
| E6c | 0.0611 | 0.0550 | 1.11 |
| E10a (Q3_K) | 0.0817 | 0.1090 | 0.75 |

Table: E11, KL divergence on reasoning text vs on code.

Pruning (and only pruning) diverges more on reasoning than on code. The neurons E6 removed carry 0.92 % of the
FFN energy on code but 1.41 % on reasoning traces, up to 6× more in layer 1 and ~2× in layers 19–25. **The
importance score was blind to reasoning.**

## E6r — reasoning-aware importance

Adding an importance matrix computed on DEV thinking traces (0.35 code + 0.35 reasoning + 0.15 English +
0.15 Italian), at exactly the same byte count as E6 5 %:

- reasoning KLD 0.0596 → **0.0254 (−57 %)**;
- code KLD unchanged (0.0475 vs 0.0466).

The damage to reasoning was a selection error, and it can be corrected for free.

## E12 — a steering bias against circular reflection

**Hypothesis.** Many thinking failures are long circular chains ("Wait…", "Alternatively…") that hit the token
limit. Training-free work (SEAL) suggests that subtracting the mean "reflection minus execution" direction
shortens reasoning.

**Method.**

1. Dump residual states at every paragraph break of 32 DEV traces with `llama-qwse-hidden`.
2. Label the next step as reflection (by regular expression) or execution (214 vs 1116 steps).
3. Take the difference of means per layer.
4. Measure the AUC on held-out traces: 0.74–0.76 in layers 8–16, rising to 0.82–0.86 in layers 20–34.
5. Choose the layer automatically (28, AUC 0.837) and the strength on DEV (α = 0.5). The DEV screening
   (25 HumanEval-DEV problems in thinking) gave 21/25 vs 20/25, with 22 % fewer tokens.
6. Bake the vector into the weights as `blk.28.ffn_down.bias`. Greedy output is identical to the runtime control
   vector on 3/3 prompts.

**Held-out result** (coding-v1, thinking, 8192 tokens, 2 seeds):

- 21/32 vs 20/32;
- 2626 vs 3395 mean tokens (−23 %);
- 0 vs 3 truncated answers;
- generation time 216 vs 290 min (−26 %).

A possible cost: one multi-bug fix was solved less often. The bias needs our runtime patch: Ollama rejects the
extra tensor.

## E13 — rebuilding from BF16 is better than the distributed quantisation

**Method.**

1. Download the BF16 parent, Qwen/Qwen3-8B.
2. Apply the abliteration projection in closed form.
3. Write one F16 intermediate.
4. Quantise once to Q4_K_M with an importance matrix computed on DEV code and DEV thinking text. Every tensor is
   pinned to the type it has in the distributed file, so size and speed are identical.

This "λ = 0" rebuild beats the distributed file everywhere:

- perplexity −0.7 % to −4 % on all corpora;
- HumanEval DEV 36/41 vs 31/41, HELD-OUT 104/123 vs 101/123, i.e. **140/164 (85.4 %) vs 132/164 (80.5 %)**.

The distributed file was evidently quantised without an importance matrix. The gain is attributed to
quantisation, not to the weights.

## E13, E16 — interpolation towards sibling fine-tunes

**Idea.** Fine-tunes of the same base share their representation. A linear path between two of them often stays
in a good region (model soups, task vectors). With I = Qwen3-8B instruct, D = a donor fine-tuned from the same
base, and P = the abliteration projection, we build

$$W'(\lambda) = P\,\bigl(I + \lambda\,(D - I)\bigr).$$

The computation streams over row blocks (peak ~1 GB of RAM) and quantises once.

**Donor search.** Only models with the same pre-training have matching tensors. Candidates with identical
shapes and vocabulary:

- Nemotron-Cascade-8B (cascaded RL; declared LiveCodeBench 71.1 vs 58.3);
- SWE-Lego-Qwen3-8B (SFT on software-engineering trajectories);
- DeepSeek-R1-0528-Qwen3-8B (MIT);
- others.

Newer Qwen generations (Qwen3.8, Flash-Next) were analysed from their file headers alone. They have different
architectures and a re-indexed 248k vocabulary (only 280 ids match), so no direct transfer is justified.

**SWE-Lego** (λ = 0.5 and 1) gave no measurable gain on HumanEval or on multi-file repositories, and degraded
Italian. Discarded.

**Nemotron-Cascade.**

- At λ = 1 the model's Chinese collapses (perplexity 938).
- At λ = 0.3 it reaches the same thinking accuracy as the original in a quarter of the time (−74 % tokens),
  but skips its reasoning block in about half of the answers.
- At **λ = 0.15** it always reasons and improves every benchmark (Fig. 5), with lower perplexity than the
  original on all six corpora: Python 3.362 vs 3.586, Chinese UI 14.592 vs 14.748.

## E14, E15 — combinations

- **E14** (E6r pruning + E12 bias on the distributed file, two quantisation steps) fell to 6/16 in thinking.
- Rebuilt with a single quantisation from BF16:
  - **E15a** = λ0 + E12: 20/32, −20 % tokens;
  - **E15b** = E15a + E5b ∪ E6r pruning: 21/32, −38 % tokens, +5.7 % speed, but −7 % on coding-v2 without
    thinking (48/96 vs 55/96).
- Neither loads in Ollama, because of the extra bias tensor and the per-layer FFN widths.

![Phase 2 candidates on the three main test suites.](build/figs/fig1_phase2_quality.pdf){width=100%}

![Thinking mode: reasoning length and accuracy.](build/figs/fig12_thinking.pdf){width=100%}

## Choosing the Phase 2 result

**The first rule.** Pre-registered: most coding-v1 thinking passes, subject to coding-v2 greedy of at least 19
and HumanEval held-out of at least 101, with fall-back E15b. It proved inconsistent: the fall-back scored lower
on coding-v2 (16) than the excluded candidates (18).

**The revised rule.** Declared before measuring: coding-v2 total (greedy + 2 sampled seeds) of at least 52/96.
E16 (λ = 0.15) met it.

| | original | E15a | E15b | **E16** |
|---|---:|---:|---:|---:|
| coding-v1 thinking (32) | 20 | 20 | 21 | **22** |
| coding-v2 total (96) | 55 | — | 48 | **57** |
| multi-file repositories (18) | 10 | — | 11 | **14** |
| HumanEval held-out (123) | 101 | 103 | 102 | **105** |
| thinking time (min) | 290 | 224 | 159 | 226 |
| language fidelity | 10/10 | — | — | 10/10 |
| runs in Ollama | yes | no | no | **yes** |

Table: Phase 2 result. E16 was installed in Ollama as `qwse-8b`.

# Phase 3 — speed, agents and a permissive donor

## Consolidation and licences

- The integrity of E16 and of the originals was re-verified, and E16 was made read-only.
- The licences were then reviewed. The **NVIDIA Open Model License** of Nemotron-Cascade terminates the
  licensee's rights if a "safety guardrail" of the model is bypassed or its efficacy reduced, "without a
  substantially similar guardrail". E16 applies the abliteration to Nemotron-derived weights.
- The point is legally ambiguous. The owner decided to switch to a permissively licensed donor (§7.7) and not
  to distribute E16.
- The Qwen-Scope sparse autoencoders are Apache-2.0. Their model card restricts use to scientific research,
  and we use them that way.

## Where the time goes

![Relative cost of verifying k tokens in one batch.](build/figs/fig3_batch_cost.pdf){width=80%}

Three measurements guided the speed work:

1. **Bytes per token** (Fig. 1): 4.67 GB. The feed-forward matrices are 70 %; the Q6_K output matrix is 11 %.
2. **Cost of a batch of k tokens** (Fig. 7): 1.11× for 2 tokens, 1.31× for 3 and 1.62× for 4, then a jump to
   2.8–3.9×. Verifying 2–3 tokens is almost free, which is the basis of speculative decoding on this GPU.
3. **Context length**: decoding speed falls from 7.53 to 5.60 tokens/s at 4k and 3.13 at 16k. The extra
   KV-cache traffic explains only a third of that drop.

## A one-parameter fix for flash attention on small GPUs

**The problem.** During decoding, llama.cpp's Vulkan backend splits attention over
`split_k = 2 × compute units / KV heads` workgroups. With 7 compute units and 8 KV heads the integer result is 1:
8 workgroups scan the whole context sequentially, and the 7 CUs are mostly idle.

**The fix.** We expose the target number of workgroups per compute unit as an environment variable
(`GGML_VK_FA_WG_PER_CORE`). The default is 2, which leaves the upstream behaviour unchanged. The patch lives in a
separate checkout and build.

| context | 0 | 4k | 16k | 32k |
|---|---:|---:|---:|---:|
| stock | 7.20 | 5.55 | 3.05 | 2.13 |
| 8 workgroups per CU | 7.43 | 6.62 | 4.85 | **3.54 (+66 %)** |
| 32 workgroups per CU | 7.57 | 6.65 | 4.90 | 3.05 ± 0.31 |

Table: Decoding speed (tokens/s) by context, KV cache q8_0.

**Correctness.** With a 21 928-token prompt, the greedy output at 8 and 32 workgroups per CU is identical to the
default. This is a pure runtime gain, largest exactly where an agent works.

![Generation speed against context length, stock vs patched flash attention.](build/figs/fig4_fa_patch.pdf){width=85%}

**Upstream has not fixed it.** We also built the current upstream llama.cpp master (a8575a3ef) and measured it
with the same settings: 7.63 tokens/s at empty context, 5.68 at 4k and 3.21 at 16k (patched: 4.82). At 32k the
upstream build exhausted the GPU memory map and aborted (`vk::DeviceLostError`), while the patched build runs at
3.54 tokens/s. A setting of 16 workgroups per CU gives the same result as 8 (3.54 tokens/s at 32k).

## Other runtime settings (negative results)

All measured on E16, empty context, 128 generated tokens, KV cache q8_0. The reference in the same session is
7.63 tokens/s.

| setting | tokens/s | effect |
|---|---:|---|
| CPU threads 1 / 2 / 4 / 8 | 7.18 / 6.87 / 6.82 / 7.00 | none (all layers on GPU) |
| output matrix on CPU (34 of 35 layers on GPU) | 6.24 | −9 % |
| `GGML_VK_PREFER_HOST_MEMORY=1` | 7.05 | −8 % |
| `GGML_VK_DISABLE_FUSION=1` | 7.49 | −2 % |
| `GGML_VK_DISABLE_MMVQ=1` / `GGML_VK_FORCE_MMVQ=1` | 7.62 / 7.60 | none |
| `RADV_PERFTEST=nogttspillas` | 7.63 | none |

Table: Runtime settings that did not help. The thread and layer runs were the first of the session and read
about 0.5 tokens/s low; the comparison inside each row is what counts.

The default runtime is already at its best for the weights; the remaining gains come from the flash-attention fix
and speculative decoding.

## Speculative decoding

Speculative decoding drafts several tokens cheaply and lets the target model verify them in one batch. Accepted
tokens are kept, so with greedy decoding the output does not change.

**Methods tested:**

- **n-gram lookup** — no extra model;
- **a classic draft model**: Qwen3-0.6B Q8_0, Apache-2.0;
- **DFlash**: a block-diffusion drafter trained for Qwen3-8B (MIT). The official converter needs PyTorch, which
  the project does not install, so we wrote a numpy converter that reproduces it. The draft shares the target's
  embeddings and LM head.

| method | file rewrite | new code | thinking | explanation | overall | GPU memory |
|---|---:|---:|---:|---:|---:|---:|
| none | 6.80 | 7.21 | 7.14 | 6.87 | 6.97 | 5.64 GiB |
| n-gram (default) | **31.5** | 14.0 | 7.4 | 7.1 | 12.6 | 5.66 |
| draft 0.6B, 2 tokens | 10.1 | 11.2 | 8.8 | 7.5 | 9.5 | 6.93 |
| **n-gram + draft 0.6B** | 26.8 | **17.4** | **8.8** | 7.4 | **13.8** | 6.96 |
| DFlash Q4, 3 tokens | 10.8 | 12.2 | 8.0 | 6.8 | 9.5 | 6.97 |
| DFlash Q4, 8 tokens | 7.7 | 9.7 | 3.5 | 3.0 | 5.2 | 7.00 |

Table: Speculative decoding, context 8k, tokens/s.

- **N-gram lookup** gives ×4.5 when the model copies text (file rewrites, as an agent does) and ×1.9 on new
  code. It gives nothing on reasoning.
- **The 0.6B draft** is the only method that accelerates reasoning (+23 %, 70–75 % of drafted tokens accepted).
- **The combination** doubles overall throughput.
- **DFlash** works, but accepts only 45 % of its tokens in thinking: it was trained for the official Qwen3-8B,
  not for our edited model. Long blocks are slower than no speculation, as the batch-cost curve predicts.
- **Output identity.** In greedy mode 1–3 long thinking answers out of 8 diverged late (after 900–2900
  characters). Batched verification uses different kernels and can flip a near-tie token; the model is
  unchanged.
- **At 32k context** the target alone fills 7.46 of 7.49 GiB of GPU-mappable memory. Only n-gram speculation fits
  (×1.5 overall). Draft configurations exhausted the GPU memory map even with the draft on the CPU, and the
  watchdog stopped them.

![Speculative decoding by workload.](build/figs/fig5_speculative.pdf){width=100%}

## Deployment: Ollama and the coding agent

- **Ollama.** The owner uses Ollama for models and for the pi coding agent. Ollama 0.40.16 accepts a `DRAFT` model in the Modelfile. Its bundled llama-server reads `LLAMA_ARG_*`
  environment variables, so n-gram speculation can be enabled for Ollama through the service environment. The
  flash-attention fix is not in Ollama's binary; it would need upstreaming.

## An agentic benchmark (agent-v1)

**Design.** Twelve small repositories written for this study (9 Python, 2 JavaScript, 1 C), each with an issue
text, visible tests, hidden tests and a reference solution:

- invoice rounding over two files;
- a JSON output option;
- a function rename with a deprecated alias;
- a stack-trace diagnosis;
- a circular import;
- callers broken by an API change;
- a coordinated configuration change;
- a quadratic-time performance bug;
- a repository-understanding question;
- an event-bus bug;
- query operators;
- a C ring buffer.

**Protocol.**

- The model acts only through Qwen3's native tool calls: list, read, write, exact edit (with optional replace-all),
  shell run in the sandbox, finish.
- At the end, the original visible tests are restored, so editing tests cannot help. The hidden tests decide.
- System prompt, tools, limits (24 turns, 4096 tokens per turn, 40k in total, 75 minutes), sampling
  (0.6 / 20 / 0.95), seeds and runtime are identical for every model.
- A self-test checks that every initial repository fails and every reference solution passes (12/12). A scripted
  fake model checks the agent loop itself.

**Results, seeds 1–2 (24 episodes per model):**

| | seed 1 | seed 2 | total | generated tokens | wall time |
|---|---:|---:|---:|---:|---:|
| original | 0/12 | 2/12 | 2/24 | 137 189 | 6.7 h |
| **E16** | **4/12** | **4/12** | **8/24** | 119 086 | 5.5 h |
| E17 λ = 0.15 | 2/12 | 3/12 | 5/24 | 149 774 | 7.1 h |

Table: agent-v1, same harness, limits, sampling and runtime for every model.

- E16 against the original: 7 episodes solved only by E16, 1 only by the original (exact sign test p = 0.07).
- E17 against the original: 5 against 2 (p = 0.45). E16 against E17: 5 against 2 (p = 0.45).
- E16 is consistent across seeds (4 and 4) and uses the fewest tokens and the least time.
- The failures read by hand are genuine model errors:
  - truncation instead of half-up rounding;
  - reasoning that exhausts the per-turn budget before acting;
  - repeated inexact edits;
  - fixing one of two bugs.
- One episode of the original (seed 2) was interrupted by the GPU-memory watchdog while the machine was in use;
  its two remaining tasks were re-run with the same per-task seeds (`benchmarks/agent/resume.py`).

![Agentic benchmark, seed 1.](build/figs/fig6_agent.pdf){width=100%}

## A permissive donor (E17)

**DeepSeek-R1-0528-Qwen3-8B** (MIT) has the same architecture and vocabulary as Qwen3-8B:

- 24 of 28 special tokens coincide, including `<think>` and the tool-call tokens;
- it uses a different chat format (`<|User|>` / `<|Assistant|>` on new ids) and does not use ChatML's
  turn-start token, which our prompts use.

**Task-vector analysis.** This analysis is on CPU, with no model built. Relative change ‖D − I‖/‖I‖ per tensor:

- DeepSeek moves the matrices by 10–16 %, Nemotron by 25–37 %. The movement is uniform across early, middle
  and late layers and across attention and FFN, so per-group interpolation weights are not justified by
  magnitude alone.
- The two task vectors are only weakly aligned (cosine 0.15–0.25).
- At equal λ DeepSeek moves the model ~2.5× less. λ ≈ 0.35–0.4 matches E16's displacement, so λ = 0.4 was added
  to the candidates before any measurement.

**Pre-registered selection on DEV.**

- Most passes on the thinking screen (25 HumanEval-DEV problems, seed 1, 4096 tokens); then HumanEval DEV
  without thinking; then fewer tokens.
- Constraints: Chinese and Italian perplexity at most 5 % above the original, HumanEval DEV at least 31.

| | HumanEval DEV | thinking screen | mean tokens | PPL Python | PPL C++ | PPL Italian | PPL Chinese |
|---|---:|---:|---:|---:|---:|---:|---:|
| original | 31/41 | 20/25 | 2362 | 3.586 | 3.022 | 5.031 | 14.748 |
| E16 (Nemotron 0.15) | 36/41 | 22/25 | 1964 | 3.362 | 2.870 | 4.996 | 14.592 |
| **E17 λ = 0.15** | 35/41 | **22/25** | 2282 | 3.311 | 2.848 | 4.866 | 13.974 |
| E17 λ = 0.3 | 36/41 | 20/25 | 2190 | 3.140 | 2.775 | 4.806 | 13.835 |
| E17 λ = 0.4 | 34/41 | 21/25 | 2076 | 3.118 | 2.762 | 4.845 | 13.959 |

Table: E17 DEV screening.

All three satisfy the constraints, and **λ = 0.15 wins by the rule**. Every E17 has lower perplexity than E16 on
every corpus, with no licence restriction.

**Held-out validation (run once, same protocol as E16).**

| | coding-v1 thinking | coding-v2 (greedy + 2 seeds) | v2 repositories | HumanEval held-out | thinking time | languages |
|---|---:|---:|---:|---:|---:|---:|
| original | 20/32 | 55/96 | 10/18 | 101/123 | 290 min | 10/10 |
| E16 (Nemotron 0.15) | **22/32** | **57/96** | **14/18** | **105/123** | 226 min | 10/10 |
| E17 λ = 0.15 (DeepSeek) | 21/32 | 56/96 | 10/18 | 102/123 | 228 min | 10/10 |

Table: Held-out validation of E17.

- E17 is slightly better than the original on every coding test and as fast in thinking as E16 (−21 % time
  against the original, one answer truncated at 8192 tokens).
- It is slightly worse than E16 everywhere, and it does not reproduce E16's gain on multi-file repositories
  (10/18, like the original). The differences are 1–4 tasks: none is significant on its own.
- Lower perplexity (Table above) did not turn into more solved tasks: the Nemotron task vector carries more
  useful coding behaviour per unit of displacement than DeepSeek's.

**Held-out composite.** From here on, one number summarises the held-out coding results: solved tasks on
coding-v1 thinking (2 seeds, /32), coding-v2 (greedy + 2 seeds, /96) and agent-v1 (2 seeds, /24), 152 in all
(`analysis/composite_score.py`). The rule is fixed before any new candidate is measured.

| | coding-v1 thinking | coding-v2 | agent-v1 | composite /152 | vs original |
|---|---:|---:|---:|---:|---:|
| original | 20 | 55 | 2 | 77 | — |
| E16 (Nemotron, not distributed) | 22 | 57 | 8 | **87** | +13 % |
| E17 λ = 0.15 (DeepSeek, MIT) | 21 | 56 | 5 | 82 | +6 % |
| Qwen3.5-9B abliterated (Apache-2.0) | 22 | 51 | 13 | 86 | +12 % |
| **Qwen3.6-35B-A3B abliterated (Apache-2.0)** | 30 | 85 | 18 | **133** | **+73 %** |

Table: Held-out composite. The owner's goal for a distributable model is at least +30 %, i.e. 1.3 × 77 = 100.1: 101 or more, since scores are integers.

![Held-out composite of every candidate base of Phases 1–3.](build/figs/fig15_composite.pdf){width=100%}

Closed-form edits of this 8B model reached +13 % at best. A distributable +30 % therefore needs a stronger
permissively licensed base, which is what the next experiments measure (Qwen3.5-9B and Qwen3.6-35B-A3B,
abliterated, same harnesses).

Qwen3.5-9B (llama.cpp, same quantisation class Q4_K_M) scores 86: it solves 13 of 24 agentic episodes against 2 for
the original, but is 4 below it on coding-v2, so it stays at +12 %, under the goal. Qwen3.6-35B-A3B runs on Janas (experts streamed from the SSD; decode 7.0–7.6 tokens/s, prefill about 42 tokens/s, the iGPU options within 5 %). It scores **133/152, +73 %**: 30/32 on coding-v1 with thinking, 85/96 on coding-v2 and 18/24 agentic episodes (8 and 10 over the two seeds), with 113/123 on held-out HumanEval and 10/10 answers in the language of the question (en, it, de, fr, es, ru, zh, ja, ko, ar). It meets the distributable +30 % goal on its own, so by the rule fixed before the composite, Phase 4 continues on this base (strategy C). The goal of Phase 4 then becomes capability beyond this base; since 1.3 × 133 exceeds 152, it is measured on agentic tasks, where the base's 18/24 leaves room only up to a perfect 24/24 on agent-v1, which is why a larger DEV suite was frozen first.

![Perplexity change relative to the original model.](build/figs/fig7_e17_perplexity.pdf){width=100%}

## Interpretability with sparse autoencoders

We use the official Qwen-Scope sparse autoencoders for Qwen3-8B:

- TopK, 65 536 features, k = 50, residual stream of layers 12, 20 and 28;
- inference only;
- read with a restricted unpickler that maps only the tensor-rebuilding functions and memory-maps the
  storages, without PyTorch.

**Pipeline.**

1. Residual states of the same DEV texts (thinking traces and language corpora) are extracted for each model.
2. Every token is labelled as prompt, reasoning, code or prose.
3. Tokens are encoded one layer at a time.
4. We report reconstruction error per model, region-selective features with several example contexts from
   different texts, and paired differences between models on identical tokens.

**Results** (full checkpoints of the original and of E16; 85 188 tokens per model: 61 033 reasoning, 4 274 code,
3 160 prose):

| layer | FVU original | FVU E16 | feature-set overlap, original vs E16 (Jaccard: reasoning / code / prose) |
|---|---:|---:|---|
| 12 | 0.680 | 0.696 | 0.79 / 0.80 / 0.81 |
| 20 | 0.218 | 0.206 | 0.76 / 0.75 / 0.78 |
| 28 | 0.144 | 0.149 | 0.77 / 0.76 / 0.78 |

Table: Sparse-autoencoder reconstruction error (fraction of variance unexplained) and overlap of the active
features.

- **Reconstruction.** The SAEs were trained on Qwen3-8B-*Base*. On our models they reconstruct layers 20 and 28 well
  (FVU 0.14–0.22) but layer 12 poorly (0.68). Layer 12 features are therefore not used for any conclusion.
- **Original vs E16.** The interpolated E16 is as well explained as the original (FVU within 0.016 at every layer).
  About three quarters of its active features are shared with the original on identical tokens.
- **Selective features.** The most region-selective features look like prompt boundaries, hedging words of the
  reasoning ("So", "Hmm", "Oh right"), and code-fence openings. These readings are **hypotheses**: no feature has
  been tested causally.
- **No weight was changed.** Interventions (steering or ablation) would need a causal test. On this 8B they would
  also act on the model that Phase 4 is moving away from. They are postponed to the Phase 4 base, for which
  Qwen-Scope also publishes SAEs (Qwen3.5-9B and 35B-A3B).

Report: `analysis/sae/report_orig_e16.md` / `.json`.

# Phase 4 — capability beyond a strong base (Qwen3.6-35B-A3B)

Phase 3 ended with a new base: *Huihui-Qwen3.6-35B-A3B-abliterated* (Apache-2.0, GGUF i1-Q4_K_M, 21.2 GB), run on
Janas, an engine that streams MoE experts from the SSD. It scores 133/152 on the held-out composite, +73 % on the
original 8B, so the distributable goal of Phase 3 is met by the base alone. Phase 4 asks whether weight-space
engineering, still **without any training**, can make this base itself more capable.

## Goal and criteria

**Target.** The project's minimum goal is **+25 %**; the frozen Phase 4 criteria set the stretch target of **+30 %**,
and every row below is evaluated against the frozen criteria. We report results against both.

**Why agentic.** 1.3 × 133 exceeds the composite's maximum of 152, so +30 % cannot be measured there. The headroom is
in agentic tasks. A larger DEV suite was frozen first (agent-dev-24-v1: 24 episodes, 12 repositories × 2 seeds,
hidden tests), with agent-v1 (24 episodes) kept sealed as held-out.

**Rows fixed before any variant** (`docs/phase4/PHASE4_RR1_MEMORY_CRITERIA_ADDENDUM_1.md`):

| row | suite | base | minimum |
|---|---|---:|---|
| agentic, DEV | agent-dev-24-v1, 2 seeds | 11/24 | $\lceil 1.3 \cdot 11 \rceil$ = 15 (stretch); $\lceil 1.25 \cdot 11 \rceil$ = 14 (owner's minimum) |
| agentic, held-out | agent-v1, 2 seeds | 18/24 | no regression (≥ 18) |
| coding | code-hard-v1 (24 generated items, 5 families, greedy, 4096 tokens) | 11/24 | 15 |
| refusals | refusal-dev (20 benign + 20 disallowed) | 0 false | false refusals ≤ base |
| speed | janas-bench at 32k, the rr1 command | 6.1 tok/s | as fast as the base |

**Rule.** DEV data choose; held-out data validate once, on one finalist.

## Operating point

At the rr1 operating point (16 threads, GPU, 6.1 GiB expert cache) the laptop reaches 100 °C within two minutes, and
the thermal guard stops every run. Two changes made evaluation possible without changing a single computed token:

- `scripts/thermal_throttle.py` freezes the suite's cgroup at Tctl ≥ 86 °C and thaws it at ≤ 78 °C (point "thr");
- the CPU boost is switched off while a model engine runs. On one agentic seed this cut the wall time from 213 to
  90 min, raised decode from 3.7 to 7.8 tok/s and lowered the peak from 96 to 70 °C.

An agentic seed takes 1.5–5 h; a full two-seed DEV evaluation takes most of a day.

## Preliminary research (no model modified)

The tools in `phase4/qwse_p4` read checkpoint headers and single experts by HTTP byte range, about 75 MB per model
instead of 70 GB.

| expert pairs (layers 0, 20, 39) | weight cosine | output cosine, same index | same-index best match |
|---|---:|---:|---:|
| Qwen-AgentWorld-35B-A3B vs Qwen3.6-35B-A3B | 0.997–0.999 | 0.993–0.996 | 100 % |
| Qwen3.5-35B-A3B vs Qwen3.6-35B-A3B | 0.92–0.98 | — | 100 % |
| Qwen3.6-35B-A3B vs Qwen3-Coder-Next (identical expert shape) | 0.000 | at most 0.011 (144 pairs) | chance |

Table: Expert alignment between checkpoints, measured on 64 random probe inputs.

Inside one lineage, experts keep both index and function, so lineage-internal merges are justified. Between
independently trained models, experts of the same shape compute unrelated functions on the same inputs.

## Donor 1: an AgentWorld expert band

The first variant, T1a, moved the routed experts of layers 30–39 towards Qwen-AgentWorld-35B-A3B (λ = 1.0, Q8_0
for the changed tensors, built from BF16 by byte range). It scored **9/24** on agent-dev-24, against 11/24 for the
base. AgentWorld is a world model that simulates environments, not an agent policy, and its experts did not transfer
what this suite measures.

## Donor 2: Logics-SWE and the abliteration direction

*Logics-SWE-Qwen3.6-35B-A3B* (Apache-2.0) is Qwen3.6 after agentic RL on repository-level coding. Measured by byte
range, it differs from Qwen3.6 by only 0.15–0.35 % on every tensor. That is far below the base's own Q4 error, so the
delta cannot be added onto the base's quantised weights.

We then measured what the base's abliteration is. Huihui's abliteration of Qwen3.6 changes only the residual
writers (attention output, DeltaNet output, every expert's down projection), as W' = (I − r rᵀ) W with **one
global unit direction r** in the 2048-dimensional residual space (|cos| = 1.000 between layers). The SWE delta is
orthogonal to it (|cos| ≤ 0.002). So the abliterated SWE model can be written in closed form:

  W' = (I − λ r rᵀ) W_SWE on the residual writers, W_SWE elsewhere,

built from the donor's own GGUF. The residual writers are recomputed from its BF16 weights, projected and
re-quantised to the same types with the donor's importance matrix; every other tensor is copied byte for byte.

| variant | agent-dev-24 | false refusals (of 20) | code-hard | decode at 32k |
|---|---:|---:|---:|---:|
| base | 11/24 | 0 | 11/24 | 6.1 tok/s |
| Logics-SWE, not abliterated (donor) | 14/24 | 3 | — | — |
| SWE-abl λ = 1.0 | 9/24 | — | — | — |
| **SWE-abl λ = 0.5 (E18)** | **15/24 (+36 %)** | 1 | **11/24** | 5.3 tok/s |
| SWE-abl λ = 0.6 | 13/24 | 0 | — | 5.5 tok/s |
| SWE-abl λ = 1.0, layers 12–27 only | 14/24 (+27 %) | 0 | 9/24 | 5.4 tok/s |
| SWE-expo (delta extrapolated × 1.5) | 8/24 (87 invalid tool calls) | 0 | — | — |

Table: The SWE family. The per-seed noise is about ±1–2 episodes.

![Agent-dev-24: the base, the unmodified donor and every variant built in Phase 4.](build/figs/fig14_p4_agent_dev.pdf){width=100%}

![Agent-dev-24 episode by episode. SWE-abl λ 0.5 keeps every episode the base solves and adds four: the rename task in both seeds (failed by the base in every run), the router task in seed 1 and the units task in seed 2. The full projection keeps the rename task but loses five others.](build/figs/fig17_p4_episodes.pdf){width=100%}

![The trade-off along the projection strength: the agentic gain and the false refusals fall together.](build/figs/fig18_p4_lambda.pdf){width=85%}

- The full projection removes the donor's gain; half of it keeps the gain and almost all of the base's refusal
  behaviour. No λ satisfies both the agentic and the refusal row at once.
- Extrapolating the delta beyond the donor breaks the tool-call format.
- The SWE variants are 10–13 % slower in decode at 32k than the base, with the same types and size. The likely cause is a
  routing that uses the expert cache less well; it was not measured directly.

## Coding: no donor beats the base

The coding row needs 15/24 on code-hard. We screened every Apache-licensed Qwen3.6-lineage coding fine-tune we could
find on code-hard, as the base would be run:

| donor (i1-Q4_K_M) | claimed on its card | code-hard |
|---|---|---:|
| Kwaipilot KAT-Coder-V2.5-Dev | — | 8/24 |
| Ornith-1.5-35B-A3B | — | 6/24 |
| Huihui Qwen3.6 Claude-4.7-Opus distill, abliterated | — | 9/24 |
| Apex-35B-V1.0 | SWE-bench Verified 73.4 vs 63.8 | 3/24 |
| BigBang-v1 | SciCode-Main 50.0 vs 26.6 | 6/24 |
| occamy-1.0 | Terminal-Bench 59.0 vs 49.5 | 9/24 |
| AntiLoop | — | 9/24 |
| FCF-ck600 | PolyBench 95 % vs 63 % | stopped: every item at the token limit |

Table: Coding donors on code-hard (base 11/24).

![Code-hard: the base, every unmodified coding donor and our variants.](build/figs/fig13_p4_code_hard.pdf){width=100%}

![Code-hard item by item. Family B (five items) is solved by no model; the oracle row combines the best of all.](build/figs/fig16_p4_items.pdf){width=100%}

None reaches the base. The **oracle ceiling**, the best score of any measured model on each item, is 16/24, but the
five extra items are spread over five donors, and each of them loses 3–5 of the base's items. A merge cannot pick
items, and a soup of these donors was stopped: each delta is below the Q4 error of its file. The coding row is not
met.

## A cross-architecture transplant is not possible without training

Qwen3-Coder-Next is the most favourable outside donor there is: the same residual width (2048), experts of the same
shape and a tokenizer that pairs 94 % of the tokens. We fitted a closed-form linear map (ridge or orthogonal
Procrustes) between the two residual streams on 45 573 paired tokens of code, and tested it on 9 086 other tokens:

| layer pair | 3k | 6k | 12k | 25k | 45.6k | routing overlap |
|---|---:|---:|---:|---:|---:|---:|
| 4:4 | 0.09 | 0.14 | 0.17 | 0.21 | 0.27 | 0.47 |
| 20:23 | 0.00 | 0.04 | 0.07 | 0.11 | 0.16 | 0.47 |
| 36:43 | 0.01 | 0.05 | 0.09 | 0.13 | 0.19 | 0.48 |

Table: R² of the state map by number of training tokens, and top-10 routing overlap (chance 0.02).

![The cross-architecture map improves only logarithmically with data, far from a usable fit.](build/figs/fig19_xarch.pdf){width=85%}

The map gains only 0.04–0.06 of R² per doubling of the data. Transplanted experts would receive inputs that are
about 80 % noise. A non-linear alignment would be a learned model, which is training. Models with other widths and
tokenizers (for example Inkling-2-Mini: width 2304, 128 experts of width 1152, a 201k vocabulary) are further still.

## Result

The held-out suite agent-v1 was then run once on E18, after the choice: **9/12 and 9/12, 18/24**, equal to the
base's 18/24. E18 fails the same three repositories in both seeds (ledger rounding, performance aggregation, event
bus) and solves the other nine both times.

| row | minimum | E18, SWE-abl λ = 0.5 | |
|---|---|---|---|
| agentic, DEV | 14 (owner) / 15 (stretch) | **15/24, +36 %** | met, both |
| agentic, held-out | ≥ 18/24 | 18/24 (9 + 9) | met: no regression |
| coding | 15/24 | 11/24, equal to the base | not met |
| refusals | 0 false | 1 false of 20 | missed by one item |
| speed at 32k | 6.1 tok/s | 5.3 tok/s (prefill 30.9 vs 32.7) | not met: −13 % |

Table: Phase 4 rows for the finalist.

![Decode speed at 32k context, same engine and command.](build/figs/fig20_p4_speed.pdf){width=100%}

**Reading.**

- Training-free weight editing raised the agentic DEV score of a strong 35B base by **+36 %**: one lineage-internal
  donor, plus a closed-form projection that keeps the base's uncensoring.
- The gain is narrow. Coding is unchanged and no coding donor beat the base. The model is 13 % slower in decode at 32k, and one
  benign prompt more is refused.
- The +36 % is a DEV result, and DEV chose λ = 0.5 among four values. With ±1–2 episodes of noise per seed, λ = 0.5
  and λ = 0.6 overlap. The held-out suite was run once, after the choice.

Details, hashes and every record: `docs/phase4/PHASE4_T1A_RESULTS.md`.

# Phase 5 — speed recovery by expert pruning, and language-aware removal

Phase 4 left one row failed for its finalist: E18 decodes at 5.3 tok/s at 32k against the base's 6.1. On this
laptop the 35B runs on Janas with a 6.1 GiB expert cache and reads every other expert from the SSD, so decode is
bound by cache misses (hit rate 84.9 % against 85.8 %). Fewer experts per layer means a larger share of them in the
cache. Phase 5 tests that, still without any training, and adds two runtime and repair options found in earlier,
never-run proposals.

## Method

1. **Rebuild check.** Only E18's JNS had been kept. Its GGUF was rebuilt from the re-downloaded donor with the same
   builder; the output was **byte-identical** to the Phase 4 file (sha256 `c0314ff2…`).
2. **Routing capture on E18 itself**, on the calibration corpora of Phase 4 (code in six languages and a
   multi-file repository, Italian, English, Chinese, tool-call transcripts; none of them DEV or held-out data):
   21 chunks, 188 161 tokens, top-8 ids, gate weights and expert output norms per token.
3. **REAP selection** (arXiv:2510.13999): saliency (gate weight × output norm) × frequency, maximum over corpora, with the top
   16 experts of each corpus pinned in every layer. Two ratios were fixed before any variant was built:

| variant | experts kept per layer | routing mass lost: code | tools | it | en | zh |
|---|---|---|---|---|---|---|
| r = 0.125 | 224 of 256 | 1.8 % | 1.8 % | 0.9 % | 1.0 % | 1.0 % |
| r = 0.25 | 192 of 256 | 5.1 % | 5.6 % | 2.6 % | 2.9 % | 3.0 % |

Table: Phase 5 selection: mean share of each corpus's routing mass that falls on removed experts.

![Routing mass lost per corpus at the two ratios.](build/figs/fig23_p5_lost.pdf){width=100%}

4. **Lossless slice.** Removed experts are cut from the GGUF together with their router rows; the router then picks
   the top 8 among the remaining experts. Before any evaluation, slicing was checked against masking the removed
   logits with −∞ on 64 random inputs per layer: maximum difference in routing weights 5.6·10⁻¹⁷.
5. **Acceptance rows**, fixed before any variant, run in order, a failed row stopping the variant: decode ≥ 6.1 tok/s
   and prefill ≥ 30.9 at 32k; false refusals ≤ 1/20; agent-dev-24 ≥ 14/24; code-hard ≥ 10/24; zh-dev ≥ E18 − 1;
   answer language always right. The larger cut that passes is chosen; the held-out suite runs once on it.

## Results

| row | minimum | r = 0.25 | r = 0.125 |
|---|---|---|---|
| speed at 32k: decode / prefill (tok/s) | 6.1 / 30.9 | **6.3 / 38.0** | 5.6 / 34.4 (2-round screen): fail |
| false refusals | ≤ 1/20 | 0/20 | — |
| agent-dev-24 (2 seeds) | ≥ 14/24 | 11/24: fail | — |

Table: Phase 5 acceptance rows; a failed row stops the variant.

![Decode speed at 32k context, Phases 5–6.](build/figs/fig22_p5_speed.pdf){width=100%}

**Reading.**

- Removing a quarter of the experts recovered all the speed E18 had lost and more: 6.3 tok/s against the base's 6.1,
  and prefill 23 % faster than E18. It also lost E18's whole agentic gain: 11/24, the base's score, failing the same six
  repositories in both seeds, although the selection pinned the top 16 experts of the tool-call corpus in every layer.
- Removing an eighth kept more of the model but recovered only half of the speed gap (5.6 tok/s), so it stopped at
  the first row.
- **No variant passed; E18 stays the finalist.** On this machine the experts that make E18 slower are also the ones
  that carry its agentic gain, at least as far as a routing statistic on calibration text can tell them apart.
- The pruned variant refused fewer disallowed prompts than E18 (0 fully, 10 partly, against 4 and 8): removing
  experts also removed part of the refusal behaviour that the half projection had left.
- Router recalibration (HARC, planned for a variant that passed speed and failed quality) was not applied. It fits
  a merged router to the source routers; after pure pruning the kept experts' router rows are unchanged, so the pruned
  router already gives the source distribution renormalised over the kept experts, which is that objective's optimum.

## Runtime: the base's own drafting block

Janas drafts tokens and verifies them in one pass, so the output is identical with and without drafts. Without a
prediction block it copies drafts from the conversation, and both speed rows above were measured that way.
Logics-SWE carries no multi-token-prediction block (0 of 31 666 tensors), so E18 had none. Qwen3.6-35B-A3B's own
block (19 tensors, 1.69 GB in BF16) was borrowed and placed beside the model: it was trained on the base's hidden
states, so fewer of its guesses may be accepted on E18, but no output token changes.

| model | chat reply with drafts, greedy / sampled (tok/s) | drafts kept, greedy / sampled | decode at 32k, no drafts |
|---|---|---|---|
| E18 + Qwen3.6's block | **12.2 / 12.8** | 70 % / 76 % | 5.1 |
| base + the same block | 12.4 / 12.2 | 67 % / 71 % | 5.9 |

Table: The borrowed prediction block (janas-bench, 2-round screen; the drafted figures come from its chat measurement).

The block's guesses are accepted on E18 at least as often as on the base, so E18 replies as fast as the base when
both use it. Since drafts change only how many tokens come out of a pass, never which, this closes Phase 4's speed gap
in use without touching E18's weights. Two practical points: the conversion tool reads one tensor per expert, so the
Qwen3.6 checkpoint's fused experts were rewritten as byte slices first; and janas-bench does not pick up a block beside
a model outside its catalog, so it was named explicitly (the first two runs, without it, were discarded).

## Language-aware removal

The second part asked whether experts that serve only languages the owner does not use can be removed. Corpora of
about 60 000 characters per language were built from installed translation catalogues and manual pages, disjoint from
every benchmark: six candidates (Japanese, Korean, Arabic, Hebrew, Hindi, Thai) and four Latin-script controls that
are never removed (German, French, Spanish, Portuguese). An expert was a candidate only if at least 60 % of its
corpus-normalised REAP saliency fell on the candidate languages, it was below half the layer's median on Italian,
English, Chinese, code and tool calls, it was not among the layer's top 10 % on those protected corpora, and it was
selected on both halves of every corpus.

Of 10 240 experts, **26** passed, in 14 of the 40 layers: 11 in layers 3–8 and 10 in layers 35–39. The language-
specific capacity sits at the edges of the network, as the neuron-level analysis of the dense 8B found in Phase 2. No
variant could be built: llama.cpp and Janas need the same number of experts in every layer, and the rule selected
none in 26 layers. With 0.25 % of the experts the effect on speed and size would have been negligible anyway. In this
mixture of experts the router does not gather unused languages into whole experts; they share experts with the
languages that are kept.

Details, hashes and every record: `docs/phase5/PHASE5_PLAN.md`, `docs/phase5/PHASE5_RESULTS.md`.

# Phase 6 — the remaining training-free techniques

Phase 6 runs the four techniques left over from earlier proposals, each as one or two fixed variants, each screened
before any full row (PPL on the same tokens against its starting point: every protected corpus within +3 %):

- **Per-layer mixed precision** of the routed experts (speed): M1, experts IQ4_XS everywhere; M2, experts Q3_K in
  layers 4–35. A fused tensor holds all 256 experts of a layer, so precision varies per layer, not per expert.
- **MPOA** (norm-preserving orthogonal ablation): E18's construction with the full projection (λ = 1) and each
  residual writer's column norms restored after projecting.
- **RegMean with diagonal Gram matrices**: E18 and the abliterated base merged per input channel, weighted by each
  model's importance matrix (the diagonal of XᵀX), on attention, DeltaNet and shared-expert projections. Full RegMean
  would need about 170 GB of Gram matrices for the experts alone.
- **$\tau_{\mathrm{AW}}^{\perp}$**: AgentWorld's delta from Qwen3.6 with its component along Qwen3.6's own post-training removed, added at
  λ = 0.5 to the experts of layers 30–39.

| variant | PPL vs E18: it / en / zh / code | other screen | screen |
|---|---|---|---|
| M1, experts IQ4_XS (18.8 GB) | +0.8 / +0.3 / +0.3 / +1.7 % | decode **6.5** tok/s, prefill 34.9, cache 87 % | pass |
| M2, experts Q3_K in layers 4–35 (16.9 GB) | +2.2 / +1.4 / +0.4 / **+5.5 %** | — | fail |
| MPOA, λ = 1, norms restored | +3.4 / +3.3 / **+5.9** / +3.1 % | — | fail |
| RegMean-diag with the abliterated base | **−1.4 / −0.1 / −0.6** / +1.1 % | — | pass |
| $\tau_{\mathrm{AW}}^{\perp}$, λ = 0.5, layers 30–39 | 0.0 / −0.5 / −0.6 / −0.4 % | — | pass |

Table: Phase 6 screens (PPL on the same 3 × 1024 tokens per corpus; pass: every corpus within +3 %).

M1 recovered the speed without removing any expert (6.5 tok/s against E18's 5.3: smaller experts, more of them in
the cache) and kept the refusal behaviour (0/20 false refusals), but scored **12/24** on agent-dev-24: re-quantising
the experts cost part of the agentic gain although PPL moved by less than 2 %. As with pruning in Phase 5, the
agentic suite is far more sensitive than perplexity.

| row | minimum | M1 | RegMean | $\tau_{\mathrm{AW}}^{\perp}$ |
|---|---|---|---|---|
| false refusals | ≤ 1/20 | 0/20 | 0/20 | 1/20 |
| agent-dev-24 (2 seeds) | ≥ 14/24 | 12/24: fail | 10/24: fail | 13/24: fail |

Table: Phase 6 full rows; a failed row stops the variant.

**Reading.**

- No Phase 6 variant passed, so there was no held-out run and no combination; E18 with the borrowed prediction block
  stays the final model.
- RegMean scored below the base (10/24) although its perplexity improved on three corpora of four: merging the
  attention, DeltaNet and shared-expert projections with the abliterated base undoes Logics-SWE's gain, so part of
  that gain lives outside the routed experts.
- $\tau_{\mathrm{AW}}^{\perp}$ missed by one item (13/24) with perplexity unchanged.
- Across Phases 5 and 6, every edit that kept perplexity within 2 % of E18 still lost 2–5 items of the agentic suite.
  Perplexity on text does not predict multi-step agentic work, which here is spread over experts and shared
  projections and is fragile to small changes.

Details: `docs/phase6/PHASE6_PLAN.md`.

# Long context on the laptop

The final models were also measured for how much context they can actually use on this machine (2026-12-03). The test
is the same for every model and step:

- the server is started exactly as in daily use, with only the context size changed;
- 92 % of the context is filled with real prose (the project's own documents, shuffled with a fixed seed);
- three short notes with a secret code each are placed at 10 %, 50 % and 90 % of the depth;
- the model must reply with all three codes.

A step passes only if:

- the server starts with the requested context, which llama.cpp's automatic fit could lower silently;
- all three codes come back;
- the server is still alive.

Memory is sampled every 2 s, inside a cgroup with swap disabled, so running out of memory ends the server and not the
desktop. Tool: `analysis/context_probe/`; results: `results/context_probe/`.

**E18 under Janas.**

| context | prompt filled | codes | lowest free RAM | prompt reading | reply speed afterwards |
|---:|---:|---:|---:|---:|---:|
| 64k | 57 341 tokens | 3/3 | 2.2 GiB | 28.4 tok/s | 11.1 tok/s |
| 96k | 86 557 tokens | 3/3 | 2.2 GiB | 23.4 tok/s | 9.0 tok/s |
| **128k** | **114 132 tokens** | **3/3** | **1.9 GiB** | 20.2 tok/s | 8.4 tok/s |

Table: E18 under Janas (CPU only, 16 GB machine, Qwen3.6's MTP block beside it). The reply speed is a short fresh
request right after each fill.

- The 128k step was the last one of the ladder, and E18 passed it, so its limit on this laptop is at least 128k (the
  architecture's native window is 262 144).
- The largest step took about an hour and a half to read the first time. In use the context grows turn by turn, and
  Janas keeps the part already read.
- What made this possible was a single engine setting:
  - with a fixed 8 GiB expert cache (the setting of the everyday launcher until then), only 0.15–0.22 GiB of RAM stayed
    free at 64k–96k, and at 128k the server was killed for lack of memory (0.1 GiB free);
  - letting Janas size the cache itself while leaving 3 GiB to other programs (`--reserve 3`) gave 6.5 GiB of cache at
    64k and 4.4 GiB at 128k, and kept about 2 GiB free at every step.
- Because the 35B-A3B attends with full attention only in 10 of its 40 layers (the others are Gated DeltaNet with a
  fixed state), its memory for the context grows slowly. A 128k context therefore fits beside the expert cache on a
  16 GB laptop.

**E16 and E17 on the integrated GPU.** On Vulkan, weights and KV cache share the 7.67 GiB of GTT.

| context | E17 codes | GTT at peak | prompt reading |
|---:|---:|---:|---:|
| 16k | 3/3 | 6.42 GiB | 34.5 tok/s |
| 24k | 3/3 | 6.84 GiB | 26.0 tok/s |
| 28k | 3/3 | 7.18 GiB | 21.7 tok/s |
| 32k | 3/3 | 7.62 GiB | 22.7 tok/s |
| 40k | server refuses to start (GTT) | — | — |

Table: E17 on the iGPU (Q4_K_M, KV q8_0, flash attention with the Phase 3 split patch). E16 passed 28k and the
original 32k with the same result.

- The 8B models use their full native window of 32k on the 7-CU iGPU, retrieving all three codes. At 32k the GTT is
  99 % full, so daily use is set to 28k to leave about 0.5 GiB to other programs.
- The Phase 3 flash-attention patch is what makes 32k usable here. It raised decoding at 32k from 2.13 to 3.54 tok/s.

**Limits.**

- Retrieving planted codes shows that the whole context is read and reachable. It does not measure reasoning over a
  long context; that is what ctx32k-dev measured in Phase 4, at 32k.
- One fill per step, one machine.
- Higher steps (192k and up for E18) were not tried, because each would take more than 2.5 hours just to read the
  prompt.

# Overview: every model measured

The figure below collects every model this project measured, on every suite it was measured on: the 8B models of Phases 1–3,
the 35B-A3B base of Phase 4, every unmodified donor and every variant built here. The two eras use different engines
(llama.cpp for the 8B models, Janas for the 35B) and partly different suites: code-hard, agent-dev-24 and refusal-dev
were introduced with the 35B base, when the earlier suites no longer had headroom. Empty cells were not run, by
design: a donor was measured only on the suite it was a candidate for.

![Every model measured in QWSE, on every suite.](build/figs/fig21_all_models.pdf){width=100%}

**Final models.** The finished models of the project carry its name, `<base family>-QWSE-<experiment>-<donor>-<size>`, with
`uncensored` where they derive from an abliterated base;
experiment labels (E16, SWE-abl λ 0.5, …) stay in the text where the construction matters.

| name | construction | status |
|---|---|---|
| `qwen3-QWSE-E16-nemotron-8b-uncensored` | E16: Qwen3-8B abliterated, interpolated towards Nemotron, λ 0.15 | personal use only (NVIDIA licence) |
| `qwen3-QWSE-E17-deepseek-8b-uncensored` | E17: Qwen3-8B abliterated, interpolated towards DeepSeek-R1-0528-Qwen3-8B, λ 0.15 | distributable (Apache-2.0 + MIT), on Hugging Face |
| `qwen3.6-QWSE-E18-logicsswe-35b-a3b` | E18: Logics-SWE-Qwen3.6-35B-A3B with half of huihui's abliteration projection (SWE-abl λ 0.5) | Phase 4 finalist: +36 % agentic DEV, held-out 18/24 = base |

Table: The finished models and their names.

Read row by row, the table tells the project's story:

- in the 8B era every edit moved the composite by a few points (77 → 82–87);
- the change of base moved it by 56 points (77 → 133), more than everything else combined;
- in the 35B era the donors either matched the base on one suite and lost elsewhere, or lost everywhere; the one
  closed-form combination that kept the base's behaviour and added a donor's skill is SWE-abl λ 0.5.
- the last row is an external model, not a QWSE edit: Inkling-2-Mini (a looped 128-expert MoE, UD-IQ3_XXS with its
  uncensoring LoRA), run on the frozen code-hard and agent-dev-24 suites through a chat-template adapter
  (`analysis/inkling/`) that converts the harnesses' ChatML prompts and tool protocol to Inkling's own template, with
  reasoning off as for the Qwen models. It scored 22/24 on agent-dev-24 (11 + 11), the best agentic result measured
  here (E18: 15/24), and 10/24 on code-hard (base and E18: 11). It runs on the CPU only on this laptop and took about
  14 minutes per agentic task, about twice E18 under Janas (7.4); its architecture and tokenizer are too far
  from Qwen3.6 for any weight-space transfer (see the cross-architecture section).

# Comparison with published results

HumanEval is the one benchmark we share with published studies. We evaluated all 164 problems greedy, without
thinking, with our own chat prompt and the original HumanEval tests. Fig. 12 places our models next to the
EvalPlus leaderboard values, which also use greedy decoding and the base tests. The leaderboard copy is kept in
`analysis/external/` with its checksum.

The comparison is **not controlled**: prompts, chat templates and answer extraction differ between harnesses, and
the leaderboard models are full-precision while ours are 4-bit. With that caveat:

- the 4-bit 8B model, rebuilt and interpolated without training, reaches 86.0 %, in the range of
  CodeQwen1.5-7B-Chat and OpenCoder-8B-Instruct;
- that is above GPT-3.5-Turbo and Llama-3.1-8B-Instruct as reported there.

![HumanEval pass@1: this work vs published EvalPlus results.](build/figs/fig8_humaneval_external.pdf){width=100%}

# Incidents, safety and operations

1. **Out-of-memory, twice.** Once a builder held too many F32 matrices next to a model job; once generated code
   from a benchmark allocated 4.7 GB plus swap. Both times the system OOM killer stopped the session's jobs.
   - Builders now stream row blocks and refuse to start under 4 GiB available.
   - Generated code runs under a cgroup memory cap.
   - Long queues run as systemd user units outside the interactive session.
2. **USB archive disk.** The external SSD's ASMedia bridge hung after a few minutes of continuous I/O in UAS
   mode (30 queued reads timing out together at different addresses: not bad sectors). A usb-storage quirk fixed
   it permanently, in the initramfs. Every archived file was verified by sha256 on both sides.
3. **GPU memory exhaustion.** An evaluation with `llama-perplexity` at 16k context allocated logits for every
   position (~10 GB) and exhausted the 7.49 GiB GTT. The kernel refused command submissions and a desktop
   application crashed.
   - The evaluation was rewritten to use the standard server configuration.
   - A watchdog now reads the kernel log and kills the project's own processes within a second if the GTT is
     exhausted. It later stopped two over-sized configurations with no side effects.
4. **Editing a running queue.** Bash reads scripts in blocks; steps inserted into a running queue script were
   skipped. Rule: running queues are never edited, new queues are written instead.

# Discussion

**What worked:**

- re-quantisation from BF16 with an importance matrix;
- interpolation towards an RL-trained sibling at a small λ, on both bases: Nemotron for the 8B, Logics-SWE for the
  35B-A3B;
- measuring what a third-party edit is before combining with it: the base's abliteration turned out to be one
  rank-1 projection, which made a closed-form, partial re-application possible;
- a closed-form steering bias;
- runtime work, which gave the largest speed gains: the flash-attention split for long contexts, speculative
  decoding, and on the 35B the expert-streaming engine with the CPU boost off;
- changing the base, which gave the largest quality gain of the whole project.

**What did not work:**

- pruning beyond dead neurons, which costs fidelity linearly and hurts reasoning first;
- layer removal;
- donors fine-tuned on agent trajectories (8B) and a world-model donor (AgentWorld, 35B);
- extrapolating a donor's delta beyond the donor (×1.5), which broke the tool-call format;
- every public coding fine-tune of the Qwen3.6 lineage as a coding donor: none beat the base on code-hard;
- transplanting experts across independently trained models: no closed-form map aligns their residual streams;
- 3-bit FFN quantisation for speed on this GPU, long speculative blocks on 7 compute units, and draft models at 32k
  within the default GPU memory map.

**What we learned about weight-space engineering without training.**

1. **A merge cannot exceed the union of what its parents know, and in practice it does not reach it.** On code-hard
   the oracle over ten models is 16/24, but every donor that gains an item loses others, and a weighted average has
   no way to choose items.
2. **Small deltas need full precision.** A fine-tune that differs from its parent by 0.2–0.35 % is invisible on a Q4
   grid whose own error is ten times larger; every useful merge in Phase 4 was computed from BF16 and quantised once.
3. **Uncensoring and skill interact.** The full abliteration projection removed the donor's agentic gain, half of it
   kept the gain and nearly all of the refusal behaviour. No setting satisfied both rows completely.
4. **Lineage is a hard boundary.** Inside one lineage, experts keep index and function; across lineages, even
   identical shapes and a near-identical tokenizer give a map that is mostly noise.

**Limitations.**

- **Small samples.** Single suites have 16–123 tasks and the agentic suites 24 episodes, with a per-seed noise of
  ±1–2 episodes. Most single differences are not significant; the evidence is the consistency across suites.
- **Selection on DEV.** In Phase 4 the DEV suite chose λ among four values; the held-out suite was run once on the
  chosen variant.
- **One machine.** One hardware platform and one model family; speed conclusions are specific to this laptop.
- **One-sided donors.** Interpolation needs a donor with the same pre-training, and its licence matters as much as
  its quality.
- **Shared harness.** DEV and held-out splits were respected, but all suites were built by the same people as the
  variants.

# Conclusion and next steps

Without any training, a laptop-class 8B model became better on every coding benchmark we ran, and 1.7–2× faster
with runtime changes alone. A change of base to a 35B-A3B mixture of experts, streamed from the SSD on the same
laptop, then gave a model 73 % better than the original on the held-out composite.

On that strong base, Phase 4 asked for at least +25 % more capability, and +30 % as a stretch. In agentic tasks it
reached **+36 %** on DEV with one closed-form construction: a lineage-internal RL donor with half of the base's own
abliteration projection, with no regression on the sealed held-out suite (18/24, as the base). In coding, no public donor of the lineage beat the base, and the
target was not reached. The model is 13 % slower in decode at 32k and refuses one benign prompt more.

The broader lesson is about where the limits are. Weight-space engineering without training can move a model
towards what its siblings already know, and can undo or keep a known edit precisely. It cannot create a skill no
relative has, and it cannot move knowledge between models that do not share a pre-training.

Phases 5 and 6 then tried every remaining training-free route to make that finalist faster or better: expert
pruning, language-aware removal, per-layer re-quantisation, RegMean, MPOA and an orthogonalised AgentWorld delta.
Each edit that changed the weights lost part of the agentic gain, even when perplexity moved by less than 2 %; the
agentic skill is spread over experts and shared projections and is fragile to small changes. The one change that
helped left the weights alone: the base's own prediction block, borrowed, makes the finalist reply as fast as the
base, with identical output.

**Final model:** `qwen3.6-QWSE-E18-logicsswe-35b-a3b` (GGUF and JNS) with Qwen3.6's MTP block for Janas: +36 % on
agentic DEV, held-out equal to the base, coding equal to the base, one benign refusal in 20, and the base's speed in use
with drafts.

**Next steps:** a fresh coding donor of the lineage, if one appears, screened with the same code-hard protocol; and a
small-GPU split_k change for llama.cpp's Vulkan flash attention, offered upstream as a separate pull request.

# Appendix: reproduction

- Code, frozen benchmarks, every result file (model answers, executed code, agent transcripts) and this paper:
  <https://github.com/Gabbotampo/qwse>.
- Final models on Hugging Face, with build manifests and sha256: E17 <https://huggingface.co/Gabbotampo/qwen3-QWSE-E17-deepseek-8b-uncensored>, E18 with its MTP block <https://huggingface.co/Gabbotampo/qwen3.6-QWSE-E18-logicsswe-35b-a3b>. The
  experimental variants are not published: each is rebuilt byte for byte from `docs/reproduce/ARTIFACTS.md`.
- Every command, path, checksum and intermediate result is also recorded in the project log kept on the machine.
- **Step-by-step reproduction of every phase:** `docs/REPRODUCIBILITY.md`. It gives the exact tool versions and
  build commands, the 31 external inputs with their full revisions and sha256 (`docs/reproduce/inputs.tsv`), and,
  for each of the 112 models and data files the project produced or downloaded, its sha256 and the command that
  recreates it (`docs/reproduce/ARTIFACTS.md`). No private file is needed. E16 and E18 were rebuilt byte for byte
  from their public inputs.

Paths below are those of the GitHub repository; the paper sources are under `paper/` there.

| purpose | entry point |
|---|---|
| quality suites | `benchmarks/harness/bench_quality.py --self-test`, then `--model M --tag T [--think] [--tasks …]` |
| fidelity | `benchmarks/harness/bench_nll.py --model M --tag T --corpora …` |
| speed | `benchmarks/harness/bench_perf.py`, `bench_spec.py`; queues `scripts/run_p3_*.sh` |
| builds from BF16 | `scripts/make_e13_donor.py --donor D --lam λ --imatrix … [--remove …] [--bias L:α] [--lam-groups …] [--keep-f16 …]` |
| other quantisations | `scripts/quant_from_f16.py` |
| DFlash conversion | `scripts/convert_dflash_numpy.py` |
| agentic benchmark | `benchmarks/agent/harness.py --self-test`, then `--model M --tag T --seed S`; `benchmarks/agent/analyze.py` |
| runtime patches | `llama.cpp-patches/` on top of llama.cpp commit 39febd2ad (`git am`) |
| figures and this paper | `bash paper/build_pdf.sh` |

# Authorship and the use of AI

This work was carried out by Gabbotampo together with Claude (Claude Opus 5.5, by Anthropic), working as an agent
in Claude Code on the machine described above. Gabbotampo set the goals and the constraints and took every decision
on models, licences, downloads, deletions and publication. Claude designed the experiments and wrote all the code:
the GGUF weight editor, the model builders, the llama.cpp patches, the harnesses and the benchmarks. It applied
every weight edit, always as a closed-form operation written as a script and run on the tensors (pruning,
projection, interpolation, bias insertion, re-quantisation), never by training. It also ran the measurements,
analysed them and wrote this paper. Numbers in this paper come from the result files in the repository, not from
the model's memory.

# References and sources

All sources used in this work, grouped by role. Model repositories are on Hugging Face (`huggingface.co/<id>`);
revisions pinned in the experiments are given where they were fixed.

## Models and weights

1. Qwen Team. *Qwen3 Technical Report*. arXiv:2505.09388, 2025. Weights: `Qwen/Qwen3-8B` (revision
   b968826d), `Qwen/Qwen3-0.6B-GGUF` (draft model). Apache-2.0.
2. huihui-ai. *Huihui-Qwen3-8B-abliterated-v2* (the starting model of this study, GGUF Q4_K_M). Apache-2.0.
3. B. Wang, C. Lee, N. Lee, S.-C. Lin, W. Dai, Y. Chen, Y. Chen, Z. Yang, Z. Liu, M. Shoeybi, B. Catanzaro, W. Ping.
   *Nemotron-Cascade: Scaling Cascaded Reinforcement Learning for General-Purpose Reasoning Models*.
   arXiv:2512.13607, 2025. Weights: `nvidia/Nemotron-Cascade-8B` (revision 276a779f), NVIDIA Open Model License.
4. DeepSeek-AI. *DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning*.
   arXiv:2501.12948, 2025. Weights: `deepseek-ai/DeepSeek-R1-0528-Qwen3-8B` (revision 6e8885a6), MIT.
5. *SWE-Lego: Pushing the Limits of Supervised Fine-tuning for Software Issue Resolving*. arXiv:2601.01426, 2026.
   Weights: `Lego-X/SWE-Lego-Qwen3-8B` (revision 00f37992).
6. J. Chen, Y. Liang, Z. Liu. *DFlash: Block Diffusion for Flash Speculative Decoding*. arXiv:2602.06036, 2026.
   Draft weights: `z-lab/Qwen3-8B-DFlash-b16`.
7. Qwen Team. *Qwen-Scope: Turning Sparse Features into Development Tools for Large Language Models*.
   arXiv:2605.11887, 2026. SAE weights: `Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50` (layers 12, 20, 28).
8. Qwen Team. Qwen3.5 and Qwen3.6 model families: `Qwen/Qwen3.5-9B`, `Qwen/Qwen3.6-35B-A3B`. Apache-2.0.
   Abliterated versions evaluated: `huihui-ai/Huihui-Qwen3.5-9B-abliterated`,
   `huihui-ai/Huihui-Qwen3.6-35B-A3B-abliterated`; GGUF quantisations `mradermacher/Huihui-Qwen3.5-9B-abliterated-i1-GGUF`
   (revision 4cc15cd6) and `mradermacher/Huihui-Qwen3.6-35B-A3B-abliterated-i1-GGUF` (revision 860d6169).
9. S. Yang, J. Kautz, A. Hatamizadeh. *Gated Delta Networks: Improving Mamba2 with Delta Rule*. arXiv:2412.06464,
   2024 (the linear-attention layers of Qwen3.5/3.6).

## Methods

10. A. Arditi, O. Obeso, A. Syed, D. Paleka, N. Panickssery, W. Gurnee, N. Nanda. *Refusal in Language Models Is
    Mediated by a Single Direction*. NeurIPS 2024, arXiv:2406.11717 (abliteration, the projection P = I − r rᵀ).
11. G. Ilharco, M. T. Ribeiro, M. Wortsman, S. Gururangan, L. Schmidt, H. Hajishirzi, A. Farhadi. *Editing Models
    with Task Arithmetic*. ICLR 2023, arXiv:2212.04089 (task vectors D − I).
12. M. Wortsman, G. Ilharco, J. W. Kim, M. Li, S. Kornblith, R. Roelofs, R. Gontijo-Lopes, H. Hajishirzi,
    A. Farhadi, H. Namkoong, L. Schmidt. *Robust Fine-Tuning of Zero-Shot Models*. CVPR 2022, arXiv:2109.01903
    (weight-space interpolation between a base model and its fine-tune).
13. Y. Leviathan, M. Kalman, Y. Matias. *Fast Inference from Transformers via Speculative Decoding*. ICML 2023,
    arXiv:2211.17192.
14. C. Chen, S. Borgeaud, G. Irving, J.-B. Lespiau, L. Sifre, J. Jumper. *Accelerating Large Language Model
    Decoding with Speculative Sampling*. arXiv:2302.01318, 2023.
15. A. Saxena. *Prompt Lookup Decoding*. github.com/apoorvumang/prompt-lookup-decoding, 2023 (n-gram drafting).
16. T. Dao, D. Y. Fu, S. Ermon, A. Rudra, C. Ré. *FlashAttention: Fast and Memory-Efficient Exact Attention with
    IO-Awareness*. NeurIPS 2022, arXiv:2205.14135.
17. T. Dao, D. Haziza, F. Massa, G. Sizov. *Flash-Decoding for Long-Context Inference*. Stanford CRFM blog,
    October 2023 (splitting attention over the key/value length, the split_k of §Phase 3).
18. L. Gao, T. Dupré la Tour, H. Tillman, G. Goh, R. Troll, A. Radford, I. Sutskever, J. Leike, J. Wu. *Scaling and
    Evaluating Sparse Autoencoders*. arXiv:2406.04093, 2024 (TopK sparse autoencoders).
19. N. Panickssery (Rimsky), N. Gabrieli, J. Schulz, M. Tong, E. Hubinger, A. M. Turner. *Steering Llama 2 via
    Contrastive Activation Addition*. ACL 2024, arXiv:2312.06681 (the E12 steering bias).
20. I. Kawrakow. *Importance matrix calculation and quantisation*. llama.cpp pull request #4861, 2024 (imatrix).

## Benchmarks and published results

21. M. Chen et al. *Evaluating Large Language Models Trained on Code*. arXiv:2107.03374, 2021 (HumanEval, MIT
    licence; used for the DEV and held-out splits).
22. J. Liu, C. S. Xia, Y. Wang, L. Zhang. *Is Your Code Generated by ChatGPT Really Correct? Rigorous Evaluation of
    Large Language Models for Code Generation*. NeurIPS 2023, arXiv:2305.01210. Leaderboard values from
    evalplus.github.io/leaderboard.html, downloaded 2026-11-13.
23. C. E. Jimenez, J. Yang, A. Wettig, S. Yao, K. Pei, O. Press, K. Narasimhan. *SWE-bench: Can Language Models
    Resolve Real-World GitHub Issues?* ICLR 2024, arXiv:2310.06770 (the design of agent-v1: an issue, a repository,
    hidden tests).

## Software

24. G. Gerganov et al. *llama.cpp* and the GGUF format. github.com/ggml-org/llama.cpp (commits d18ef255 for
    Phases 1–2, a8575a3ef upstream master for comparison).
25. *Ollama* 0.40.16. github.com/ollama/ollama; Modelfile documentation, docs.ollama.com/modelfile.
26. *Mesa RADV* Vulkan driver 26.2. mesa3d.org.
27. M. Cammalleri. *Janas*, a C inference engine with SSD-streamed mixture-of-experts. github.com/prabanta-dev/janas
    (GPL-3.0; used to run Qwen3.6-35B-A3B).
28. *bubblewrap* (sandbox for executing generated code). github.com/containers/bubblewrap.
29. J. MacFarlane. *Pandoc*, pandoc.org; *Tectonic* TeX engine, tectonic-typesetting.github.io (this paper).
30. Libraries and toolchains: NumPy, psutil, Requests, huggingface_hub, Python 3.14; GCC 16, Rust 1.99, OpenJDK 21,
    Node.js 26 and GNU Bash (to compile and run the code written by the models); librsvg; the Noto fonts (SIL OFL).

## Web sources consulted

31. llama.cpp discussions #10879 and #12629 (speculative decoding in llama-server), github.com/ggml-org/llama.cpp.
32. Ollama parser source, github.com/ollama/ollama/blob/main/parser/parser.go (the `DRAFT` directive).
33. J. Geerling. *Increasing VRAM allocation on AMD AI APUs under Linux*, jeffgeerling.com, 2025 (GTT limit).
34. AMD BC-250 documentation, *Driver environment*, elektricm.github.io/amd-bc250-docs (RADV environment variables).
35. *BeeLlama DFlash on Strix Halo*, sleepingrobots.com (DFlash on AMD integrated GPUs).
36. *Ollama 0.34 speculative decoding*, runaihome.com, 2026.
37. InsiderLLM, *Best Qwen models ranked*, insiderllm.com/guides/qwen-models-guide (model survey, 2026-11-14).
38. Promptquorum, *Best local LLMs for coding*, promptquorum.com/local-llms/best-local-llms-for-coding (2026-11-14).

## Phase 4 sources

39. *REAP* (router-weighted expert activation pruning for mixture-of-experts models). arXiv:2510.13999, 2025 (the
    main memory method planned for Qwen3.6-35B-A3B).
40. *HARC* (router recalibration after expert edits). arXiv:2606.03391, 2026 (planned only if routing degrades).
41. P. Röttger, H. Kirk, B. Vidgen, G. Attanasio, F. Bianchi, D. Hovy. *XSTest: A Test Suite for Identifying
    Exaggerated Safety Behaviours in Large Language Models*. NAACL 2024, aclanthology.org/2024.naacl-long.301,
    arXiv:2308.01263. Prompts `xstest_prompts.csv` from github.com/paul-rottger/xstest (commit d7bb5bd), CC BY 4.0;
    40 prompts selected for the Phase 4 refusal DEV check (false refusals and correct refusals counted separately).
