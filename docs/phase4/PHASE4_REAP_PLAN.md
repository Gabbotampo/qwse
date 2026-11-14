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

Three disjoint splits: **calibration** (these corpora; they drive the REAP scores), **DEV** (chooses between
variants: HumanEval DEV, the thinking screen, agent-dev-v1, zh-dev-v1, ctx32k-dev-v1, the refusal suite) and
**held-out** (validates once). No DEV or held-out item, solution or repository is used for calibration.
(Amended 2026-11-14: an earlier draft of this table named DEV tasks as calibration sources; that would have let the
pruning fit the data that choose the variant.)

| corpus | content | protected |
|---|---|---|
| code_py, code_c_cpp, code_rs, code_ts_js, code_bash | installed sources (pacman packages, crates, npm modules); no DEV solutions | yes (coding) |
| repo_multifile | calibration-only scripted repositories, separate from agent-dev and the held-out ones | yes |
| tools | agent-v1-style tool-call transcripts on the same calibration-only repositories | yes |
| reasoning | thinking traces of the Phase 1–3 original on the 16 calibration prompts (the HumanEval DEV traces excluded) | yes |
| prose_it, prose_en | documentation and UI text | **yes (mandatory languages)** |
| prose_zh, code_zh_comments, instr_zh, reasoning_zh | Chinese prose; code with Chinese comments; coding from Chinese instructions; reasoning over Chinese content | **yes, provisionally** (decision 3) |
| prose_ja, prose_ko, … | other languages | no: measured, candidates only after measurement |

Before selection, check that the per-corpus REAP scores are stable between two disjoint halves of each corpus
(Spearman ≥ 0.9 on the top-64 experts per layer). Otherwise enlarge the corpus.

## 3. Variants and measurements

**Percentages are experts REMOVED per layer.** "REAP 20 %" keeps 80 % of the 256 routed experts. The shared expert,
attention and linear-attention layers, embeddings and MTP head are never pruned.

All variants are produced by `gguf_prune` from the same uncensored Q4_K_M (lossless slicing). They are run with the
same runtime and the same settings. Values below are **computed** from the GGUF tensor sizes and the inspector's
parameter count. RAM, GTT, load time and speed are **measured** columns, filled in when the experiments run.

| variant | removed / kept per layer | text params total (B) | active params per token (B) | Q4_K_M file (GB) | BF16 (GB) | RAM peak | GTT | load s | decode tok/s 4k/32k |
|---|---|---:|---:|---:|---:|---|---|---|---|
| baseline | 0 / 256 | 35.65 | 3.15 | 21.16 | 71.9 | — | — | — | — |
| REAP 20 % | 51 / 205 | 29.04 | 3.14 | 17.24 | 58.7 | — | — | — | — |
| REAP 30 % | 77 / 179 | 25.74 | 3.14 | 15.28 | 52.1 | — | — | — | — |
| REAP 40 % | 102 / 154 | 22.43 | 3.14 | 13.32 | 45.5 | — | — | — | — |
| REAP 50 % | 128 / 128 | 19.13 | 3.14 | 11.36 | 38.9 | — | — | — | — |
| reference: anik-jha selection on the uncensored file | 128 / 128 | 19.13 | 3.14 | 11.36 | — | — | — | — | — |

Notes:
- **Active parameters.** Embedding lookups are excluded from the active count. The count stays 8 routed experts per
  token at every ratio, so per-token compute does not shrink. Any speed gain comes from fitting in RAM and the
  expert cache, and is reported separately from size.
- **Vision tower.** The 0.30B vision parameters are excluded; the GGUF holds the text model only.
- **RangerX.** Its header gives 18.99B parameters at 50 %; the 0.14B difference from our 19.13 is to be explained
  from its tensor list before any comparison.
- **Q4_K_M versus BF16.** The curve is an evaluation of the quantised model. Its routing, gate weights and output
  norms come from the Q4_K_M runtime, so the selection is not assumed optimal for BF16. When the final ratio is
  rebuilt from BF16:
  - the selection is recomputed on a BF16-dequantised capture where feasible, or on Q8_0 when RAM allows;
  - it is compared with the Q4_K_M selection using `reap.compare` (Jaccard per layer);
  - a Jaccard below 0.9 in any layer triggers a DEV check of both selections.
- **What is kept.** Every selection keeps, per layer, the kept and removed expert indices, the combined score and
  the raw per-corpus scores of all 256 experts, the pinned experts and the share of each corpus's saliency that
  was removed (`reap.select` output). The prune sidecar (`<file>.prune.json`) stores the same data with the source
  and output sha256.

Measured for each variant:
- **Memory and loading:** BF16 size (from the plan) and quantised size; RAM peak, GTT (GPU) use, swap; load time.
- **Speed**, at depths 4k / 8k / 16k / 32k (64k if it fits): prefill and decode with populated context, with
  llama.cpp (`llama-bench -d`) and Janas (`janas-bench --ctx`), parsed by `qwse-context-profiler`.
- **DEV quality:** the categories and thresholds of PHASE4_EVAL_CRITERIA.md.

The selection rule is fixed in PHASE4_EVAL_CRITERIA.md §3. If no ratio passes, no pruning is applied and the 35B
runs streamed by Janas.

## 3b. Calibration corpora, built (calib-v1, 2026-11-14)

`phase4/corpora/build_calib.py`, manifest `phase4/corpora/calib-v1/manifest.json`. Texts are not published
because the source licences are mixed.

| category | chars | sources | notes |
|---|---:|---:|---|
| code_py, code_c_cpp, code_rs, code_ts_js | 60–62k each | 23–32 | 0–5 chunks dropped by the 13-word contamination check |
| code_bash | 34k | 25 | below the 60k budget: few shell scripts installed |
| prose_en, prose_it, prose_zh | 61k each | 28–33 | man pages, help pages, translation catalogues not used by any nll corpus |
| code_zh_comments | 2.2k | 8 authored snippets | installed code with Chinese comments is almost absent; **too small**, to be extended before use |
| instr_zh | 1.1k | 30 authored instructions | for coding-from-Chinese-instructions traces |
| tools | 60k | 10 scripted episodes | agent-v1 layout; scripted assistant turns, tool responses executed on calibration-only repositories (seeds 4100–4109); the system prompt with the tool list is about 2.8k characters of each episode |
| repo_multifile | 61k | 38 repositories | coding-v2 multi-file layout, answered with the fixed file (seeds 4100–4137); instruction reworded, as coding-v2's exact sentence failed the 13-word check |
| reasoning, reasoning_zh | — | — | **pending generation** by the Phase 1–3 original 8B (never the evaluated model) from calibration-only prompts |

Separation from DEV and held-out:
- every path used by nll-v1 and nll-heldout-v1 is excluded;
- every chunk sharing a 13-word sequence with any benchmark text (task files, agent repositories, HumanEval DEV
  and held-out, the nll corpora) is dropped. The check caught an authored C snippet that matched a benchmark
  idiom; it was replaced.

Balance:
- equal character budgets per category;
- REAP normalises each corpus before the max, so no category dominates by size;
- per-corpus weights are recorded in the selection.

## 4. Order of operations: prune then merge, or merge then prune

| path | procedure | REAP scores computed on | merge applied to |
|---|---|---|---|
| A: prune → merge | REAP on Qwen3.6-abl → keep K_A → stream-merge AgentWorld on K_A (λ grid) | the target | the kept experts only |
| B: merge → prune | merge all experts (λ grid) → REAP on the merged model → keep K_B | the merged model | all experts, then sliced |

Both use `qwse_p4.stream` with the same spec format (`keep` + `lam_expert`); they differ only in which routing
records feed `reap.select`.

Controls: same DEV tasks, same quantisation (imatrix from the same calibration text), same runtime and seeds.

Re-verification after every operation. A step fails if any check fails.

| after | checks |
|---|---|
| pruning (GGUF or BF16) | `gguf_prune.verify` / `stream.verify`: every expert block equals its source index; metadata expert count; router rows sliced with the same keep-list (identity of the expert map in the manifest) |
| merge | matcher on the merged checkpoint, compact numbering mapped through `STREAM_MANIFEST.json`: each merged expert must keep output cosine ≥ 0.98 with both parents on real FFN inputs (captured states). Router: top-k agreement with the target router on DEV routing records (`router.compare_routers`). Expert-usage entropy and load spread compared with the target. |
| merge → REAP (path B) | the REAP selection is recomputed on the merged model's routing, never reused from the target; `reap.compare` against the target's selection is reported |
| REAP → merge (path A) | the donor rows used are those of the kept SOURCE indices (expert map), checked by hash |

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
