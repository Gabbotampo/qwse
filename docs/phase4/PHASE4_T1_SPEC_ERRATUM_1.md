# Phase 4 — Erratum 1 to the T1-a specification v1 (2026-11-17)

**Corrected document:** `docs/phase4/PHASE4_T1_SPEC_FROZEN.md`, version **t1a-spec-v1**, frozen on 2026-11-17.
- Freeze file: `FROZEN_t1-spec-v1.sha256`, sha256 `e95e09e419c2799d6f259d0b92b03aa5dd798496dfe21860ea770cdef6f3afd5`.
- Published in commit `55ad6ac`; frozen document sha256 `26d88045e9271e7035a6743e3ed8131d7bef32f96de568c110e2ccdbe2a3e74b`, JSON twin `phase4/specs/t1a_spec_v1.json` sha256 `b0807c6272550e625cbfa76f013bd063714bd8aedb5bc59d5b9d92b720dfb783`.
- **The frozen document and its JSON twin are not edited.** This erratum records the corrections, and the new
  version `t1a-spec-v2` (`PHASE4_T1_SPEC_V2.md`) carries them.

**Source of the corrections** (both published and unchanged):
- `docs/phase4/PHASE4_AGENTWORLD_LINEAGE_AUDIT.md`, commit `972b163`, sha256 `8343e2d7…`;
- `docs/phase4/PHASE4_AGENTWORLD_BASE_INSPECTION_L1_L3.md`, commit `a01aada`, sha256 `c8ba592f…`.

**Owner's decision of 2026-11-17 (this erratum's basis):** adopt **F-B** as the working formula. Discard plain F-A.
Do not implement orthogonalised F-A.

---

## E1-1. §4 "Mathematical specification": the description of the formula

**Formula: unchanged.** W' = deq(W_base) + λ·(W_AgentWorld − W_Qwen3.6), with the same tensors, types and
quantisation.

**Previous wording (v1 §4):**

> "Deterministic: the same inputs give the same bytes (synthetic determinism test). The base's abliteration and
> i1 quantisation error stay in B. At λ = 1, W' is the base plus AgentWorld's whole fine-tuning change; it is not
> AgentWorld's expert."

and, implicitly through v1 and the earlier documents, the reading of Δ = W_AW − W_Q36 as "AgentWorld's delta".

**Correction:**

> The formula is an **interpolation towards AgentWorld's expert weights**, applied to the Qwen3.6 starting model.
> It is **not** an isolated extraction of AgentWorld's training delta. Writing R = deq(W_base) − W_Q36 for the base's
> own edits (Huihui abliteration and i1 Q4 quantisation error):
>
> W' = (1 − λ)·W_Q36 + λ·W_AW + R
>
> - At λ = 0, W' is the starting weight, deq(W_base).
> - As λ grows, W' moves along the straight line from Qwen3.6's expert to AgentWorld's expert.
> - At λ = 1, W' = W_AW + R: AgentWorld's expert carrying the base's edits. In the band this is an expert
>   replacement.

**Why it is an interpolation, not a training delta.**
- AgentWorld's card names `Qwen/Qwen3.5-35B-A3B-Base` as its base. Qwen3.6 is not AgentWorld's parent.
- With τ_AW = W_AW − W_Base and τ_36 = W_Q36 − W_Base, Δ = τ_AW − τ_36: it subtracts Qwen3.6's own training as well.
  The audit, §5, shows this.

## E1-2. What L1–L3 measured (summary; weights only, not capabilities)

| finding | value | source |
|---|---|---|
| the Base differs a lot from both derived models | the Base is about **27–29 %** from Qwen3.6 and from AgentWorld (relative norm; cos ≈ 0.96) | L1–L3 §5 |
| Qwen3.6 and AgentWorld are close | about **6.5 %** apart on the sampled experts (cos ≈ 0.998) | L1–L3 §5, audit §3 |
| the two moved from the Base in very similar directions | cos(τ_AW, τ_36) ≈ **0.97**; projection of τ_AW on τ_36 ≈ 0.95 | L1–L3 §5 |
| plain F-A's delta is much larger | ‖W_AW − W_Base‖ ≈ **4 ×** ‖W_AW − W_Q36‖ (0.26–0.28 against 0.062–0.065) | L1–L3 §5–6 |
| F-A's delta is mostly the shared component | about **95 %** of it lies along the direction already present in Qwen3.6 | L1–L3 §6 |
| F-B is close to an orthogonalised F-A | they differ by about **1.3 %** of the weights; about 95 % of F-B's delta energy is orthogonal to τ_36 | L1–L3 §5, decomposition |
| common ancestry | shared bit-identical `dt_bias` values (9 layers) and a shared F32→BF16 conversion (60 tensors) that the published Base lacks | L1–L3 §3–4 |
| sample | **40 of 2560** experts in layers 30–39 (4 per layer, fixed indices); small tensors of all layers | L1–L3 §5, §7 |

## E1-3. Decision on F-A

- **Plain F-A, W_base + λ·(W_AW − W_Base), is discarded** as the current operating path. It would add again the
  component Qwen3.6 already contains, about 95 % of its size, and would move the weights beyond both models (double
  counting).
- **Orthogonalised F-A is not implemented.** It is recorded as an unselected theoretical option, to be reconsidered
  only with a concrete experimental reason. No resources go to an F-A line in this phase.

## E1-4. Limits that apply to every statement above

1. They concern **weights**, not behaviour or capabilities.
2. The 40-expert sample does not represent all 2560 experts of the band.
3. A common origin of the weights is compatible with the data, but the shared intermediate state cannot be
   reconstructed with certainty.
4. It is not shown that AgentWorld's specific geometric component corresponds, wholly or at all, to the agentic
   abilities it learned.
5. Provenance from the published Qwen3.5 Base agrees with the model card, but was not verified directly on the
   complete original weights.

## E1-5. Consequences for other parts of v1

| v1 part | consequence |
|---|---|
| §4 sentence quoted above | **wrong**, replaced by E1-1 |
| §10 "Risks" | add: F-B transfers the Qwen3.6↔AgentWorld difference, including the removal of a share of Qwen3.6's own training in proportion to λ |
| V2 (`PHASE4_T1_PREP_RESULTS.md` §2) | **stays pertinent to F-B**. It measured Q8_0 survival of exactly W_AW − W_Q36, on its sample (40 experts in layers 30–39, 4 per layer) and with Gaussian probes. It says nothing about the other experts or about behaviour |
| λ ∈ {0.5, 1.0}, band, tensors, quantisation, sizes, mapping, I0, C8, acceptance checks, disk, integrity | **unchanged** |

Work stops after publication. C8 and T1-a are not authorised.
