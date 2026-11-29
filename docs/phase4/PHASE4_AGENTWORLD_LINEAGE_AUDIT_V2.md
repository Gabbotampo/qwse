# Phase 4 — AgentWorld lineage audit v2 (read-only, 2026-11-21)

**Question.** Is there one exact, verifiable checkpoint from which both the donor (Qwen-AgentWorld-35B-A3B) and the
Phase 4 target derive? Only such a checkpoint makes ΔW = W_donor − W_reference a coherent quantity to add to the
target with W' = W_base + λ·ΔW.

This report stands alone. It builds on PHASE4_AGENTWORLD_LINEAGE_AUDIT (2026-11-17) and
PHASE4_AGENTWORLD_BASE_INSPECTION_L1_L3 (2026-11-17, authorised partial reads). It adds:
- the target's documentary chain;
- L5: what the AgentWorld technical report says.

**What was used today:**
- repository documents;
- public text metadata (Hub API JSON, model cards, `config.json`);
- the arXiv abstract and HTML text.

Saved in `analysis/phase4/agentworld_lineage/hub_metadata_20261121/`.

**Not done today:**
- no weights, GGUF, tokenizer or dataset was downloaded or opened;
- no hash of a model file was computed;
- no inference.

The weight facts below come from the 2026-11-17 reports.

**Status labels:**
- **V**: verified, by data or exact metadata;
- **P**: partially verified;
- **C**: declared by a model card, stated not checked;
- **N**: not verified;
- **H**: hypothesis;
- **B**: blocked, needs forbidden reads.

## 1. Identities

| role | repository @ revision | artefact | status / source |
|---|---|---|---|
| target | `mradermacher/Huihui-Qwen3.6-35B-A3B-abliterated-i1-GGUF@860d616938187b0a7fb2dfcb24d07911b6364904` | `Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf`, LFS sha256 `17409d9bf3128e9d6b67404da70079d97b158047379dcb6560657759e04f34b5`, 21 166 759 072 bytes | **V** (Hub tree at that revision equals the recorded local identity in FROZEN_t1-spec-v1; file not opened) |
| donor | `Qwen/Qwen-AgentWorld-35B-A3B@60d2b0434a53d2e62a7c00a489586815d94ebffb` | 35 files, weights uploaded once (commit `a6a5fe52`, 2026-06-23) | **V** (local copy verified 35/35, audit 2026-11-17; API at this revision) |

## 2. Donor chain

| step | fact | status | source |
|---|---|---|---|
| D1 | the card declares `base_model: Qwen/Qwen3.5-35B-A3B-Base`, with no revision | C | `aw_README.md` @60d2b043, `aw_api.json` cardData |
| D2 | training: CPT → SFT → RL (GSPO) | C | card; arXiv 2606.24597 §3 |
| D3 | the Base repository holds one weight version across all revisions (14 shards, LFS hashes identical from `cbb34193` to `0f081307`) | V | audit 2026-11-17 §2, hub metadata |
| D4 | the technical report **does not name AgentWorld-35B-A3B's starting checkpoint**: no "-Base", no initialisation statement | V (by text search) | `arxiv_html.html` |
| D5 | the report uses **internal, unpublished Qwen checkpoints** elsewhere (`Qwen3.5-35B-A3B-SFT`: "internal Qwen checkpoints that have undergone continual pre-training and general-purpose supervised fine-tuning") and compares AgentWorld with "Qwen3.5-35B-A3B" as "the Qwen3.5 base checkpoints" | V (text) | `arxiv_html.html` |
| D6 | weights, sample of 40 band experts and all small tensors: AgentWorld is 26–28 % from the published Base, but 6.4–6.7 % from Qwen3.6. It shares with Qwen3.6, and not with the Base, bit-identical `dt_bias` in 9 layers and an F32→BF16 conversion of 60 tensors | V (sample) | L1–L3 §3–§5 |

**Discrepancy, reported rather than resolved:**
- The card declares the *published* Base (D1).
- The report names no start (D4) and shows that internal intermediates exist (D5).
- The weights (D6) are **not** compatible with "published Base + independent training" alone. They point to a
  post-Base state shared with Qwen3.6 that is not published (H, from L1–L3 §6).

## 3. Target chain

| step | fact | status | source |
|---|---|---|---|
| T1 | the GGUF repository declares `base_model: huihui-ai/Huihui-Qwen3.6-35B-A3B-abliterated`; the card says "weighted/imatrix quants of https://huggingface.co/huihui-ai/Huihui-Qwen3.6-35B-A3B-abliterated", **no source revision** | C | `mrad_README.md` @860d6169, `mrad_rev_api.json` |
| T2 | the GGUF repository was created on 2026-04-21 (29 commits, all that day) | V | `mrad_commits.json` |
| T3 | Huihui repository: 4 commits; weights uploaded **once** (`7bb481a7`, 2026-04-18), then only the README (`8f0ee727`). So every revision has the same weights, and the source is unique whichever revision was converted | V (metadata) | `huihui_commits.json`, `huihui_api.json` (26 shards, LFS hashes) |
| T4 | Huihui declares `base_model: Qwen/Qwen3.6-35B-A3B` with no revision; the method is abliteration ("remove-refusals-with-transformers"); **the tensors changed are not stated** | C | `huihui_README.md` |
| T5 | Qwen3.6-35B-A3B: one weight version across its revisions (pinned `345d467b117d1fd5eda9b879a5988de9ae5f47a7`), created 2026-04-15, before the Huihui upload | V (metadata) | audit 2026-11-17 §2; `q36_api.json` |
| T6 | **Qwen3.6-35B-A3B declares no parent**, and no Qwen3.6-35B-A3B-Base is published (author Qwen: only `Qwen3.6-35B-A3B` and `-FP8`) | V (absence in metadata) | `q36_api.json`, `qwen_search_36.json` |
| T7 | architecture `Qwen3_5MoeForConditionalGeneration` (`qwen3_5_moe`), 40 layers, the same as the Base and AgentWorld; 692 text tensors with equal names and shapes | V | `q36_config.json`; L1 |
| T8 | weights: the band experts of the Huihui Q4_K_M differ from Qwen3.6 by amounts consistent with quantisation error; the abliteration share cannot be separated | P | audit 2026-11-17 §3C (V1) |

**Target chain:** Qwen3.6-35B-A3B@345d467b (unique weights) → Huihui abliteration (unique weights, tensors
unstated) → mradermacher i1 Q4_K_M (`17409d9b…`).
- Every link is declared, and the uniqueness of the weights is verified from metadata.
- That the converter used exactly those Huihui bytes is a card statement (C). There is only one weight version to
  have used.

## 4. Common reference: levels

| level | donor vs target | status |
|---|---|---|
| 1 same family name | Qwen3.5 / Qwen3.6 35B-A3B | V |
| 2 same architecture | `qwen3_5_moe`, 40 layers, 256 experts | V |
| 3 same structural configuration | 692 text tensors, equal names and shapes. Dtype differs in 60 tensors between the Base (F32) and both derived models (BF16) | V |
| 4 same starting weights | **not established.** The declared parents differ: donor → Qwen3.5-Base; target → Qwen3.6, whose parent is undeclared. The weights show a shared ancestor that is not the published Base | N (H: an unpublished shared intermediate) |
| 5 same starting revision | **not identifiable** from any source | B (would need Qwen's internal checkpoints, which are not published) |

**There is no exact, verifiable common reference.**
- The only *published* checkpoint common to both declared chains is Qwen3.5-35B-A3B-Base. The donor declares it;
  the target's line does not.
- The weights show it is **not** the immediate shared state: both models are about 27 % from it and 6.5 % from
  each other.
- The shared state they do have is not published.

## 5. Technical judgement

1. **ΔW as "AgentWorld's training delta from a common reference" is NOT verifiable.**
   - The reference cannot be identified exactly.
   - Using the published Base (F-A) is not supported. As already measured (L1–L3 §6), about 95 % of that delta is
     the direction Qwen3.6 already contains, so it would be double counting.
   - By this audit's rule, the graft *as a delta transfer* is **not verifiable**.
2. **What remains well defined is F-B, the formula adopted on 2026-11-17 and recorded in t1a-spec-v2:**
   - ΔW = W_AW@60d2b043 − W_Q36@345d467b, two exact, published, single-version checkpoints.
   - Qwen3.6 is the **documented parent of the target** (T4, T5).
   - So W' = W_base + λΔW = (1 − λ)·W_Q36 + λ·W_AW + (abliteration + Q4 error): an **interpolation between
     Qwen3.6's and AgentWorld's experts on top of the target's own edits**.
   - Its terms are exact. Its meaning is a weight-space interpolation, **not** a lineage-coherent transfer of what
     AgentWorld learned.
   - L1–L3 measured that about 95 % of ‖ΔW‖² is orthogonal to Qwen3.6's own direction from the Base (sample of 40
     experts).
3. **Incompatible? No evidence of incompatibility.** Structure is identical, and a common ancestor exists by weight
   evidence. **Lineage-exact? No.** **Uncertain:** whether the interpolation transfers agentic ability is a
   functional question. Lineage cannot answer it; only an authorised build and DEV evaluation can.
4. **Abliteration (T4, T8).** Which tensors Huihui changed is undocumented. If they overlap the band experts,
   W_base − W_Q36 in the band includes them. F-B keeps them by construction; they are not separable from the Q4
   error with the data at hand.

**Overall: lineage uncertain.**
- The exact common reference is unidentifiable.
- The delta is not verifiable as AgentWorld's own delta.
- F-B is well defined as an interpolation.
- No change to the frozen T1 specification is proposed. t1a-spec-v2 already describes F-B as an interpolation.

## 6. Missing information (for the owner)

| need | how it could be obtained | status |
|---|---|---|
| AgentWorld-35B-A3B's exact starting checkpoint | a statement from Qwen (issue or contact); not in the card or the report | B |
| Qwen3.6-35B-A3B's starting checkpoint | the same; not published | B |
| which tensors the Huihui abliteration changed | the abliteration script and parameters, or a comparison Huihui-BF16 vs Qwen3.6 restricted to metadata/tensor reads (**needs authorisation**: reads of weights) | N |
| band coverage beyond 40 experts | further partial reads like L3 (**needs authorisation**) | N |

## 7. Files

Metadata saved today, sha256 in `analysis/phase4/agentworld_lineage/hub_metadata_20261121/SHA256SUMS`:
- `huihui_api.json`, `huihui_commits.json`, `huihui_README.md`;
- `mrad_rev_api.json`, `mrad_commits.json`, `mrad_README.md`;
- `q36_api.json`, `q36_config.json`, `qwen_search_36.json`;
- `aw_api.json`, `aw_README.md`;
- `arxiv_abs.html`, `arxiv_html.html`.

These are text pages only (about 1.9 MB in total).
