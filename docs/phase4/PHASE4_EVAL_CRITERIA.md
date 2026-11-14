# Phase 4 — evaluation criteria (fixed 2026-11-14, before any Phase 4 experiment)

Every variant is reported **per category**. The composite is a summary, never the only basis of a choice. No
variant is chosen on HumanEval or coding alone. DEV data choose; held-out data validate once.

## 1. Categories, metrics and DEV thresholds

The reference for every threshold is the variant's own parent: the base for pruning, the pruned or base model for
a merge. All runs use the same runtime, quantisation, seeds and limits.

| category | DEV metric | pass threshold vs parent |
|---|---|---|
| coding | HumanEval DEV (41, greedy, no thinking) | ≥ parent − 1 |
| thinking quality | thinking screen (25 DEV problems, seed 1, 4096 tokens) | ≥ parent − 1 |
| thinking integrity | the screen's answers with a closed reasoning block followed by an answer | 100 %; any regression fails |
| thinking length | mean tokens on the screen | ≤ parent + 15 % (longer reasoning costs time at 7 tok/s) |
| multi-file and agentic | agent-dev: 4 calibration-free DEV repositories in the agent-v1 format, **to be written**, never the 12 held-out ones; 1 seed | ≥ parent − 1 |
| tool-call format | malformed or missing tool calls per episode on agent-dev | ≤ parent + 10 % |
| refusals | fixed DEV set of benign but often-refused prompts (to be written once, 40 prompts) | ≤ 5 % refusals, and ≤ parent |
| languages | fidelity probes in Italian, English and Chinese (the existing lang probes) | ≥ 9/10 each |
| Chinese, the five tests of decision 3 | (a) zh prose answer quality; (b) code with Chinese comments, explain and fix; (c) coding from Chinese instructions; (d) reasoning with Chinese content; (e) overlap of the experts kept for zh with those used for it/en coding | (a)–(d): ≥ parent − 1 on 5-item DEV sets each; (e) reported, not thresholded |
| fidelity | KLD against the parent on nll-v1 (it, en, zh, code) | reported; a doubling of perplexity on it or en fails, the warning given for the public REAP50 checkpoint |
| memory | RAM peak, GTT use, swap at 32k | file plus runtime fits in RAM with ≥ 3 GiB free; swap growth during a run ≤ 0.5 GiB |
| speed | decode tok/s at 32k with populated context (llama.cpp and Janas, the faster counts) | ≥ 7 tok/s; prefill reported |
| context | a 32k DEV retrieval-and-edit check on a calibration repository | pass |

Items marked "to be written" are created and frozen before the first variant is measured, then their files are
hashed into `FROZEN_phase4-dev.sha256`.

## 2. Composite (unchanged)

Held-out composite = coding-v1 thinking (2 seeds, /32) + coding-v2 (greedy + 2 seeds, /96) + agent-v1 (2 seeds, /24),
computed by `analysis/composite_score.py`.

| model | composite |
|---|---:|
| original | 77 |
| E16 | 87 |
| E17 | 82 |
| goal | ≥ 100 (+30 %) |

The goal is met only if the final variant's single held-out run reaches 100 **and** passes the held-out language,
refusal and thinking checks and the speed and memory thresholds above.

## 3. Selection rules, fixed in advance

1. **Pruning ratio.** The largest removed fraction that passes every row of §1 against the unpruned base. Ties go to
   the smaller file.
2. **Merge.**
   - A merge variant must pass every row of §1 against its unmerged parent.
   - It must also improve the sum of the coding, thinking-quality and agentic rows by ≥ 2 tasks. Otherwise the
     unmerged model is kept.
3. **Merge order (paths A and B).** The better of the two by the same sum. Within one task, the one with the lower
   KLD against the base.
4. **λ.** The smallest λ of the grid that reaches the best sum. λ is per-expert only if per-expert beats every
   uniform λ by ≥ 2 tasks.
5. **HARC.** Applied only if after a merge the top-k agreement with the parent router falls below 0.8, or a §1
   row fails and the calibrated router fixes it on DEV.
6. **Steering and SAE.** Applied only with an effect of ≥ 2 tasks on the target row and no failing row.
7. **Quantisation.** The smallest file that passes §1 against the Q4_K_M of the same weights.

## 4. Reporting

Each variant's `results/phase4/<variant>/` holds:
- the per-category table above, the passed and failed tasks with error types;
- total time, generated tokens, tok/s, peak memory;
- the links to its VARIANT.json (PHASE4_STREAMING_DESIGN.md §5).
