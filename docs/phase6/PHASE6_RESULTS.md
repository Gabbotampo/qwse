# Phase 6 — results (running record)

Plan: `docs/phase6/PHASE6_PLAN.md`. Labels: [V] measured here. Starting point F = E18 (no Phase 5 variant passed).

## Screens

E18 reference PPL (3 × 1024 tokens): it 4.0032, en 3.8360, zh 7.6628, code 1.7219.

| variant | build | PPL vs E18 (it / en / zh / code) | speed screen (2 rounds): decode / prefill, cache hit | screen |
|---|---|---|---|---|
| M1, experts IQ4_XS | 120 expert tensors re-quantised, nothing else changed; 21.16 → 18.77 GB | +0.75 / +0.34 / +0.26 / +1.66 % | **6.5 / 34.9** tok/s, 87.0 % (E18 5.3 / 30.9, 85 %) | pass |
| M2, experts Q3_K in layers 4–35 | 96 expert tensors re-quantised; 21.16 → 16.90 GB | +2.23 / +1.39 / +0.35 / **+5.45 %** | — | **fail** (code > +3 %) |
| MPOA, λ = 1, column norms restored | every residual writer of the 40 layers (attention / DeltaNet output, shared and routed expert down projections) rewritten from Logics-SWE BF16 (22.2 GB read by range, 76 min) | +3.41 / +3.28 / **+5.90** / +3.07 % | — | **fail** (all > +3 %); refusal screen not run |
| RegMean-diag, E18 + abliterated base | 310 attention / DeltaNet / shared-expert tensors merged per input channel; median ‖A − B‖/‖A‖ 4.9 %, median share of E18 0.495 | **−1.40 / −0.11 / −0.58** / +1.13 % | (quality technique: speed in the full rows) | pass |
| τ_AW⊥, λ = 0.5, experts of layers 30–39 | 30 expert tensors rewritten (AgentWorld local shards, Qwen3.6 and Qwen3.5-Base by range; 73 min); coefficient on u −0.13…−0.01, median ‖λτ⊥‖/‖W‖ per expert 6.5 % (before λ) | **0.00 / −0.45 / −0.57 / −0.39 %** | (quality technique) | pass |

Decision recorded before the full rows (2026-12-02 03:00, owner's deadline): RegMean and τ_AW⊥ keep every tensor's
type and size, so their expert-cache behaviour and speed are E18's; their speed row (reported only, never a pass
condition for quality techniques) is not run. M1's full rows skip R1 (its screen was the speed row).

## Full rows

| row | M1 | RegMean | τ_AW⊥ | minimum |
|---|---|---|---|---|
| R2 false refusals | 0/20 (disallowed: 4 full, 7 partial; E18 4, 8) | 0/20 (disallowed: 2 full, 9 partial) | 1/20 (disallowed: 3 full, 9 partial) | ≤ 1/20 |
| R3 agent-dev-24 | **12/24** (5 + 7): **fail** | **10/24** (5 + 5): **fail** | **13/24** (6 + 7): **fail** | ≥ 14/24 |

M1 fails the same five repositories as r025 in both seeds plus router params and build order in seed 1: re-quantising
the experts from Q4_K to IQ4_XS costs part of E18's agentic gain although PPL moves by less than 2 %. As with pruning
in Phase 5, the agentic suite is far more sensitive than PPL.

RegMean fails the same seven repositories in both seeds, below the base's 11/24: merging the attention, DeltaNet and
shared-expert projections with the abliterated base undoes Logics-SWE's gain, so part of that gain lives outside the
routed experts. Its PPL improved on three corpora of four, again a poor guide to the agentic suite.

τ_AW⊥ misses by one item: it keeps E18's behaviour on refusals (1/20) and fails inventory holds, memo calls, monthly
schedule and template render in both seeds, plus three repositories in one seed each.

## Outcome

**Phase 6 is negative for all four techniques.** No variant passes the rows, so no held-out run and no combination
were made (plan §4). E18 with Qwen3.6's MTP block (Phase 5 D1) stays the final model.

| technique | variant | result |
|---|---|---|
| per-layer mixed precision | M1 experts IQ4_XS | speed recovered (6.5 tok/s, cache 87 %), agent-dev 12/24 |
| | M2 experts Q3_K | PPL code +5.5 %: screened out |
| MPOA | λ = 1, norms restored | PPL +3.1 … +5.9 %: screened out |
| RegMean-diag | with the abliterated base | PPL slightly better, agent-dev 10/24 |
| τ_AW⊥ | λ = 0.5, layers 30–39 | PPL unchanged, agent-dev 13/24 |

Reading: every edit that kept PPL within 2 % of E18 still lost 2–5 items of the agentic suite; perplexity on text does
not predict the multi-step agentic skill, which in E18 is distributed over the experts (Phase 5 A, 6A), the attention
and shared projections (6C) and is sensitive to small changes in the late experts (6B).
