# Multi-donor expert transplantation into Qwen3.6-35B-A3B — feasibility (2026-11-15)

Status: **analysis requested by the owner on 2026-11-15. Not part of the frozen plan; nothing here is authorised to
run.**

What was used:
- Hub metadata and model cards: API, `config.json`, file listings. No weights or shards were read for this
  document.
- The T0-c read-only comparison of the official Qwen3.6 and AgentWorld tensors (2.64 GB of byte-range reads,
  authorised separately; report in `analysis/phase4/t0c_official_diff/`).

Labels: [V] verified, [C] claim of a model card (not verified by us), [I] inference, [E] estimate.

## 1. What makes a donor usable

A routed expert can only be transplanted meaningfully when expert e of layer L in the donor does the same job as
expert e of layer L in Qwen3.6. Equal shapes are not enough. Phase 4 already showed that Qwen3-Coder-Next, with the
same expert shape, has no functional correspondence (max |output cosine| 0.011) [V].

In practice this means a fine-tune of **the same parent checkpoint**, verified in two steps:
1. architecture, tensor names and shapes identical (metadata);
2. same-index experts with weight cosine ≈ 0.99 and output cosine ≈ 0.99 on the same inputs (sampled byte-range
   reads, as T0-c did for AgentWorld).

## 2. What T0-c established for AgentWorld [V]

- **Structure identical.**
  - 693 text tensors in common; Qwen3.6 has 19 extra MTP tensors.
  - No shape, dtype or config difference.
  - Expert layout `gate_up_proj [256, 1024, 2048]`, `down_proj [256, 2048, 512]`, expert axis outermost, the same
    as the GGUF.
- **Base GGUF ↔ official Qwen3.6.**
  - The router of the abliterated base GGUF (F32) is bit-identical to the official Qwen3.6 router, measured on
    layer 20.
  - Base experts (Q4_K, dequantised) vs official BF16: relative difference 0.072, cosine 0.997 at the same index.
  - Cosine 0.02 against a different index: **index mapping confirmed**.
- **AgentWorld − Qwen3.6, per layer**, as relative difference ‖ΔW‖ / ‖W‖:
  - routed experts 0.053–0.078 (median 0.066), increasing with depth: layers 0–9 0.056, layers 10–39 0.066–0.068;
  - expert output cosine on Gaussian probes 0.991–0.996;
  - routers 0.020–0.057, also rising with depth;
  - shared experts 0.067–0.139 in output, **larger than the routed experts**;
  - DeltaNet `in_proj_a/b` 0.045–0.054 and `conv1d` 0.009. **The donor changed more than the experts.**
- **Quantisation noise vs signal.** The Q4_K error of the base's experts (0.072) is about as large as the
  AgentWorld delta (0.066). Whether a delta survives re-quantisation to Q4_K, i.e. whether
  Q4(W + Δ) − Q4(W) still points along Δ, has to be measured before any build (§6, T0-c2).
- **Network.** 2.4 MB/s measured during T0-c, with the machine busy. Earlier estimates assumed 50 MB/s.

## 3. Candidate donors (all declare `base_model: Qwen/Qwen3.6-35B-A3B` unless noted)

Every candidate below has, per its `config.json`, the same architecture as the base [V]: Qwen3_5MoeForConditional-
Generation, hidden 2048, 40 layers, 256 experts with 8 active, expert width 512, shared expert 512, vocabulary
248 320, 16/2 attention heads, head dimension 256, linear heads 32/16. **Functional lineage is not yet verified**
for any of them except AgentWorld (step 2 of §1 needs sampled weight reads, which are not authorised).

| donor | licence | what it was trained for [C] | BF16 size | tokenizer.json vs base | assessment |
|---|---|---|---:|---|---|
| Qwen/Qwen-AgentWorld-35B-A3B | Apache-2.0 | language **world model**: simulates environment observations (MCP, search, terminal, SWE, Android, web, OS); CPT → SFT → RL; card names Qwen3.5-35B-A3B-Base as parent, weights are 6 % from Qwen3.6 [V] | 69.3 GB | identical | compatible [V]; its value **as an agent** is unknown |
| Logics-MLLM/Logics-SWE-Qwen3.6-35B-A3B | Apache-2.0 | software-engineering agent; on-policy distillation from three Qwen3.6-27B experts; the card reports +3.69 points on SWE-bench Pro V2 (73.31 → 77.00) | 70.2 GB | different file (19.99 vs 12.81 MB), same vocabulary size: to check | strongest match for multi-file repository work [I] |
| dongguanting/ToolSpace-35B-A3B | Apache-2.0 | long-horizon tool use; SFT + agent RL; BFCL V4 74.8, τ³-Bench Banking 42.3 | 70.2 GB | different file, as Logics-SWE | strong match for tool calling [I] |
| Accio-Lab/occamy-1.0 | Apache-2.0 | long-horizon "co-work" agent: search, code, tools, files; SFT + multi-harness RL | 70.2 GB | different file | plausible, broad |
| AllSpark-Research/CompoWorld | Apache-2.0 | agent tool use, environment scaling; SFT + RL | 71.9 GB | identical | plausible |
| endless-frontier/Fx-Work | Apache-2.0 | agentic occupational work, tool use | 71.9 GB | identical | plausible |
| t-tech/T-Search, XYZAILab/XYZ-Aquila-mini | Apache-2.0 | search agents | — | — | narrow (web search, not in our tasks) |
| Hcompany/Holo4-35B-A3B | Apache-2.0 | computer use (GUI, multimodal) | — | — | mostly visual; little overlap with our text tasks |

Excluded:
- **No permissive licence**, so not distributable:
  - FrontisAI/Frontis-MA1 (CC BY-NC 4.0);
  - nace-ai/drex (other);
  - ChilleD/WildAWM (none);
  - DarkKitsune Candid-Coder (none).
- **Custom architectures:** MemTensor MemT, Diffuspace Clover (diffusion).
- **Distilled from closed commercial models**, where the terms of use of the teacher are a risk: for example the
  "Claude-4.6-Opus-Reasoning-Distilled" fine-tune.
- **Compressed, pruned or abliterated derivatives**: they are not donors of capability.
- **Different lineages:** Qwen3-Coder-Next, GLM, gpt-oss, gemma, Qwen3-30B (PHASE4_MODEL_CANDIDATES §4).

## 4. Can several donors be combined?

- **Disjoint expert sets avoid direct summation.** For example, donor 1 for experts {A} and donor 2 for experts
  {B}, with A ∩ B = ∅, so no expert receives two deltas. This is cleaner than summing task vectors on the same
  weights. Task-vector merging is known to suffer from sign and magnitude interference [I, literature].
- **Indirect interference remains [I]:**
  - each donor's experts were trained together with that donor's attention, DeltaNet and router;
  - T0-c shows those components moved too, by 2–5 %;
  - experts from two different donors, placed in the base's attention context, see inputs that neither was
    trained on.
  - The risk grows with the number of donors and the size of their non-expert changes.
- **Attribution.** A single multi-donor variant cannot say which donor helped or hurt. Separating them needs the
  single-donor variants anyway, so "multi-donor directly" saves no experiment if the result has to be understood.
- **Expected size of the effect [I].**
  - A transplant of a subset of experts can hardly transfer more than the donor's own advantage over the base.
  - The cards report single-digit-point gains over their comparison models. Logics-SWE: +3.7 points on SWE-bench
    Pro V2, about +5 % relative.
  - These are not our tasks, but they make a +30 % agentic gain from any single donor's experts **unlikely unless
    the donor itself is at least 30 % better than the base on agent-dev-24-v1**.
  - That is the single most decisive measurement (§6).

## 5. Strategy comparison

| criterion | A: single donor first, at most one multi-donor follow-up | B: multi-donor directly |
|---|---|---|
| compatibility | one donor to verify (AgentWorld already verified [V]) | at least two to verify; only AgentWorld is verified |
| interference | none between donors | indirect interference between donors' co-adapted experts |
| regression risk | lower: one change at a time, λ = 0 identity control | higher, and harder to localise |
| complexity | one selection, one λ grid | two selections, a conflict rule, more choices fixed in advance |
| time | about 1.5–2 days to the first answer | about the same for one variant, plus the singles needed to explain it |
| disk / RAM | one variant at a time (21 GB) | same per variant, more slice traffic (several donors) |
| attribution | clear | none without extra variants |
| chance of +30 % agentic | depends on the donor's own advantage, measurable beforehand | not higher [I]: summing partial gains is not guaranteed, and interference can cancel them |

**Choice: Strategy A.** Multi-donor is useful only after a single donor has been shown to work. It must not
replace the single-donor experiment, because without it a multi-donor result cannot be attributed or trusted.

## 6. Recommended path (each step needs its own authorisation)

1. **Finish T0-a** (running): baseline B on agent-dev-24-v1 and the protected DEV suites.
2. **T0-c2, read-only:** do deltas survive Q4_K?
   - On sampled experts, compute cos(Q4(W + λΔ) − Q4(W), λΔ) with llama.cpp's own quantiser, λ ∈ {0.5, 1.0}.
   - Inputs: official AgentWorld and Qwen3.6 slices, ≤ 3 GB of reads, nothing stored.
   - If the cosine is low, the transplant must keep the patched tensors at higher precision (Q5_K/Q6_K for the
     whole tensor, which costs file size) or it will mostly add noise.
3. **Donor admission, no variant, needs downloads.**
   - Run the frozen agent-dev-24-v1 on the donor itself: AgentWorld, and **one** agent-trained same-parent donor.
     Logics-SWE is recommended, since its training (repository-level software engineering) matches agent-dev-24-v1
     best [I].
   - Pre-registered reading: a donor is worth transplanting only if its own score reaches at least
     ⌈1.3 · B⌉ / 24, or clearly exceeds B on the paired episodes.
   - If neither donor does, the +30 % goal via transplant is improbable, and that is reported before any variant
     is built.
4. **Main experiment, one variant family.**
   - Donor: the best admitted donor; AgentWorld if it passes, since it is the owner's chosen direction.
   - Change: S25, λ = 1.0, original router.
   - Control: λ = 0, which must be byte-identical.
   - Screen first, then full DEV.
   - The choice of donor is fixed by step 3, before any transplant result.
5. **The one additional experiment, only if step 4 passes the DEV target or comes within 2 episodes of it.**
   - Variant: a two-donor variant, with the main donor on its S25 set and the second admitted donor on the
     disjoint next-best set of the same layers.
   - **Question:** does a second donor add agentic gain beyond the best single-donor variant without breaking a
     protection?
   - **Decision it changes:**
     - if yes, the final model is multi-donor;
     - if no, or if any protection fails, the final model is single-donor.
   - If step 4 fails clearly, the additional experiment becomes **the second donor alone** (same S25, λ = 1.0).
     That answers whether the problem was the donor (world model) or the method (expert-only transplant).

## 7. Costs [E]

The network is assumed at 2.4–10 MB/s: the low value was measured with the machine busy, the high value is a guess
for an idle machine.

| step | download / reads | disk | RAM / GTT | machine time |
|---|---|---|---|---|
| T0-c2 | ≤ 3 GB of reads, nothing kept | — | < 2 GB | 0.5–1 h |
| admission, per donor | own GGUF from the official BF16: 70 GB download + 70 GB F16 temporary + 21 GB Q4_K_M; a third-party GGUF would be 21 GB, but its provenance must be verified first | peak about 91 GB, then 21 GB (+21 GB .jns) | quantise: about 4 GB; eval: as T0-a | download 2–8 h; convert and quantise about 1 h; agent-dev-24 about 3 h |
| main transplant (S25) | slices of 2 560 experts × 3 checkpoints ≈ 48 GB of reads, nothing kept | 21 GB variant + 21 GB .jns | < 2 GB build; eval as T0-a | reads 1.5–6 h; screen about 2 h; full DEV about 9 h |
| additional experiment | about 48 GB more reads | same | same | same |
| final held-out confirmation | — | — | — | about 9 h |

GPU: Janas uses the iGPU for prompts only, and the Phase 3 benchmark found the GPU options within 5 % [V]. No
heavy GPU load beyond the evaluation runs is expected.

## 8. Conditions that would invalidate the project

1. No donor reaches a clear advantage over the base on agent-dev-24-v1 (§6 step 3). The +30 % is then out of reach
   of transplants by construction [I].
2. The base already scores 19/24 or more on agent-dev-24-v1 or agent-v1. Then ⌈1.3 · B⌉ > 24 and +30 % cannot be
   measured.
3. Deltas do not survive Q4_K (T0-c2), and higher precision costs more memory than the 32k target allows.
4. The λ = 0 control is not byte-identical: the pipeline is invalid until fixed.
5. Simulation leakage or false refusals rise with the transplant. These are protection failures, whatever the
   agentic gain.
6. The donor's capability lives mainly in the non-expert tensors (attention, DeltaNet), which the owner excluded.
   An expert-only transplant then transfers little; T0-c already shows those tensors moved [V].
