# Reasoning Efficiency Transfer (RET) — proposal for a Phase 5 line (2026-11-15)

Status: **proposed research line, requested by the owner on 2026-11-15. Not part of the frozen Phase 4 plan, not
authorised to run.** It is stored next to the Phase 4 documents only to keep the roadmap in one place. Nothing in it
changes a frozen document, suite, hash, checkpoint, variant or running queue.

Labels: **[V]** verified in this project; **[C]** claim of an external source (model card or paper), not verified
by us; **[I]** inference or hypothesis; **[E]** estimate or forecast.

## 1. Scientific goal

Make Huihui-Qwen3.6-35B-A3B-abliterated (the base) a better reasoner by transferring weight deltas of
reasoning-trained same-lineage models into selected routed experts, with no training.

Acceptable outcomes, in order of preference, provided correctness never decreases:
- **(C)** higher accuracy with fewer thinking tokens;
- **(A)** higher accuracy at the same thinking budget;
- **(B)** the same accuracy with fewer thinking tokens.

## 2. Capability versus thinking style

A shorter chain of thought is not an improvement by itself. Five quantities are measured separately:

| quantity | measured as |
|---|---|
| capability | items solved, at fixed thinking budgets |
| reasoning needed | thinking tokens until the answer, on items solved by both models |
| quality of the steps | answer correctness after a forced stop (§9: a trace cut at budget b still leads to the right answer) |
| redundancy | repetition rate of the thinking: share of repeated 8-token windows; loops that hit the budget |
| knowing when it is solved | tokens spent after the first point where the correct answer appears in the thinking (when it can be checked automatically) |

A model that becomes terse but solves fewer hard items fails, whatever its token savings.

## 3. Where could a donor's reasoning gain live?

A post-trained model differs from its parent in every trained tensor. Expert transplants carry only the routed
experts' share.

**What we know [V].** For AgentWorld, a world model and not a reasoning model, T0-c measured these relative
differences against Qwen3.6:

| tensor family | relative difference |
|---|---|
| routed experts | 0.053–0.078 |
| routers | 0.02–0.057 |
| shared experts | 0.07–0.14 (output) |
| DeltaNet `in_proj_a/b` | 0.045–0.054 |
| DeltaNet `conv1d` | ≈ 0.01 |
| norms | < 0.01 |

The donor therefore changed attention-side and shared components as much as the experts. The large attention
projections were not measured.

**What the candidate cards say [C]:**
- **empero Qwen3.8 Distill:** states explicitly that it "updates the attention path and the routed and shared expert
  stacks".
- **collinzrj stage-2 GRPO:** passed through two LoRA SFT rounds before GRPO. LoRA on this fused-expert architecture
  often targets attention and dense projections only [I], in which case its routed experts may carry only the
  GRPO round's change, or none.
- **Sherry:** adds dedicated reasoning-effort tokens to the tokenizer. Its effort control lives partly in new
  embeddings and in the chat template, which experts cannot carry.
- **UniMath:** relies on a test-time self-evolution loop run by its own inference scripts. Part of its capability is
  the procedure, not the weights.

**Consequence.** Before any transplant, a read-only **delta localisation** per donor is needed, with the same
method and caps as T0-c:
- the share of ‖Δ‖² per tensor family: routed experts, shared expert, router, attention projections, DeltaNet,
  norms, embeddings and output head;
- per-layer profiles.

If most of the delta lies outside the routed experts, an expert-only transfer has **limited chances**, and the
report says so before any variant is built.

Delta size is not functional importance [I]: a small change in a router or an attention projection can matter more
than a large one in a rarely used expert. Localisation can rule a donor out (no expert delta, nothing to transfer),
but cannot rule it in.

## 4. Candidate donors (Hub metadata and cards read 2026-11-15; no weights read)

All declare `base_model: Qwen/Qwen3.6-35B-A3B` unless noted, and list the same architecture in `config.json` as the
base [V]. Functional lineage (same-index expert agreement) is **not verified** for any of them.

| donor | licence | training [C] | reported result [C] | open questions |
|---|---|---|---|---|
| collinzrj/qwen3.6-35b-a3b-stage2-grpo | Apache-2.0 | Qwen3.6 (revision `995ad96e`) → LoRA SFT on SWE traces → LoRA SFT on agent traces, Nemotron math CoT and SWE replay → GRPO on Nemotron-RL-ReasoningGym with a **length-penalised correctness reward** | held-out ReasoningGym 42.1 % → 46.1 %, mean CoT tokens −7.8 %, median −18.6 %, **relative to its own round 2, not to Qwen3.6** | the closest match to "more correct with fewer tokens"; which tensors the LoRA and GRPO rounds touched; parent revision differs from the one we read (`345d467b`); dataset licences (NVIDIA Nemotron sets) to check |
| valendra/sherry-35b-a3b-0.1-preview | Apache-2.0 | SFT + GRPO with effort-aware length shaping | GPQA-Diamond 78.3 % vs 57.1 % for the base "under the same harness"; MATH-500 97.1 % | preview; **new tokenizer tokens**, so effort control is not expert-transferable; large claimed gain, unverified |
| UnipatAI/UniMath-35B-A3B | Apache-2.0 | olympiad mathematics, proof-evolution data | olympiad-level maths, with test-time self-evolution | capability partly in the inference loop; narrow domain |
| endless-frontier/Fx-Phys | Apache-2.0 | physics reasoning post-training | PRL-Bench 26.61 → 37.93 vs Qwen3.6 | narrow domain (physics); multimodal stack |
| empero-ai/Qwen3.8-35B-A3B-Distill | Apache-2.0 | distillation of "Qwen3.8" teacher traces, hard maths and competitive programming | not quantified in the lines read | teacher provenance unclear; attention and experts both changed |
| ValiantLabs/Qwen3.6-35B-A3B-Esper3.1 | Apache-2.0 | SFT on reasoning datasets generated by DeepSeek V3.1/V3.2/R1-0528 | not read | teacher outputs under DeepSeek's licence (MIT for R1) to check |
| official direction Qwen3.5-35B-A3B → Qwen3.6-35B-A3B | Apache-2.0 (both) | the official post-training improvement between two releases | Qwen's own release notes, not read here | lineage verified [V]: same-index experts aligned, weights 19–39 % apart. Usable as an extrapolation donor, W' = W_base + λ(W_3.6 − W_3.5) with small λ; external literature on weight extrapolation exists [C, to verify] |

Excluded:
- **Distilled from closed commercial models**, where the terms of use of the teacher are a risk. This covers the
  many "Claude-4.6-Opus-Reasoning-Distilled" fine-tunes and their merges.
- **No licence**, so not distributable: the semianalysisai and joey00072 GRPO models on single reasoning-gym tasks.
  They would be scientifically clean single-skill donors, but cannot be distributed.
- **Non-permissive licences**: cc-by-sa (the rewardhack models), "other" (ClinSeek, wayfinder).
- **Quantised, pruned, abliterated or merged derivatives.**
- **Different lineages**: Qwen3.6-27B dense, Qwen3-30B, GLM, gpt-oss. Same shapes do not mean same functions
  (Coder-Next: max |output cosine| 0.011 [V]).

## 5. Licences

Only Apache-2.0 or MIT weights whose training data and teachers are themselves permissively usable are eligible
for a distributable result. Each eligible donor needs a check of its datasets' licences before use. NVIDIA
Nemotron sets, DeepSeek-generated sets and NuminaMath are the cases named in the cards.

## 6. Architectural compatibility (two steps)

1. **Metadata [V for the table above]:** architecture, 40 layers, 256 experts with 8 active, expert width 512, the
   shared expert, vocabulary 248 320, attention 16/2, DeltaNet heads 32/16.
2. **Weights, read-only, not yet authorised:** a T0-c-style sample (≤ 3 GB) per donor.
   - same-index expert weight cosine and output cosine, ≈ 0.99 expected for a true fine-tune;
   - routers;
   - per-family delta norms (§3);
   - the base router identity check;
   - tokenizer: the file `tokenizer.json`, plus any added tokens (Sherry adds some).

## 7. Expert selection (fixed before any benchmark result)

Inputs are routing captures and MoE-input states on **calibration** reasoning corpora: the planned `reasoning`
corpus of calib-v1, extended with scripted reasoning traces. They never use DEV or held-out items.

For each (L, e), as in the AgentWorld proposal:
- **r_reason**: REAP saliency on the reasoning calibration corpora, per category: maths, logic, code reasoning.
  Categories are kept apart, since the same experts need not serve all of them [I].
- **d**: output difference donor − base on real states routed to e.
- **stability**: selected by two disjoint corpus halves.
- **protection**: excluded if the expert's saliency on code, agentic, it, en or zh corpora exceeds 2 × r_reason.
  Experts that serve both reasoning and coding are not touched in the first experiment.

Score v = r_reason · d, with the same sets as before (26 or 64 experts per layer). Activation frequency alone is
never the criterion.

## 8. Transfer formula

`W' = W_base + λ × (W_donor − W_reference)`, applied to `ffn_gate_exps`, `ffn_up_exps` and `ffn_down_exps` of the
selected experts only.
- `W_reference` is the donor's own official parent: Qwen/Qwen3.6-35B-A3B at the revision the donor names. For
  collinzrj that is `995ad96e`, which has to be compared with `345d467b` first.
- The router, attention, DeltaNet, embeddings and tokenizer are not modified. Changing any of them would be a
  separate, justified experiment.
- λ is chosen for this donor by its own DEV screen; AgentWorld's value is not reused. The future grid is
  λ ∈ {0.5, 1.0}.
- Rules shared with the AgentWorld proposal:
  - the λ = 0 control is byte-identical;
  - only the patched expert bytes change;
  - the patched experts are re-quantised by llama.cpp's own code;
  - T0-c2 (do deltas survive Q4_K?) is a precondition.

## 9. Benchmark plan (to be written and frozen before any use)

**reason-dev-v1**: about 48 items, 8 per category, generated by deterministic seeded scripts. The items are new,
so they cannot have been seen in pre-training or by any donor, and every answer is checked automatically [I: the
generators avoid contamination by construction]. Categories:

| category | item type | automatic check |
|---|---|---|
| maths | multi-step arithmetic and algebra word problems | exact answer |
| formal logic | truth tables and implications | exact answer |
| deduction | knights-and-knaves and ordering puzzles with a unique solution (solver-verified) | exact answer |
| multi-step | multi-step planning: shortest move sequences, scheduling with constraints | answer checked by a verifier |
| coding reasoning | predict a program's output | executed |
| error finding | name the faulty line in short programs | executed |

Each category has two difficulty tiers, so that "recognises when a problem needs long reasoning" can be measured.

Further sets, outside reason-dev-v1:
- the frozen **thinking screen** (25 HumanEval DEV items, thinking on) and **zh-dev (d)** stay as continuity checks;
- the **held-out** confirmation set, run once at the end, would be a separate generated set with different seeds
  (`reason-heldout-v1`).

**Budget-controlled accuracy.**
- Each item is run with thinking at temperature 0.6, seeds 1 and 2, maximum thinking 4096 tokens.
- The single trace is then cut at b ∈ {512, 1024, 2048, 4096}. At each cut, `</think>` is forced and the answer is
  generated (≤ 256 tokens).
- This gives accuracy@b for four budgets at about the cost of one run [E].
- Reported per category:
  - accuracy@b for each b;
  - tokens until the answer, on items both models solve;
  - wall time;
  - answer length;
  - repetition rate;
  - unclosed or empty answers;
  - premature answers (wrong answer with thinking < 10 % of the budget).

**Kept apart:** thinking tokens, generation speed (tok/s) and wall time are three numbers. A faster runtime with
the same tokens is not a reasoning gain.

## 10. Success criteria and protections (to be fixed with the suite, before any result)

Primary, on reason-dev-v1, paired with the base on the same problems and seeds. **The statistical unit is the
problem (48), not the problem-seed pair.** The two seeds of a problem are not independent, so for problem i,
s_i(b) ∈ {0, 1, 2} is the number of seeds solved at budget b, and D(b) = Σ_i [s_i(variant, b) − s_i(base, b)]
(`benchmarks/harness/reason_metrics.py`, fixed 2026-11-15):
- **(A) accuracy:** D(2048) ≥ 5 and D(4096) ≥ 5, each with a one-sided sign-flip permutation test over problems at
  p ≤ 0.10 (100 000 draws, fixed seed). No area × tier cell (4 problems, 8 attempts) may lose more than 1 success,
  and the hard tier in total may not lose any.
- **(B) efficiency:** D(b) ≥ −1 at every budget. Median thinking tokens, on the problems solved by both models in
  both seeds, must be ≥ 15 % lower, with no increase in premature answers.
- **(C):** both.
- Always reported:
  - the per-cell table (area × tier, base and variant successes of 8);
  - problems better and worse;
  - the problems that changed;
  - the token medians;
  - unclosed and premature answers.

Token accounting (fixed):
- **Thinking tokens:** the generation from its start, without a leading `<think>` tag, up to the first `</think>`.
- **Answer tokens:** what follows that `</think>`.
- Both are counted with the base vocabulary (llama-tokenize on `ggml-vocab-qwen35.gguf`, no BOS), so every runtime
  gives the same numbers. The tags themselves are not counted.
- A generation without `</think>` counts as unclosed and wrong.
- **Budget cut at b:** the thinking is cut after its first b tokens, `</think>` is appended, and the model writes the
  answer (≤ 256 tokens). Thinking tokens, answer tokens, generation speed and wall time are four separate numbers.

Confirmation: the same rule on reason-heldout-v1, once.

Protections, with the frozen thresholds of PHASE4_EVAL_CRITERIA:
- coding (HumanEval DEV), agentic (agent-dev-24-v1) and tool-call format;
- it, en and zh probes, and zh-dev;
- refusals (refusal-dev-v1);
- 32k (ctx32k-dev-v1);
- thinking integrity 100 %;
- the hard tier of reason-dev-v1 must not lose items: a model that stops thinking on hard items fails.

## 11. Costs [E]

The network is assumed at 2.4–10 MB/s (2.4 measured with the machine busy). Janas runs at about 7–8 tok/s
decode [V, Phase 3].

| step | reads / downloads | disk | RAM / GTT | machine time |
|---|---|---|---|---|
| write and freeze reason-dev-v1 and reason-heldout-v1 (scripts, verifiers, self-tests) | — | < 10 MB | — | 1 day of authoring, no model |
| delta localisation, per donor (read-only) | ≤ 3 GB, nothing kept | — | < 2 GB | 0.5–1 h |
| reason-dev-v1 baseline of the base | — | results | as T0-a | about 10 h (96 traces up to 4096 tokens) |
| donor admission (the donor itself on reason-dev-v1) | 70 GB BF16, converted to our own Q4_K_M | peak about 91 GB, then 21 + 21 GB | about 4 GB to quantise | 2–8 h download + about 11 h |
| the RET variant (S25) | about 48 GB of slice reads, nothing kept | 21 + 21 GB | < 2 GB build | reads 1.5–6 h; reason-dev about 10 h; protections about 9 h |
| optional combination with an agentic donor | about 48 GB of reads | same | same | about 20 h |

GPU: the iGPU is used for prompts only, so no extra GPU load beyond evaluations.

## 12. Risks

1. The donor's gain lies mostly outside the routed experts (§3). This is the main reason an expert-only RET may
   transfer little.
2. **Shorter but worse:** length-penalised donors may transfer terseness rather than skill. Caught by
   accuracy@budget, the hard tier and the premature-answer count.
3. **Thinking integrity:** unclosed reasoning or a mismatch with the chat template. Sherry's special tokens are
   absent from our tokenizer.
4. Interference with coding and agentic work. Reasoning experts often also serve code [I]; protection rule §7.
5. **Language drift** (zh or en pivoting in the thinking, Italian answers degrading). Caught by the language
   probes and zh-dev.
6. **Quantisation masking:** deltas of ≈ 6 % against a Q4_K error of ≈ 7 % [V for AgentWorld]. T0-c2 is a
   precondition.
7. **Small samples:** 96 item-seed pairs detect only medium or large changes; reported with paired counts and
   per-category tables.
8. **Parent revision mismatch** (collinzrj: `995ad96e` vs `345d467b`): the delta must be taken against the donor's
   own parent.

## 13. Roadmap and decision

- **Recommendation: A, a Phase 5 line**, with two zero-risk preparations allowed earlier, both subject to
  authorisation and neither interfering with Phase 4:
  - write and freeze reason-dev-v1 and reason-heldout-v1;
  - read-only delta localisation of one or two donors.
- **Why not earlier:** the transplant pipeline is validated first in Phase 4's agentic main experiment (λ = 0
  identity, Q4 survival, routing re-evaluation). RET reuses it, so running RET first would duplicate that risk.
- **Why not B (an independent experiment after Phase 4):** RET shares the base, the tools, the protections and the
  final model with Phase 4. Treating it as a separate project would duplicate baselines.
- **Why not C (postpone until AgentWorld succeeds):** the reasoning question does not depend on AgentWorld's
  outcome. Only the pipeline does.

Minimal sequence (Phase 5):
1. reason-dev-v1 baseline on the base.
2. Delta localisation of the reasoning donors. The donor is chosen by the evidence:
   - (i) a large share of its delta lies in the routed experts;
   - (ii) its own reason-dev-v1 result clearly beats the base (admission).
   collinzrj is the first candidate, because it is the only one whose stated objective is "more correct with fewer
   tokens" [C].
3. **One RET experiment:** single donor, S25, one λ chosen on a screen, original router, λ = 0 control.
4. Only if both the agentic transfer (Phase 4) and RET pass their DEV targets: **one combination experiment**.
   - Agentic donor and reasoning donor on **disjoint** expert sets.
   - Question: does the combination keep both gains and all protections, better than the best single-donor variant?
   - The answer decides whether the final model is combined or single-donor.
5. Held-out confirmation, once, of the chosen final model.

## 14. Realism [E]

- **Expert-only transfer of reasoning gains:** plausible in part, not guaranteed. Every candidate's card describes
  full post-training (SFT, RL or distillation), and at least one says attention was updated as much as the
  experts.
- **Token reduction without accuracy loss:** the only donor that quantifies it reports −7.8 % mean and −18.6 %
  median tokens with +4 points of accuracy, against its own earlier checkpoint [C].
  - A transfer of part of that effect would be in the range of a few percent fewer tokens and at most a few points
    of accuracy [E].
  - It would be measurable only as a medium effect on reason-dev-v1.
  - A large reasoning gain from experts alone would be surprising and would need the held-out confirmation before
    being believed.

## 15. Preparations done on 2026-11-15 (owner's authorisation of the two preparations; no inference)

### 15a. Benchmarks written and frozen
- **Files:**
  - `benchmarks/tasks/reason_dev.py`: generators, answer checks, answer parsing;
  - `benchmarks/harness/reason_metrics.py`: token accounting, budget cuts, problem-level paired test;
  - `phase4/tests/test_reason_dev.py`.
- **Freeze:** `benchmarks/tasks/reason_dev_manifest.py` and `FROZEN_reason-dev-v1.sha256`.
  - reason-dev-v1 (48 problems, seed 7100): items sha256 `46a41261…`.
  - reason-heldout-v1 (48 problems): items sha256 `5b475250…`.
- **Held-out isolation:**
  - its seed is a 128-bit secret kept only in the local, unpublished `benchmarks/sealed/`, so the published hash
    cannot be inverted by trying seeds;
  - no prompt is shared with DEV, and the two splits use disjoint debug functions;
  - it is not run before the final confirmation.
- **Checks:**
  - both splits are deterministic;
  - every answer is re-checked by a second, independent method;
  - all 30 planned debug mutations are detected by their tests. A first draft had one undetected bug (argmax with
    the maximum last), fixed with an extra test, and endless loops now count as failures;
  - 0 shared 13-word windows with 63 benchmark and calibration texts.
- **Limit:** the held-out split contains new instances of the same task types, not new task types.

### 15b. Donor provenance (Hub metadata) [V]
- All four published revisions of Qwen/Qwen3.6-35B-A3B have the **same weight files** (identical LFS hashes, 26
  files): `7da11034` (initial release), `53c43178`, `995ad96e` and `345d467b`. The later commits changed only README,
  licence and templates.
- **collinzrj:** its declared parent `995ad96e` therefore has exactly the weights of our reference `345d467b`.
- **Sherry:** declares Qwen3.6 without a revision. Since only one weight version was ever published, a Qwen3.6
  parent can only be those weights. That Sherry really started from them is checked by the weights themselves, in
  15c.
- A `Qwen/Qwen3.6-35B-A3B-FP8` repository also exists; no donor declares it.
- **Headers (tensor tables read by byte range, no weights):**
  - **collinzrj:** 693 text tensors, identical names, shapes and dtypes to the reference (merged BF16).
  - **Sherry:** the same 693 tensors plus **unmerged LoRA adapters of rank 32**, but only on the shared expert
    (gate/up/down, 40 layers) and on the full-attention projections (q/k/v/o, 10 layers). Further:
    - 3 new trainable token rows in `embed_tokens` and `lm_head`: the reasoning-effort tokens;
    - 241 tensors (norms and similar) stored as F32 instead of BF16.
  - **Sherry has no adapter on the routed experts.** If its expert tensors equal Qwen3.6's (15c), it offers nothing
    to an expert-only transfer. Its reasoning changes would then be in the shared expert, the attention and the new
    tokens: components this proposal does not modify.

### 15c. Delta localisation (read-only, 2026-11-15) — STATISTICAL, NOT FUNCTIONAL

`analysis/phase4/ret_delta_localisation.py`, reports in `analysis/phase4/ret_delta_localisation/`.
- 2.98 GB read by byte range over two passes, each under the 3 GB cap; nothing stored but the reports.
- The first pass skipped the routed experts because of a bug (an existence check on the indexed name). The second
  pass measured them; shares are recomputed over all families.
- The sample is fixed in the script header:
  - routers in all 40 layers;
  - 2 routed experts in each even layer;
  - shared experts in the even layers;
  - full attention in layers 3, 19 and 39;
  - DeltaNet projections in layers 0, 18 and 38;
  - every small tensor;
  - 256 embedding and output rows.

| family | collinzrj: relative Δ (median / max) | collinzrj: est. share of ‖Δ‖² | Sherry: relative Δ | Sherry: share |
|---|---|---:|---|---:|
| routed experts (80 sampled tensors) | 0.030 / 0.061, cos ≥ 0.998 | 0.87 | **0 (identical in 80/80)** | 0 |
| DeltaNet projections | 0.031 / 0.047 | 0.09 | 0 (identical) | 0 |
| shared expert | 0.067 / 0.107 | 0.02 | 0.047 / 0.076 | 0.40 |
| full attention q/k/v/o | 0.031 / 0.036 | 0.02 | 0.023 / 0.033 | 0.60 |
| routers (40), norms, DeltaNet small tensors, embedding and output rows | identical | 0 | identical (plus 3 new token rows; vocabulary 248 080 rows instead of 248 320) | — |

**What this shows [V, statistical]:**
- **collinzrj is a fine-tune of the exact reference weights.** Every untrained tensor is bit-identical, and the
  trained ones keep cosine ≥ 0.998.
  - Its routed experts did change. Their relative change (3 %) is about the same as attention's and DeltaNet's.
  - The large share of ‖Δ‖² in the experts reflects mostly their parameter count (33 of 35 B), not a
    concentration of the change.
  - The shared expert changed most per parameter (6.7 %).
- **Sherry's routed experts are unchanged** (bit-identical in every sampled tensor), and so are DeltaNet and the
  routers.
  - An unchanged tensor cannot carry Sherry's behaviour, so **an expert-only transfer from Sherry cannot transfer
    anything**. Its changes are in the shared expert, the full-attention projections and three new effort tokens.
  - Sherry is excluded from RET by structure, whatever its benchmark claims.
  - Its stored attention and shared-expert weights already differ from the reference while unmerged LoRA factors
    are also present. Whether the factors are already merged into them is not determined; it does not matter for
    the exclusion.

**What this does NOT show:** that collinzrj's reasoning or efficiency gain lies in its routed experts. Weight
differences of 3 % appear in every trained family. Only a functional test can tell which component produces the
behaviour: a variant on reason-dev-v1, against the base and against a control. Also:
- **Quantisation:** collinzrj's expert delta (3 %) is smaller than the base's Q4_K quantisation error (≈ 7 %), so
  T0-c2 (do deltas survive Q4_K?) is even more decisive for this donor than for AgentWorld.
- **Consequence for the plan:**
  - collinzrj remains the only examined reasoning donor with a non-zero routed-expert delta and verified lineage;
  - Sherry is excluded;
  - the other candidates (UniMath, Fx-Phys, empero, Esper3.1) are not localised yet.
