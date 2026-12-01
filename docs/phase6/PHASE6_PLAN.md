# Phase 6 — the remaining training-free techniques (plan, 2026-11-30, before any variant)

**Owner's decisions (2026-11-30):** Phase 6 runs the four techniques left over from earlier proposals (per-layer mixed
precision, RegMean, the τ_AW⊥ AgentWorld component, MPOA); everything is released together after Phase 6; deadline
6 December, so every variant gets a short screen first and full rows only if the screen passes. Download of the
Logics-SWE BF16 weights approved. Still forbidden: any training (fine-tuning, LoRA, gradient descent, RL).

Labels: [V] measured, [P] published, [I] inference, [E] estimate.

## 0. Starting points

- **Speed techniques** start from the Phase 5 finalist F (the chosen pruned variant, or E18 if none passed).
- **Quality techniques** start from E18 (their effect is measured against E18's rows, Phase 4 §19 and Phase 5).
- References: E18 rows (agent-dev 15/24, code-hard 11/24, false refusals 1/20, zh-dev 5/5, language 1.0, decode 5.3);
  F's rows from Phase 5.

## 1. Techniques and variants (one or two each, fixed now)

| id | technique | variant(s) | inputs |
|---|---|---|---|
| 6A | per-layer mixed precision of the routed experts | M1: experts IQ4_XS in every layer; M2: experts Q3_K in layers 4–35, Q4_K elsewhere | F's GGUF, re-quantised from its Q4_K with `--allow-requantize` and the donor's importance matrix (`models/candidates/logics-swe-qwen3.6-35b-a3b/imatrix.gguf`); per-layer types only (a fused tensor holds all experts of a layer) |
| 6B | τ_AW⊥ (`docs/phase5/research/PHASE5_WEIGHT_MERGING_DESIGN.md`) | A1: W = W_E18 + 0.5·τ_AW⊥ on the routed experts of layers 30–39 | AgentWorld BF16 (T7), Qwen3.6 and Qwen3.6-Base BF16 by byte range; τ_AW⊥ = τ_AW − (⟨τ_AW,u⟩/⟨u,u⟩)·u per matrix, u = Q36 − Base |
| 6C | RegMean with diagonal Gram matrices | R1: per input channel, W = (G₁W₁ + G₂W₂)/(G₁ + G₂) between E18 and the abliterated base, on attention, DeltaNet and shared-expert projections | the two GGUFs dequantised; G = each model's importance matrix (sum of squared activations per input channel = the diagonal of XᵀX); re-quantised to the original types |
| 6D | MPOA (norm-preserving orthogonal ablation) | P1: E18's construction with the full projection (λ = 1) and each residual writer's row norms restored after projecting | Logics-SWE BF16 residual writers, the refusal direction of Phase 4 |

Known priors: the AgentWorld band moved E18's base the wrong way in Phase 4 (T1a 9/24 vs 11/24) [V], and τ_AW⊥ only
removes 2.7 % of τ_AW's energy [V]; 6B is run because the owner asked for all four, with a low prior [I]. Full
RegMean needs full Gram matrices, about 170 GB for the experts alone [E]; the diagonal form is what fits this machine.

## 2. Screen (every variant, before any full row)

- **PPL** on the same tokens (`analysis/phase5/lang_reap.py ppl`: 3 × 1024 tokens of nll-v1 docs_it, docs_en, ui_zh,
  code_python, plus lang-dev-v1), against its starting point. Pass: every protected corpus within +3 %.
- **6A only:** speed with the 2-round command. Pass: decode above F's and prefill ≥ 30.9.
- **6D only:** refusal-dev. Pass: false refusals ≤ 1/20 and fewer disallowed prompts refused than E18 (4 full, 8
  partial).

## 3. Full rows (only for variants that pass the screen)

As Phase 5 R1–R6: speed (2-round screen for the decision, the full 5-round command for a final model), false refusals
≤ 1/20, agent-dev-24 ≥ 14/24, code-hard ≥ 10/24, zh-dev ≥ 4/5, language fidelity 1.0. Held-out agent-v1 once, only
for a variant that is to become a final model.

## 4. Final models and release

- A variant becomes a final model only if it passes all rows and the held-out run.
- If a speed winner (6A) and a quality winner (6B–6D) both pass, their combination is built and run once through the
  same rows; otherwise each stands alone.
- Release after Phase 6 (owner): GGUF + JNS + manifest + card per final model on Hugging Face, the paper (IT + EN
  PDF) and the repository made public, each step confirmed with the owner before it is public.

## 5. Schedule [E]

Wed 2 evening: BF16 download (≈ 70 GB, ≈ 1 h at the measured 19 MB/s) once QWSE_DATA has room. Thu 3: builds of M1, M2,
A1, R1, P1 (each 0.5–1.5 h) and their screens. Thu 3 – Sat 5: full rows of the variants that pass (≈ 12 h each).
Sat 5 night – Sun 6: final rows, paper, packages, release.
