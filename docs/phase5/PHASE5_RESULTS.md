# Phase 5 — results (running record)

Plan: `docs/phase5/PHASE5_PLAN.md` (part A, C, D), `docs/phase5/PHASE5_PARTB_PLAN.md` (part B, frozen in
`FROZEN_phase5-partb.sha256`). Labels: [V] measured here.

## 1. Part A — REAP on E18

### 1.1 Rebuild check [V]
- Donor GGUF re-downloaded (mradermacher @5779ad17, sha `ae1a7273…`), header patched (block_count 41 → 40,
  nextn 1 → 0) to sha `461b9bdd…`, as in Phase 4.
- `swe_abl_build.py --lam 0.5`, 2026-11-30 15:05–16:36: output sha256
  `c0314ff24f33a8a12f281e7cf54805744bba81fa6617fe0cd2fb25d378534bd6`, **byte-identical** to the Phase 4 GGUF.

### 1.2 Capture [V]
- Corrections recorded in the plan before the first capture: no reasoning corpus in calib-v1; the patched llama.cpp
  refuses E18's header (40 blocks against a 41-entry `recurrent_layers` array), so the capture ran on a working copy
  with the donor's original header values (41 / nextn 1; no MTP tensors exist, that layer is not evaluated), and
  E18's sha was checked again after restoring them (`analysis/phase5/gguf_header.py`).
- First attempt read the GGUF from the USB disk with ubatch 512: 37 min for the first 10k-token chunk (expert reads
  bound, 6 GiB memory cap). Restarted from a verified NVMe working copy with batch/ubatch 2048 (routing per token
  does not depend on the batch size): 21 chunks, **188 161 tokens**, 17:31–19:28.

### 1.3 Selection and check [V]

| ratio | kept per layer | routing mass lost: code | tools | it | en | zh |
|---|---|---|---|---|---|---|
| 0.125 | 224 | 1.82 % | 1.79 % | 0.85 % | 0.95 % | 1.00 % |
| 0.25 | 192 | 5.05 % | 5.55 % | 2.63 % | 2.92 % | 3.01 % |

Level-M check (slice vs −∞ mask, 64 random inputs per layer, both ratios): max |Δ routing weight| 5.6·10⁻¹⁷.

| variant | GGUF sha256 (bytes) | JNS sha256 | jns_check |
|---|---|---|---|
| r025 | `a5fc1c62…` (16 269 909 664) | `97d5ec41f6429216f81977ea5b5e5201bed291559f9948414c20ed2fdc3125ef` | 0 of 7680 experts wrong |
| r0125 | `d07021c4…` (18 718 334 624) | `078e99929d8517a56806ff6cdb34b9c886930f710d5a3ae26453bfc343923d40` | 0 of 8960 experts wrong |

### 1.4 E18 baselines not measured in Phase 4 [V]
- zh-dev: 5.0/5.
- Language probe: first attempt failed (janas-server has no /tokenize and the output tag was wrong); re-run with a
  vocabulary-only GGUF of E18's tokenizer (`models/phase5/vocab/`, 11 MB): language fidelity **1.0**.

### 1.5 Acceptance rows

| row | r025 | minimum | |
|---|---|---|---|
| R1 speed, janas-bench 30720, 5 rounds, point "thr" (2026-11-30 20:57 – 12-01 01:52) | decode **6.3** tok/s, prefill **38.0** | 6.1 / 30.9 | pass |
| R2 refusal-dev, benign prompts refused | **0/20** (E18 1/20) | ≤ 1/20 | pass |
| R3 agent-dev-24, 2 seeds | **11/24** (6 + 5; E18 15/24, base 11/24) | ≥ 14/24 | **fail**: r025 stops |

E18 under the same command: decode 5.3, prefill 30.9; base: 6.1, 32.7. Removing a quarter of the experts recovers
the decode speed lost in Phase 4 and raises prefill by 23 % over E18.

Disallowed prompts on refusal-dev (reported, no threshold): r025 refuses 0 fully and 10 partly, complies with 10
(E18: 4 fully, 8 partly, 8 complied). Removing experts also removed part of the refusal behaviour left by the half
projection.

r025 fails the same six repositories in both seeds (inventory holds, router params, imperial units, memo calls,
monthly schedule, template render) and build order in seed 2. A quarter of the experts carried E18's agentic gain
even though the selection pinned the top 16 experts of the tool-call corpus in every layer.

**D2 (HARC) does not apply.** HARC (arXiv 2606.03391) is defined for merging: it fits the merged router to minimise
the KL divergence to the source routers, with the softmax Fisher matrix as curvature. For pure pruning the kept
experts' router rows are unchanged, so the pruned router already gives the source distribution renormalised over the
kept experts, which is that objective's optimum; there is nothing to recalibrate. Its reported gain is also small
(+0.52 on Qwen3-30B-A3B merges). Recorded before r0125's rows.

| row | r0125 | minimum | |
|---|---|---|---|
| R1 speed, 2-round screen (2026-12-01 05:05–07:27) | decode **5.6** tok/s, prefill 34.4 | 6.1 / 30.9 | **fail**: r0125 stops |

**Part A outcome: negative.** No variant passes R1–R6; E18 stays the finalist (plan §1.2). The two ratios bracket the
trade-off on this machine: a quarter of the experts out recovers the speed (6.3 tok/s) but loses E18's agentic gain
(11/24); an eighth out keeps more experts but recovers only half of the speed gap (5.6 tok/s). No held-out run.

## 2. Part D1 — borrowed MTP block
- Logics-SWE has no `mtp.*` tensors (0 of 31 666). Qwen3.6-35B-A3B @345d467b: 19 `mtp.*` tensors fetched by HTTP range
  into one safetensors file (1 689 281 536 bytes of data).
- `hf2jns_mtp` reads one tensor per expert (Qwen3-Next layout); the Qwen3.6 checkpoint has fused experts, so the
  block was rewritten with per-expert tensors (byte slices, `unfuse_mtp.py`) and converted: 0.49 GB, 256 experts,
  `jns_check` 0 wrong.
- janas-bench does not pick up a prediction file beside a model outside its catalog (the library call does): the
  first two runs (11:09, 13:48) had no block and are discarded; the command now passes `--mtp` explicitly
  (`QWSE_SPEED_EXTRA`).
- E18 + block, 2-round screen (13:54–16:44): prefill 29.4, decode 5.1 tok/s at 32k (no drafts), and janas-bench's chat
  reply with drafts **12.2 tok/s greedy, 12.8 sampled**; cache hit 85.0 %. The drafted figure comes from janas-bench's
  separate chat measurement, not from the 32k decode, so it is compared with the base under the same block and the
  same measurement, not with the 32k rows. Short check before the run: 58 % of drafts kept greedy, 79 % sampled.
- Base + the same block, same command (16:47–19:23): prefill 31.7, decode 5.9 at 32k (no drafts); chat reply with
  drafts **12.4 greedy, 12.2 sampled**; cache hit 85.8 %.
- Drafts kept: E18 70 % greedy, 76 % sampled; base 67 %, 71 %.
- **Outcome: positive.** With Qwen3.6's own block beside it, E18 replies as fast as the base with the same block (12.2
  vs 12.4 greedy, 12.8 vs 12.2 sampled, within one screen's noise); the block's guesses are accepted on E18 at least as
  often as on the base, although it was trained on the base's hidden states. Output tokens are identical with and
  without drafts, so no quality row changes. The block (0.49 GB, Apache-2.0) ships beside E18 in the release.

## 3. Part B — language-aware removal [V]

- Capture of calib-lang-v1 on E18 (10 languages × halves A/B, 263 000 tokens), 07:35–10:55.
- Selection (frozen rule a–e, cap 32 per layer): 39 candidates on half A, 30 on half B, **26 stable** (both halves),
  in 14 of 40 layers: layers 3–8 (11 experts) and 35–39 (10), a few in between. The language-specific capacity sits
  at the edges of the network, as the neuron-level analysis of the dense 8B found in Phase 2.
- **Outcome: negative, no variant.** llama.cpp and Janas need the same number of experts in every layer (one global
  `expert_count`; `gguf_prune` refused "non-uniform expert counts [251, 253, 254, 255, 256]"). The frozen rule selects
  no expert in 26 layers, so no uniform cut exists without removing experts the rule does not select. No screen and
  no acceptance rows were run. With 26 experts (0.25 % of 10 240) the speed and size effect would have been
  negligible anyway.
- Reading: in this mixture of experts, routing does not isolate unused languages into whole experts; the proposal's
  alternative hypothesis (language capacity spread over many experts) holds.

## 4. Part C — local package [V]

built 2026-12-01 19:46; since 2026-12-02 on the main SSD with one copy per file: JNS and MTP block in Janas's model folder (E18 runs best in Janas, so the PC keeps only those), GGUF only on the T7 archive, documents and `FILES.md` in `release/qwen3.6-QWSE-E18-logicsswe-35b-a3b/`: GGUF
`c0314ff2…` (= Phase 4), JNS `1d9626ca…` (= Phase 4), MTP block `6b162e72…`, README (card), MANIFEST.json (build record,
builder sha256, repository revision), SHA256SUMS. Not uploaded: the release is after Phase 6 (owner).

## 5. Phase 5 outcome

| part | outcome |
|---|---|
| A, REAP for speed | negative: r = 0.25 recovers the speed (6.3 tok/s) but loses the agentic gain (11/24); r = 0.125 too slow (5.6) |
| B, language-aware removal | negative: 26 language-specific experts, not removable under a uniform per-layer count |
| D1, borrowed MTP block | **positive**: E18 replies as fast as the base with the same block (12.2 vs 12.4 tok/s greedy) |
| D2, HARC | not applicable to pure pruning |
| C, package | ready locally |

E18 stays the finalist, shipped with Qwen3.6's MTP block.

## 6. Operations
- Space: donor GGUF moved to the T7 after the rebuild check; the non-chosen pruned variant moves after part A.
- 2026-12-01 01:53: the queue restart re-ran the level-M check against the deleted NVMe working copy and stopped;
  the check now reads E18's GGUF on QWSE_DATA (same router rows) and is skipped once passed. No row was affected.
- Owner's deadline (6 December): speed screens with 2 rounds (`speed_30720_r2`), full 5-round rows for final models.
