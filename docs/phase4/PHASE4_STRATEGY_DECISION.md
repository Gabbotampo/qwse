# Phase 4 — strategy decision

Preliminary decision, 2026-11-14.

**Facts used** (measured):
- the Phase 3 composite: original 77, E16 87, E17 82;
- the header inspection of the candidates;
- the expert-alignment measurements in PHASE4_RESEARCH.md §5;
- the memory model of `qwse-context-profiler`;
- Janas on this machine: Qwen3.6-35B-A3B at 6.5 tokens/s, 13.0 with MTP drafts (the owner's measurement of 2026-11-06).

**Not yet measured**, and decisive:
- the composite of Qwen3.5-9B and Qwen3.6-35B-A3B (Phase 3 queue, due 15–16 Nov);
- Janas speed with GPU replies.

## 1. Evaluation matrix

No number below is invented. "—" means not measured yet; ranges in brackets are expectations, labelled as such.

| strategy | coding quality | speed on this laptop | memory | 32k context | risk |
|---|---|---|---|---|---|
| **A** — clean base + sibling interpolation + steering + SAE + quantisation, on the Phase 3 winner | Base composite: — (pending). Interpolation added +6 to +13 % on the 8B (measured). | 9B: llama.cpp GPU, expected ≈ the 8B (7 tok/s, 13 with speculation). 35B: Janas 6.5 / 13 (MTP), measured. | 9B: 6.4 GiB at 32k (estimate). 35B: 21.6 GiB, more than RAM, so experts stream from SSD. | 9B: yes, all on GPU. 35B: KV only 0.33 GiB; the limit is the weights. | low: every step was used in Phases 2–3 |
| **B1** — expert grafting between compatible checkpoints | Only inside one lineage, where it is expert-level task-vector merging (see C). Across models: no functional match measured (max \|cos\| 0.011). | as the target | as the target | as the target | in a lineage: low; across models: very high |
| **B2** — expert grafting across architectures (GLM, gpt-oss, Gemma, Qwen3-30B, Coder-Next) | Different widths, vocabularies and attention types; independent residual bases (measured even at identical shapes). Needs fitted maps between spaces, and the target router would still not route to the grafted experts. | — | — | — | **not justified**: no training-free mechanism repairs the router and the basis mismatch; the expected result is a broken model |
| **C** — hybrid: the best Phase 3 base, then lineage-internal merging plus pruning | Base composite (pending), plus expert-level task vectors from a same-lineage specialist (AgentWorld for Qwen3.6, measured 6 % apart and index-aligned), plus HARC router calibration and steering where useful | Janas, with fewer experts: more cache hits, fewer SSD reads. Expected to approach the in-RAM speed (not measured). | REAP-style pruning of unused experts: at 50 % of experts, ≈ 19.5B parameters, about 11 GB in Q4 (estimate), which fits in 16 GB of RAM | yes: hybrid attention keeps KV small | medium: pruning loss at 30B scale must be measured; merging may disturb routing (that is what HARC addresses) |

## 2. Answers to the questions of the brief

- **Is +30 % realistic?**
  - Not with edits of the 8B: +13 % is the best measured.
  - Only through a stronger base. Third-party guides report SWE-bench Verified 73.4 % for Qwen3.6-35B-A3B (not verified by us); the 8B family is far below that. Whether the gain shows on our composite is exactly what the pending run decides.
  - Weight edits are second-order (a few points). They cannot replace the base change.
- **Which keeps thinking?** Any method that stays inside the target's own lineage: interpolation, lineage merging, pruning with calibration on thinking traces. Cross-architecture grafting is the most likely to break it.
- **Which reaches 7–13 tokens/s?**
  - The 9B (on the GPU, like the 8B).
  - The 35B on Janas, already measured at 6.5 tokens/s, 13 with MTP. It improves further if pruning lets it fit in RAM.
- **Which uses Janas?** C on the 35B. Janas is built for MoE experts streamed from SSD, and pruning helps it directly.
- **Best size-to-capability ratio?** C: an A3B model with pruned experts keeps about 3B active parameters and loses the experts that coding, reasoning and the kept languages do not use.
- **32k?** All Qwen3.5/3.6 options: hybrid attention costs 10.6–17 KiB per token at q8_0.
- **Least work?** A on the 9B, if the 9B alone passes 100.
- **Most original?** C: measured lineage-internal expert merging with HARC calibration, plus pruning targeted at coding, all on a laptop. B2 would be more original but is not supported by the evidence.

## 3. Decision

**Recommended: strategy C (hybrid), with a gate on the pending Phase 3 composite.**

1. Wait for the composite of both bases. Apply the frozen rule:
   - the composite must be ≥ 100;
   - then rank by composite;
   - then require ≥ 7 tokens/s at 32k, and running on this machine.
2. **If Qwen3.6-35B-A3B qualifies**, the plan is C:
   - profile routing on the Phase 4 corpora;
   - prune experts with REAP until the file fits in RAM, measuring the composite DEV loss at each step;
   - merge the AgentWorld task vector at expert level, testing several λ on DEV;
   - calibrate the routers with HARC;
   - steer and use SAEs only with causal evidence;
   - quantise;
   - validate held-out once.
3. **If only Qwen3.5-9B qualifies**, the plan is A on the 9B:
   - our own abliteration from BF16;
   - interpolation with sibling fine-tunes of the same base, to be searched;
   - steering;
   - Qwen-Scope SAEs (they exist for Qwen3.5-9B);
   - quantisation and speculative decoding (a DFlash draft for Qwen3.5-9B exists).
4. **If neither reaches 100**, report it. The remaining options are:
   - C anyway, if the 35B gets closer;
   - 32 GB of RAM;
   - a larger base on Janas.
5. **Rejected:** B2 (cross-architecture grafting) and B1 between unrelated models. The negative measurement is kept in the paper as a result.

Decisions still open for the owner:
- whether closed-form fitted maps (least squares) count as "no training";
- which languages to keep when pruning (Italian and English are proposed; Chinese is shared with code comments in the data, so it is measured first);
- disk and download budget for the BF16 checkpoints of the winner. Qwen3.6-35B-A3B in BF16 is about 72 GB; it can be streamed tensor by tensor, as was done for the 8B.
