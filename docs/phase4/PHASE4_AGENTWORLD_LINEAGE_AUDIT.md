# Phase 4 — AgentWorld lineage and BF16 reference audit (2026-11-17)

Owner's request of 2026-11-17: verify that the reference used to compute AgentWorld's delta is correct, before C8
or T1-a. **Read-only analysis.**

What was done:
- the local model card and config of AgentWorld were read;
- already existing measurement reports were reused (T0-c, matcher, V1/V2);
- the sha256 of AgentWorld's band tensors was computed locally (read only, 85 s);
- **Hub metadata only** was read: model info, commit lists, LFS hashes of file trees, model cards. These are
  small JSON and text files (about 0.2 MB in total), saved in `analysis/phase4/agentworld_lineage/hub_metadata/`.

Not done:
- no weights were downloaded or read by byte range, and Qwen3.5 was not downloaded;
- no conversion, variant, inference, move or deletion.

`PHASE4_T1_SPEC_FROZEN.md` and the frozen Phase 4 plan are unchanged; corrections are recorded as errata (§7).

Evidence labels:
- [V] verified: data, hashes or metadata;
- [C] claim from a model card;
- [I] inference;
- [E] estimate.

---

## 1. Verified provenance of AgentWorld

- **The card names Qwen3.5-35B-A3B-Base as its base [C].** The model card in the downloaded snapshot (revision
  `60d2b043`) declares `base_model: Qwen/Qwen3.5-35B-A3B-Base`. Its "Model Overview" says "Base Model:
  Qwen3.5-35B-A3B-Base" and "Training Stage: Continual Pre-Training (CPT) → Supervised Fine-Tuning (SFT) →
  Reinforcement Learning (RL, GSPO)".
  - **No revision of the base is named**: the link points to the repository, not to a commit.
- **Config [V]:** `dtype: bfloat16`, `transformers_version: 4.57.0.dev0`. There are 693 text tensors and no vision
  tensors; the card says the checkpoint holds language-model weights only.
- **History [V]:** 9 commits. The weights were uploaded once (`a6a5fe52`, 2026-06-23). Later commits change the
  README or delete two auxiliary files (`.msc`, `.mv`).
- **Lineage fingerprint [V, from T0-c].** Some small tensors are **numerically identical**, i.e. relative
  difference exactly 0, so bit-identical in BF16, in AgentWorld and official Qwen3.6:

| tensor | identical layers |
|---|---|
| `linear_attn.dt_bias` | 17 of 30 |
| `linear_attn.A_log` | 8 of 30 |

  Every other tensor differs.
  - Independently initialised models cannot share exact values.
  - So AgentWorld and Qwen3.6 **inherit these tensors from a common ancestor checkpoint** [I].
  - That ancestor is plausibly Qwen3.5-35B-A3B-Base, but that is **not verified**, since the base's weights were
    not read.

## 2. Exact checkpoint revisions

| model | role | revision | weights across revisions | evidence |
|---|---|---|---|---|
| `Qwen/Qwen-AgentWorld-35B-A3B` | donor | `60d2b0434a53d2e62a7c00a489586815d94ebffb` | uploaded once, verified locally (35/35 files) | [V] |
| `Qwen/Qwen3.5-35B-A3B-Base` | AgentWorld's declared parent | **not stated by AgentWorld** | **10 commits, one weight version.** The 14 safetensors LFS hashes are identical between the upload commit `cbb3419314a02b3597a1a8640a25c53dba36b0b6` (2026-02-24) and today's `main`, `0f0813072d2358973511097385626f21fcb6d422` (2026-04-23); later commits touch only README, tokenizer, video and LICENSE files | [V metadata] |
| `Qwen/Qwen3.6-35B-A3B` | current reference | `345d467b117d1fd5eda9b879a5988de9ae5f47a7` | 4 commits, one weight version (REASONING_EFFICIENCY_TRANSFER §15b) | [V metadata] |
| `Qwen/Qwen3.5-35B-A3B` (instruct) | context only | `59d61f3ce65a6d9863b86d2e96597125219dc754` | declares `base_model: Qwen/Qwen3.5-35B-A3B-Base` | [V metadata, C] |

Answers to the owner's questions:

1. **Which revision of Qwen3.5-35B-A3B-Base is AgentWorld's parent?**
   - Not named. Every published revision carries the same weights [V], so if AgentWorld started from the
     published weights, the parent is uniquely defined. Pinning `0f081307…` or `cbb34193…` gives the same bytes.
   - That AgentWorld started from exactly the published bytes, and not from an unpublished internal checkpoint, is
     a card claim [C] that cannot be verified without the base's weights.
2. **Which Qwen3.6 revision is the current reference?** `345d467b…`, and all its revisions share the same weights
   [V].
3. **Do the two share the same weights in the tensors concerned?**
   - **No.** In layers 30–39, AgentWorld's experts differ from Qwen3.6's by 5–8 % [V] (§3).
   - Whether Qwen3.6 and AgentWorld's parent (Qwen3.5-35B-A3B-Base) share weights is **unknown**: no data from
     the base was read.
   - The Qwen3.6 card names no base model; it says "Training Stage: Pre-training & Post-training" [C].
4. **Intermediate transformations [V, C]:**
   - **Delta side:**
     - AgentWorld and Qwen3.6 are both BF16, with the same fused `gate_up_proj` [256, 1024, 2048] and `down_proj`
       [256, 2048, 512] layout and the same text tensor names.
     - Qwen3.6 has 19 extra MTP tensors and a vision tower; AgentWorld has neither.
     - No re-quantisation or format conversion of the weights is visible.
     - The Qwen3.5 base (14 shards, 71.9 GB) is a vision-language checkpoint; its text tensor names were not
       checked (its index was not read).
   - **Base side:**
     - Huihui abliteration of Qwen3.6, then mradermacher's i1 Q4_K_M quantisation;
     - these affect W_base, not the delta;
     - as instructed, the Q4_K_M file is never used as a reference.

## 3. Comparisons available (layers 30–39, routed experts)

All rows reuse existing reports; no new weights were read.

**A. AgentWorld vs Qwen3.6 official (BF16 against BF16)** — T0-c, 4 experts per layer, 40 experts in total, at
indices (37·L + {0, 64, 128, 192}) mod 256. Per-matrix values: `analysis/phase4/t0c_official_diff/report.json`.

| layer | weight cos (min–max) | relative difference ‖AW − Q36‖/‖Q36‖ | absolute ‖Δ‖ per matrix (gate / up / down) |
|---|---|---|---|
| 30 | 0.9971–0.9979 | 0.064–0.076 | 0.72–0.85 / 0.71–0.81 / 0.72–0.84 |
| 31 | 0.9966–0.9981 | 0.061–0.083 | 0.69–0.98 / 0.68–0.94 / 0.70–0.95 |
| 32 | 0.9969–0.9979 | 0.065–0.078 | 0.71–0.87 / 0.71–0.84 / 0.74–0.82 |
| 33 | 0.9972–0.9981 | 0.060–0.075 | 0.67–0.87 / 0.68–0.83 / 0.69–0.82 |
| 34 | 0.9973–0.9983 | 0.058–0.073 | 0.65–0.82 / 0.65–0.82 / 0.68–0.83 |
| 35 | 0.9973–0.9985 | 0.054–0.073 | 0.67–0.89 / 0.66–0.86 / 0.68–0.89 |
| 36 | 0.9972–0.9985 | 0.055–0.075 | 0.72–0.89 / 0.70–0.86 / 0.71–0.86 |
| 37 | 0.9969–0.9981 | 0.061–0.078 | 0.71–0.91 / 0.69–0.89 / 0.68–0.90 |
| 38 | 0.9978–0.9984 | 0.055–0.065 | 0.67–0.82 / 0.66–0.84 / 0.66–0.86 |
| 39 | 0.9978–0.9986 | 0.052–0.066 | 0.66–0.81 / 0.63–0.78 / 0.61–0.73 |

Other tensors of the band (T0-c):
- routers 4.8–5.7 %;
- shared expert 4.9–8.1 %;
- DeltaNet `in_proj_a/b` 5.5–5.8 % (layer 30);
- norms 0.5–0.8 %.

V2 confirms the expert difference on 40 further experts in the same band, with per-layer medians of 5.3–7.4 %,
lowest in layer 39.

**B. Qwen3.5-35B-A3B instruct vs Qwen3.6** — matcher, experts 0–3; in the band only layer 39:
- weight cos 0.962–0.982;
- relative difference **0.190–0.277**.

AgentWorld vs Qwen3.5 instruct in layer 39 is the same size, 0.186–0.275. Taking Qwen3.5 instruct as origin, the
two task vectors have cos 0.959–0.976. So AgentWorld is about 6 % from Qwen3.6, and both are about 20–28 % from
Qwen3.5 instruct.

**C. Huihui Q4_K_M base vs Qwen3.6** — V1, 40 experts, layers 30–39:
- gate and up 7.3 %; down 2.8 % in the Q6_K layers and 7.6–7.8 % in the Q4_K layers;
- this matches the quantisation error of each type;
- any abliteration share is not separable from these data.
- Not used as a reference.

**D. Qwen3.5-35B-A3B-Base:** no comparison is possible. No weight of the base was read.

**Hashes [V]:**
- AgentWorld's 20 band tensors (`gate_up_proj` and `down_proj`, layers 30–39): sha256 in
  `analysis/phase4/agentworld_lineage/agentworld_band_tensor_sha256.json` (sha256 `fd8acc12…`), computed locally.
- The 30 band tensors of the Huihui base: in `analysis/phase4/t1_i0/base_identity.json`.
- Qwen3.6 and Qwen3.5-Base tensor hashes: **not available**. Only file-level LFS hashes are known, over different
  shard layouts, so tensors cannot be compared by hash without reading them.

**Classification of the differences:**

| kind | where |
|---|---|
| bit-for-bit equality | none among band expert tensors of different models; only `dt_bias` (17/30 layers) and `A_log` (8/30) between AgentWorld and Qwen3.6 |
| numerical equality | the same small tensors; no expert tensor |
| quantisation differences | Huihui Q4_K_M vs Qwen3.6: 7.3 % (Q4_K) and 2.8 % (Q6_K), consistent with the type |
| revision or post-training differences | AgentWorld vs Qwen3.6: 5–8 % in experts, rising slightly with depth in the earlier T0-c layers, lowest at 39; Qwen3.5 instruct vs Qwen3.6: 19–28 % at layer 39, 31–39 % at layers 0 and 20 |
| systematic | AgentWorld and Qwen3.6 move almost together away from Qwen3.5 instruct (task-vector cos 0.96–0.99), and share exact `dt_bias`/`A_log` values: a common ancestor much closer to both of them than Qwen3.5 instruct is [I] |

## 4. Limits of the missing data

- **No data on Qwen3.5-35B-A3B-Base.** The distances base↔AgentWorld and base↔Qwen3.6, and the direction of each
  model's training delta, are unknown.
- Expert comparisons use 4 experts per layer (T0-c, V2) and Gaussian probes; no real activations.
- The comparisons against Qwen3.5 instruct cover only layer 39 in the band, and experts 0–3.
- Whether AgentWorld started from the published base bytes is a card claim.
- Qwen3.6's training origin is not stated by its card.

## 5. Assessment of the current formula

The current formula is W' = W_base + λ·(W_AW − W_Q36). Write each model as its ancestor plus its own training,
with A the abliteration edit and E the Q4 error in W_base:

```
W_AW  = W_P  + τ_AW          P   = AgentWorld's parent (declared: Qwen3.5-35B-A3B-Base)
W_Q36 = W_P' + τ_36          P'  = Qwen3.6's starting checkpoint (not declared)
W_base ≈ W_Q36 + A + E

Δ_current = W_AW − W_Q36 = τ_AW − τ_36 + (W_P − W_P')
W'        = W_base + λ·Δ_current = (1 − λ)·W_Q36 + λ·W_AW + A + E
```

- **Δ_current isolates AgentWorld's own training only if W_Q36 = W_P in these tensors**, i.e. if Qwen3.6 were
  AgentWorld's parent. It is not:
  - AgentWorld declares Qwen3.5-35B-A3B-Base;
  - Qwen3.6 is a separately pre- and post-trained model [C].
  - So Δ_current also carries **−τ_36**: Qwen3.6's own training in these experts, with a minus sign.
  - It also carries **W_P − W_P'**: any difference between the two starting checkpoints.
  - **The historical difference between the two lines is therefore transferred.**
  - Its size cannot be computed without the base's weights.
- **What the formula really does:** it interpolates linearly between Qwen3.6's and AgentWorld's experts, keeping
  the base's own edits (A + E).
  - At λ = 1 the band's experts become AgentWorld's experts plus A + E: an expert **replacement**, which removes
    Qwen3.6's training from those experts.
  - At λ = 0.5 it is the midpoint of the two models.
  - That is a meaningful experiment, a weight-space merge of two close models (cos 0.997–0.999). **But it is not
    "AgentWorld's delta"** as the frozen specification describes it.
- **Conclusion: the current formula is NOT validated as a transfer of AgentWorld's delta.** It is validated only as
  an interpolation between Qwen3.6 and AgentWorld, and even that only at weight level.

## 6. Recommended formula (proposal, not applied)

Two options, each fixed before any variant result. The owner chooses.

**Option F-A: AgentWorld's own training, from its declared parent (recommended if the goal is to add what
AgentWorld learned to the base).**

```
τ_AW = W_AW − W_Q35Base          Qwen/Qwen3.5-35B-A3B-Base, weights identical in every revision (pin 0f081307…)
W'   = W_base + λ · τ_AW          W_base: the Huihui Q4_K_M expert, dequantised (unchanged role)
```

Preconditions, to be measured before any build:
1. Base tensors: names and shapes equal to AgentWorld's text tensors.
2. **τ_36 = W_Q36 − W_Q35Base**, its size and its cosine with τ_AW in layers 30–39.
   - If Qwen3.6 also started from this base, the shared `dt_bias` and `A_log` values should equal the base's,
     which is a cheap check.
   - **Double counting:** if τ_AW and τ_36 are strongly aligned (shared CPT data or direction), adding τ_AW on top
     of Qwen3.6, which already holds τ_36, counts the common part twice.
   - Then either the component of τ_AW orthogonal to τ_36 is used (per matrix), or the λ grid is lowered,
     pre-registered.
3. **Size of τ_AW.**
   - AgentWorld's training includes CPT. τ_AW may be much larger than the 5–8 % Δ_current: the Qwen3.5 instruct
     comparison shows lineage distances of 20–39 % in this family [I].
   - The λ grid {0.5, 1.0} and the Q8_0 survival results (V2, measured on Δ_current) must be **re-derived for
     τ_AW**.

**Option F-B: keep the current formula and relabel it** as "interpolation towards AgentWorld's experts (λ = 1:
replacement)".
- The specification must then state that Qwen3.6's own training in the band is removed in proportion to λ.
- This is close to the original "transplant AgentWorld's experts" wording of Phase 4. It is not a pure delta.

**Recommendation:** no C8 or T1-a build until the check in §8 decides between F-A and F-B.
- C8 does not depend on the formula: it is pure re-quantisation. It is unaffected, but needs its own
  authorisation.

## 7. Impact on the frozen T1 specification (`t1a-spec-v1`)

The frozen files are not edited. Errata recorded here, for a future `t1a-spec-v2`:

| part of t1a-spec-v1 | status |
|---|---|
| §1 I0, §2 base identity, §3 hashes, §5 tensor mapping (indices, gate/up split, shards), §6 quantisation per layer, §8 disk and memory, §9 integrity | **unaffected**: they do not depend on the reference |
| §4 formula, as a description of "AgentWorld's delta" | **not validated** (§5 above). Erratum: the sentence "At λ = 1, W' is the base plus AgentWorld's whole fine-tuning change; it is not AgentWorld's expert" is **wrong**. With W_reference = Qwen3.6, at λ = 1 the band experts equal AgentWorld's experts plus the base's abliteration and quantisation edits |
| §7 C8 | unaffected (no delta) |
| §7 T1-a λ 0.5 / 1.0 | semantics depend on the F-A/F-B decision; under F-A the reference changes to Qwen3.5-35B-A3B-Base (byte ranges of a 14-shard vision-language checkpoint, needs its inspector JSON) and the λ grid is revisited |
| V2 retention | measured on Δ_current (5–8 %); valid for F-B, to be repeated for τ_AW under F-A |
| §10 risks | add: transfer of historical Qwen3.6↔AgentWorld differences (F-B), and double counting (F-A) |

Earlier documents carry the same assumption:
- PHASE4_TRANSPLANT_PROPOSAL §2.2 and §8.7 ("delta from the two official checkpoints");
- PHASE4_T0C2_T0B §3.
- They describe Δ_current correctly as a weight difference. Its reading as "AgentWorld's delta" is what this audit
  invalidates.

## 8. Verifications still needed (each needs authorisation)

| id | check | cost |
|---|---|---|
| L1 | inspector JSON of `Qwen/Qwen3.5-35B-A3B-Base@0f081307`: headers only, names, shapes and dtypes of the text tensors | a few MB of header reads, no weights |
| L2 | small tensors of the base (`dt_bias`, `A_log`, norms) against AgentWorld and Qwen3.6: do the identical values come from the base? | under 10 MB of byte-range reads |
| L3 | band experts of the base, the V2 sample of 40 experts: ‖τ_AW‖, ‖τ_36‖, cos(τ_AW, τ_36), ‖Δ_current‖ against τ_AW − τ_36 | about 0.25 GB of byte-range reads |
| L4 | if F-A: V2 repeated with τ_AW (Q8_0 survival, magnitude), and a new λ grid proposed | read-only, minutes |
| L5 | AgentWorld technical report (arXiv 2606.24597): does it name the exact starting checkpoint? | documentary |

Until L1–L3 are done, **the formula is not validated as an AgentWorld delta**, and T1-a should not be built under
the current wording.

Work stops here until a new explicit authorisation.
