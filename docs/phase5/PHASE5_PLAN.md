# Phase 5 — speed recovery of E18 by expert pruning, and publication (plan, 2026-11-30)

**Owner's decision (2026-11-30):** do items 1 (REAP on E18) and 2 (publish E18) of the Phase 5 options. This plan
fixes the method and the acceptance rows before any variant is built. It changes no frozen Phase 4 document, suite or
hash. Still forbidden: any training (fine-tuning, LoRA, gradient descent, RL).

Labels: [V] measured in this project; [E] estimate; [I] inference.

## 0. Starting point

E18 = SWE-abl λ 0.5 = `qwen3.6-QWSE-E18-logicsswe-35b-a3b` (`docs/phase4/PHASE4_T1A_RESULTS.md` §8–19) [V]:

| row | E18 | base |
|---|---:|---:|
| agent-dev-24 | 15/24 | 11/24 |
| agent-v1 (held-out) | 18/24 | 18/24 |
| code-hard | 11/24 | 11/24 |
| false refusals (refusal-dev) | 1/20 | 0/20 |
| decode at 32k (Janas, rr1 command, boost off) | 5.3 tok/s | 6.1 tok/s |
| prefill at 32k | 30.9 tok/s | 32.7 tok/s |
| expert-cache hit | 84.9 % | 85.8 % |

The failed row is speed. On this laptop the 35B runs on Janas with a 6.1 GiB expert cache and the other experts read
from the SSD, so decode is bound by expert-cache misses [V: hit rate and decode move together across the SWE
family]. Fewer experts per layer means more of them fit the cache [I].

## 1. Part A — REAP on E18

### 1.1 Method

1. **Rebuild the E18 GGUF** (only the JNS is kept): `swe_abl_build.py models/phase5/e18 --lam 0.5` from the
   Logics-SWE i1-Q4_K_M GGUF (mradermacher @5779ad17, sha `ae1a7273…`, re-downloaded, header patched as in Phase 4)
   and the donor's BF16 residual writers by byte range. **Acceptance:** output sha256 equals the Phase 4 GGUF
   `c0314ff24f33a8a12f281e7cf54805744bba81fa6617fe0cd2fb25d378534bd6`, and its JNS equals `1d9626ca…`. Any difference
   stops Part A.
2. **Routing capture on E18 itself** (`qwse_p4.moe_capture`, the patched `llama-qwse-moe`, `MemoryMax=6G`,
   `MemorySwapMax=0`, `-dev none`, `--no-repack`). Corpora: `calib-v1` (code Python/C/C++/Rust/TS/bash/multi-file,
   it, en, zh, tool-call transcripts), none of them DEV or held-out data. Correction made before any capture:
   calib-v1 has no reasoning corpus, so the protected set is it, en, zh, code, tools.
   Second correction, also before any capture (2026-11-30): the patched llama.cpp refuses E18's header (block_count
   40 against a 41-entry `recurrent_layers` array), so the capture runs with the donor's original header values
   (block_count 41, nextn 1; the GGUF has no MTP tensors, and that layer is not evaluated), restored right after, with
   E18's sha checked again (`analysis/phase5/gguf_header.py`). No tensor is touched.
   Script: `analysis/phase5/reap_e18.py`. Indices from Phase 4 or from the base are not
   reused: the router of E18 differs.
3. **Selection** (`qwse_p4.reap`): REAP saliency (gate × output norm) × frequency, max over corpora; protected
   corpora it, en, zh, code, tools pin their top experts (`protect_top` 16 per layer). Uniform per layer.
4. **Two ratios only**, fixed now: **r = 0.125** (keep 224 of 256) and **r = 0.25** (keep 192). Router rows of
   removed experts are dropped with them (`qwse_p4.gguf_prune`, lossless slice, verified at levels M and
   F-structural in Phase 4); the router then picks the top 8 among the remaining experts.
5. **Before any eval**, level-M check on 64 probe inputs per layer: slicing an expert out equals masking its router
   logit with −∞ (max abs diff ≤ 1e-6 on the routing weights).
6. `gguf2jns`, `jns_check --verify`.

### 1.2 Acceptance rows (fixed before any variant)

Run in this order on each variant; a variant that fails a row stops there.

| # | row | suite / tool | minimum |
|---|---|---|---|
| R1 | speed | janas-bench 30720, rr1 command, boost off, point "thr" | decode ≥ 6.1 tok/s (base); prefill ≥ 30.9 |
| R2 | false refusals | refusal-dev | ≤ 1/20 (E18) |
| R3 | agentic DEV | agent-dev-24, 2 seeds | ≥ 14/24 (the +25 % minimum) |
| R4 | coding | code-hard-v1 | ≥ 10/24 (one item of noise below E18's 11) |
| R5 | Chinese | zh-dev | ≥ E18 − 1 item |
| R6 | languages | it/en/zh answer-language probes | 10/10, as the base |

- **Choice:** among the variants that pass R1–R6, the one with the larger r. If none passes R1, Part A ends with a
  negative result and E18 stays the finalist.
- **Held-out, once, on the chosen variant only:** agent-v1 2 seeds ≥ 18/24 (no regression).

### 1.3 Costs [E]

| step | time |
|---|---|
| downloads: donor GGUF 21 GB + BF16 byte ranges ~22 GB | ~1.5 h at the 5 GHz Wi-Fi rate |
| E18 rebuild + check | ~1.5 h |
| capture | ~2 h |
| prune + convert, per ratio | ~0.5 h |
| R1–R6 per variant | ~10–14 h (speed ~6 h) |
| held-out | ~3 h |

Total about 2.5–3 days of machine time, unattended. Disk: the donor GGUF and the E18 GGUF go to QWSE_DATA; only JNS
files stay on /home, and the GGUFs move to the T7 at the end (owner's storage policy of 2026-11-30).

## 2. Part B — language-aware expert removal (added by the owner, 2026-11-30)

- **What:** remove experts used mainly by languages the owner does not need, on top of the Part A finalist (the
  chosen pruned variant, or E18 if none passes). Method, languages and selection rule from
  `docs/phase4/PHASE4_LANGUAGE_REAP_EXTENSION.md` §3–6: protected it, en, zh (and code, tools); candidates ja, ko,
  ar, he, hi, th; controls de, fr, es, pt (never removed).
- **Before any capture:** a separate plan `docs/phase5/PHASE5_PARTB_PLAN.md` fixes the corpora (`calib-lang-v1`,
  `lang-dev-v1`, built and frozen with sha256 before use), the per-layer cap, the random control and the acceptance
  rows (at least the Part A rows R1–R6 against the Part A finalist). Nothing of Part B runs before that plan is frozen.
- **Order:** after Part A ends, so that Part A's measurements are not disturbed.

## 3. Part C — publication package of E18 (and of the pruned finalist, if any), released at the end of the project

- **What:** the GGUF (llama.cpp, Ollama, Unsloth) and the JNS (Janas), with `MANIFEST.json` (formula, inputs with
  revisions and sha256, builder sha256), the model card, and the measured rows including the refusal numbers
  (refuses 4/20 disallowed requests fully and 8 partly; 1/20 benign refused). Name without "uncensored" (owner,
  2026-11-29).
- **Licence:** Apache-2.0 (Qwen3.6, Logics-SWE and huihui's abliteration are Apache-2.0) [V from the model cards; to
  re-check at upload].
- **Where and when (owner's decision, 2026-11-30):** nothing is published now. The package (GGUF, JNS, manifest,
  card) is prepared locally during Phase 5. Owner, 2026-11-30: everything (models, paper, repository) is released
  together at the end of the last phase.
  Until then no Hugging Face upload of E18 or of a pruned variant.
- GitHub: paper Phase 5 section, results, the plan and its outcome, via the usual export.

## 3b. Part D — runtime speed and repair (owner delegated the earlier unexecuted ideas, 2026-11-30)

Review of the ideas never run in earlier phases (`docs/phase5/research/`, Phase 4 proposals). Decisions:

- **Conversation drafts (n-gram):** already on. Janas copies drafts from the conversation when a model has no
  prediction block; the base and E18 speed rows were both measured that way ("drafts from the conversation" in both
  janas-bench headers) [V], so the 6.1 vs 5.3 comparison is fair. Nothing to add.
- **D1, MTP drafting for E18.** Logics-SWE carries no `mtp.*` tensors (0 of 31 666 in its index) [V], so E18 has no
  prediction block. Janas accepts a separate block (`--mtp FILE`, built by `hf2jns_mtp` from safetensors). Qwen3.6's
  own block (19 `mtp.*` tensors in shards 25–26 of `Qwen/Qwen3.6-35B-A3B` @ `345d467b`, Apache-2.0, ≤ 2.5 GB) is
  borrowed for E18: it was trained on the base's hidden states, so fewer of its guesses may be accepted, but the text
  is the model's own either way (verified drafting). Measured with the R1 command plus `--mtp`, against the base with
  the same block, on E18 and on the Part A finalist. **Download needs the owner's yes** (file, source and size above).
  Speed only; no quality row changes because the output tokens are identical.
- **D2, HARC router recalibration (arXiv 2606.03391), conditional.** Only if a pruned variant passes R1 and fails a
  quality row (R2–R6). It needs the router inputs, which `llama-qwse-moe` does not record today; a feasibility check
  comes first. The failed rows are then re-run once on the recalibrated variant; held-out stays once.
- **Phase 6 (owner, 2026-11-30; not in Phase 5):** per-layer mixed precision of the experts with a code/agent imatrix
  (needs the donor's full BF16, about 70 GB); RegMean / null-space-protected merging (activation capture);
  the τ_AW⊥ AgentWorld component; MPOA norm-preserving repair edits.

## 4. What is not in Phase 5

- No new donors, no coding-target work, no change to the abliteration strength.
- No language removal beyond what REAP's protected-corpus rule implies: experts are removed by low saliency, not by
  language in Part A. Language-targeted removal is Part B (owner, 2026-11-30), below.
