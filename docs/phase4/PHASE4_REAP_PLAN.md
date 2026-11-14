# Phase 4 — REAP plan (35B branch; prepared, not started)

## 1. Reference checkpoints (verified 2026-11-14; not approved for use)

| checkpoint | provenance (stated by the author) | licence | method | experts | uncensored | thinking | status |
|---|---|---|---|---|---|---|---|
| `anik-jha/Qwen3.6-35B-A3B-coding-reap50-GGUF` (rev 260dffbd) | from `Qwen/Qwen3.6-35B-A3B`; paper *Half the Experts, All the Code*, arXiv:2607.16721 (COLM 2026 workshop); expert selection JSON in github.com/anik-jha/moep | Apache-2.0 (upstream notice) | REAP scoring on a coding-heavy calibration mix, 128/256 per layer, imatrix Q4_K_M 11.37 GB / Q5_K_M | 128 | **no**: official base, censored | template contains `<think>` | author's claims only: HumanEval+ 0.902 (Q4_K_M) vs 0.890 for the full model in Q8, reasoning off; general perplexity "roughly doubles", a warning for Italian |
| `RangerX/Qwen3.6-35B-REAP-Pruned-ratio-0.5` (rev a903af95) | from `Qwen/Qwen3.6-35B-A3B`; `reap_args.yaml` included | Apache-2.0 | REAP (Cerebras codebase), 1024 samples × 2048 tokens; calibration mix of evol-codealpaca, xlam function calling, Mixture-of-Thoughts (code/math/science), SWE-smith trajectories | 128 (header: 18.99B params) | **no** | chat template included; to test | not measured by us |

Use in QWSE: both are **references and controls**, not components.

- The keep-lists encode a selection per expert index. AgentWorld and the Huihui abliterated model share Qwen3.6's
  indices (measured), so a published selection can be applied with `gguf_prune` to the **uncensored** Huihui file.
  That gives a cheap baseline against which our own selection, protecting Italian, Chinese and reasoning, must win.
- The anik-jha selection JSON is public. The RangerX selection can be recovered by matching its 128 experts to
  Qwen3.6's 256 with `qwse-expert-matcher` (index alignment), at about 6 MB per expert by byte range.

## 2. Calibration corpora (DEV; disjoint from every held-out suite)

These are built from existing project material: DEV tasks, calibration traces, nll-v1 builders.

| corpus | content | protected |
|---|---|---|
| code_py, code_c_cpp, code_rs, code_java, code_ts_js, code_bash | sources and DEV solutions | yes (coding) |
| repo_multifile | DEV multi-file tasks and their repositories | yes |
| tools | agent-v1-style tool calls on DEV repositories (not the 12 held-out ones) | yes |
| reasoning | model-generated thinking traces on DEV prompts (Phase 3 calibration traces) | yes |
| prose_it, prose_en | documentation and UI text | **yes (mandatory languages)** |
| prose_zh, code_zh_comments, instr_zh, reasoning_zh | Chinese prose; code with Chinese comments; coding from Chinese instructions; reasoning over Chinese content | **yes, provisionally** (decision 3) |
| prose_ja, prose_ko, … | other languages | no: measured, candidates only after measurement |

Before selection, check that the per-corpus REAP scores are stable between two disjoint halves of each corpus
(Spearman ≥ 0.9 on the top-64 experts per layer). Otherwise enlarge the corpus.

## 3. Variants and measurements

All variants are produced by `gguf_prune` from the same uncensored Q4_K_M (lossless slicing). They are run with the
same runtime and the same settings.

| variant | keep per layer | Q4_K_M size (computed) | what is measured |
|---|---:|---:|---|
| baseline | 256 | 21.16 GB | everything below |
| REAP 20 % | 205 | 17.24 GB | idem |
| REAP 30 % | 179 | 15.28 GB | idem |
| REAP 40 % | 154 | 13.32 GB | idem |
| REAP 50 % | 128 | 11.36 GB | idem |
| reference: anik-jha selection on the uncensored file | 128 | 11.36 GB | DEV composite and languages only |

Measured for each variant:
- **Memory and loading:**
  - BF16 size (from the plan) and quantised size;
  - RAM peak, GTT (GPU) use, swap;
  - load time.
- **Speed**, at depths 4k / 8k / 16k / 32k (64k if it fits):
  - prefill and decode with populated context;
  - llama.cpp (`llama-bench -d`) and Janas (`janas-bench --ctx`), parsed by `qwse-context-profiler`;
  - active parameters per token are unchanged (8 of the remaining experts), so speed gains come from memory and
    cache hits, not from FLOPs; this is reported separately.
- **DEV quality:**
  - HumanEval DEV (41);
  - the thinking screen (25 DEV, 4096 tokens);
  - coding-v2 DEV multi-file subset;
  - language probes in Italian, English and Chinese, plus the four Chinese tests of decision 3;
  - the thinking check (closed think block, answer present);
  - a 32k-context retrieval check on a DEV repository.
- **Fidelity:** KLD against the baseline on nll-heldout-v1 corpora, to be rebuilt if needed.

**Selection rule**, fixed before running:
- keep the **largest pruning ratio** whose DEV composite (HumanEval DEV + thinking screen + multi-file DEV) is at
  most 1 task below the baseline;
- Italian, English and Chinese fidelity must stay ≥ 9/10;
- the file must fit in RAM with 3 GiB free for the desktop;
- ties go to the smaller file.

If no ratio passes, no pruning is applied and the 35B runs streamed by Janas.

## 4. Order of operations: prune then merge, or merge then prune

| path | procedure | REAP scores computed on | merge applied to |
|---|---|---|---|
| A: prune → merge | REAP on Qwen3.6-abl → keep K_A → stream-merge AgentWorld on K_A (λ grid) | the target | the kept experts only |
| B: merge → prune | merge all experts (λ grid) → REAP on the merged model → keep K_B | the merged model | all experts, then sliced |

Both use `qwse_p4.stream` with the same spec format (`keep` + `lam_expert`); they differ only in which routing
records feed `reap.select`.

Controls: same DEV tasks, same quantisation (imatrix from the same calibration text), same runtime and seeds.

Before path A, the expert index correspondence is re-measured *after* pruning:
- the kept experts of the target must match the same source indices of the donor;
- the matcher works on the compact numbering via `STREAM_MANIFEST.json`'s expert map.

λ grid: {0.15, 0.3, 0.5}, plus a per-expert λ variant. The per-expert λ is proportional to the donor's REAP
advantage on the tools and repo corpora, capped at 0.5, and selected on DEV only.

## 5. What is ready and what is not

- **Ready and tested:**
  - routing capture (C++ tool plus reader);
  - REAP selection with protected corpora (`reap.py`);
  - GGUF slicing, lossless, verified on Q4_K and Q6_K;
  - BF16 streaming prune and merge, verified on real Qwen3.6 and AgentWorld tensors (16-expert fixture);
  - context and memory model.
- **Not yet:**
  - the calibration corpora files;
  - the numpy BF16 → GGUF converter for qwen3_5_moe;
  - the admission tests (thinking, refusals);
  - the capture run on the 35B itself, which needs the machine free.
