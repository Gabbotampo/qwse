# QWSE — Phase 1 technical report (2026-11-07)

*English translation of `PHASE1_REPORT.md` (2026-12-03). The Italian original is the reference.*

Legend: **[V]** verified directly · **[I]** hypothesis or estimate · **[P]** open problem.
**No weight was modified.** The originals have the same sha256 before and after the phase.

## 1. Starting model
- [V] Ollama `qwen3-8b-uncensored-32k:latest`. Blob
  `/home/ollama-models/blobs/sha256-6da140c19a3625dc4e98e57a2d87cab5b5613854402f1f389def4540037541ab`.
  GGUF v3, 5 027 779 392 bytes; the blob's name is its sha256.
  - Added 2026-12-03: it is the Ollama registry model `huihui_ai/qwen3-abliterated:8b-v2`. Same blob, same size, same
    template; see `docs/REPRODUCIBILITY.md` §4.
- [V] Metadata: `Huihui Qwen3 8B Abliterated v2`.
  - Q4_K_M (file_type 15), 4.90 bits per weight. Q4_K for q, k, o, gate, up and the embedding; Q6_K for the output
    and for v/down in 18 layers; F32 for the norms.
  - Standard qwen3 architecture: 36 layers, d 4096, FFN 12288, GQA 32/8, QK-norm, RoPE 1e6, ctx 40960, vocabulary
    151 936, untied embeddings, 8.19 billion parameters.
- [V] Runtime: Ollama 0.40.14's llama-server (llama.cpp `39febd2ad`), Vulkan backend on the iGPU, ctx 32768,
  KV q8_0, flash attention, automatic fit of 32–33/37 layers.
  The Modelfile has the system prompt "code in English, text in Italian", thinking on by default, temperature 0.6,
  top-k 20, top-p 0.95.
- [V] **What the abliteration changed.** One residual direction r was projected out of all 72 matrices that write
  to the residual stream (`attn_output` and `ffn_down` × 36).
  - Residual projection ratio 0.02–0.08, at the level of the quantisation noise.
  - Reader matrices, the embedding and lm_head ≈ 1.0 (untouched).
  - |cos| between the directions of the 36 layers: 0.998.
  - No layer, head or neuron was removed.
  - [I] Probably done in high precision before quantisation.
  - [I] Small non-structural changes cannot be ruled out without the base model, which cannot be downloaded in
    this exact form.

## 2. Safe copy
- [V] `models/original/qwen3-8b-uncensored-Q4_K_M.gguf`, read-only (444), plus the Ollama metadata.
- [V] `models/working/qwen3-8b-uncensored-Q4_K_M.gguf`, the working copy. `models/experimental/` empty.
- [V] ext4 has no reflink, so the copies are full copies. Their independence is shown by distinct inodes, link
  count 1 and different physical extents.
- [V] Identical sha256 for the blob, the original and the working copy, right after the copy
  (`logs/sha256_copy_verification.txt`) and at the end of the phase (`logs/sha256_final_check.txt`).
  The blob's `stat` is unchanged.

## 3. Hardware (details in `analysis/hardware/HARDWARE.md`)
- [V] Ryzen 7 4800H (Zen 2, 8C/16T, AVX2, no AVX-512); iGPU Vega gfx90c (Vulkan RADV, 7.5 GiB shared GTT);
  15 GiB of RAM; zram 7.5 GiB + a 4 GiB swap file; NVMe SN530, ext4, 115 GB free; Arch with kernel 7.2.14.
- [V] Generation is bound by memory bandwidth: about 4.67 GB are read per token.
  [I] With DDR4-3200 the theoretical ceiling is about 11 tok/s.
- [V] Environment trap: the Claude app's Nix `LD_LIBRARY_PATH` breaks pip. `scripts/env.sh` works around it without
  touching the system.

## 4. Baseline (`results/baseline/`)

| measure | value |
|---|---|
| tok/s, reference configuration (`ngl=99`, ctx 32k) | **6.51** (short prompt) / **6.01** (1692-token prompt) |
| tok/s, Ollama as installed | 5.82 / 5.05 |
| prompt processing | 39–58 tok/s (iGPU), about 20 (CPU) |
| load time | 5.6–6.1 s (llama-server), 9.4 s (Ollama) |
| process memory | RSS 0.15 GiB + GTT 7.31 GiB (CPU only: RSS 8.3 GiB) |
| coding-v1, executable tasks | **9/16 (56 %)** |
| coding-v1, rubrics (logs, repository, documentation, tests) | 5/5 (at the ceiling) |
| correct reply language | 10/10 languages |

- [V] **The 27 tok/s mentioned at the start do not reproduce.** [I] They probably referred to another model (the
  30B-A3B MoE) or to prompt processing.
- [V] Variation between sessions about ±10 %: compare variants alternately in the same session.
- [V] All 7 executable failures were checked by hand and are real model errors: malloc without +1, an invalidated
  iterator, Rust with unsafe pointers, `gzip -c` discarding the output, a negative sign mishandled in C, extensions
  not lower-cased in bash, an array instead of a string in TS.
- [V] The gain of full offload (+12–21 %) is **runtime only** and must not be attributed to the weights.

## 5. Architecture and tensors (`analysis/architecture/MODEL_ANALYSIS.md`)
- [V] Bytes by role: FFN 65.5 %, attention 17.3 %, output 10.2 % (read in full at every token), embedding 7.0 %
  (lookup only).
- [V] FFN neurons that are almost zero in the weights: 20 656 (4.7 %), concentrated in layers 1–4. In layer 2,
  60 % of the neurons have a norm below 10 % of the global median. `ffn_down` of layers 1–3 has 18 % exact zeros.
  [I] This is a property of the base Qwen3; the few large neurons of those layers must be kept.
- [V] No attention head is "switched off" in the weights (minimum 0.69× the layer mean).
- [V] The numpy reference forward pass matches llama-server: top-1 24/24, mean probability difference 0.0012. It is
  ready to measure NLL and activations.

## 6. Languages (`analysis/languages/LANGUAGE_ANALYSIS.md`)
- [V] Vocabulary:
  - Latin ASCII 58 %, Han 17 % (a contiguous block, ids about 95–121k), Hangul 2.4 %, Kana 1.2 %;
  - Hangul and Kana sit in the tail (ids > 121k);
  - Italian has no block of its own: it shares the Latin tokens with English and code.
- [V] Fertility relative to English: zh 1.10 (very efficient), it 1.52, ja 1.68, ko 1.72.
- [V] The model replies correctly in ja and ko: reducing these languages needs an active intervention.
- [I] Hypotheses H-L1…H-L5:
  - a shared conceptual space in the middle layers;
  - language-specific neurons at the edges of the network;
  - ja/ko are separable;
  - Chinese is more entangled;
  - the vocabulary is the cleanest lever.

  Tests were designed with local parallel corpora (gettext catalogues it/zh/ja/ko, man pages).
- [I] Removing languages gains **little** (a few per cent of bandwidth). The large gains come from pruning the shared
  blocks, guided by coding.

## 7. Techniques (`analysis/hypotheses/TECHNIQUES.md`)
- [V] Decisive constraint: only the Q4_K_M exists. K-quant blocks run along the input dimension, so:
  - removing or zeroing **rows** and **layers** is byte-exact;
  - touching columns or values needs a re-quantisation.
- Ranking: layer pruning and structured FFN pruning (high), KV groups and vocabulary (medium), unstructured pruning
  and SVD/SliceGPT (low or none in the llama.cpp runtime).

## 8. Next experiments, in order (`docs/EXPERIMENT_PLAN.md`)
1. E0 Infrastructure: NLL corpora, a byte-exact GGUF writer with a round-trip test, a check of per-layer
   n_ff/n_head in the runtime.
2. E2 Per-layer sensitivity map (measurement only).
3. E4 FFN activation statistics by domain and language (LAPE).
4. E5b Removal of the almost-zero neurons of layers 1–4 (the first real experiment, about +3 % tok/s).
5. E3 Byte-exact layer pruning (1, 2, 4, 6 layers).
6. E5 Ablation of per-language neurons in the numpy forward pass (ja/ko, then zh).
7. E6 Structured FFN pruning guided by coding calibration (−5 → −30 %).
8. E7 Vocabulary reduction; E8 KV groups; E9 directional orthogonalisation; E10 mixed quantisation (separate axis).

## 9. Extra: 3D visualisation (`tools/viz/`)
- [V] A WebGL page with the real structure of the weights and a pulse for each generated token. The network is
  drawn in its true shape; the pulse is symbolic.
- [V] Polling `/slots` at 4 Hz: −2.5 % tok/s in a single A/B comparison. The default is now 2 Hz, and there is no
  polling when the page itself does the streaming.
- [P] The rendering overhead is not measured yet, because the browser panel was hidden during the test.

## 10. Main problems to solve
1. [P] **Double quantisation**: every change of values starts from Q4_K_M. Prefer byte-exact operations and always
   measure the control "re-quantisation without changes".
2. [P] **Sensitivity of the evaluation**: 16 executable tasks and 1 sample give a standard error of about ±12 points.
   Teacher-forced NLL is needed (tool ready, corpora to prepare), and a larger v2 suite: long context, real
   repositories, thinking.
3. [P] Does the runtime accept shapes that differ per layer? To be checked before structured pruning.
4. [V] **Solved after the report**: llama.cpp is built in `tools/llama.cpp` at the same commit as Ollama, with
   bit-identical outputs. Perplexity (about 65 tok/s) and imatrix (per-neuron activations) are available. Smoke
   test: the almost-zero neurons of layers 1–4 carry about 10⁻⁵ of the FFN energy.
5. [P] Is closed-form reconstruction (SparseGPT/OBS) allowed under the "no gradient descent" constraint? The user's
   decision is needed.
6. [P] The numpy forward pass is slow (about 4 s per token on short sequences). Calibration must use long batches,
   and the embedding must be vectorised.

## 11. Closing Phase 1 (2026-11-09)
The complete checklist, requirement by requirement, is in `docs/PHASE1_CHECKLIST.md` (English: `PHASE1_CHECKLIST.en.md`).
Gaps closed after the first report:
- **extended baseline**:
  - the coding-v2 suite (32 executable tasks, 6 of them multi-file repositories), original greedy 20/32;
  - KLD/NLL on 14 corpora + held-out;
  - thinking mode at 8192 tokens (results in section 12);
- **languages**: per-language activations (E4), selective ja/ko zeroing (E5) verified out of sample, the role of the
  embeddings (§2d of LANGUAGE_ANALYSIS);
- **tools**: llama.cpp at the same commit as Ollama (bit-identical), a byte-exact GGUF writer, a multi-file harness
  with a memory cap for the generated tests.

Problems still open, moved to Phase 2:
- the numpy forward pass stays slow (it is only needed for hooks that imatrix does not cover);
- is closed-form reconstruction (SparseGPT/OBS) allowed? The user's decision;
- the patch for non-uniform FFNs is not in official llama.cpp, so the pruned variants do not run in Ollama.

## 12. Complete baseline of the original model (closed 2026-11-09 21:52)

| measure | value | conditions |
|---|---|---|
| generation speed | 7.4–7.5 tok/s (short prompt), 6.6 (1692-token prompt) | llama-server, ngl 99, ctx 32k, KV q8_0, idle PC |
| prompt processing | 44–60 tok/s | as above |
| load time | 6.1–7.1 s | as above |
| memory | GTT 7.3–7.5 GiB + RSS 0.15–2.2 GiB (grows with long contexts) | |
| coding-v1, greedy | 9/16 executable, 5/5 rubrics | temperature 0, thinking off |
| coding-v1, sampled | 43/80 (53.8 %) | temperature 0.6, seeds 1–5, thinking off |
| **coding-v1, thinking** | **31/48 (64.6 %)**, 4/48 truncated, 70 % accuracy on complete answers | temperature 0.6, seeds 1–3, 8192 tokens; mean 3334 tokens (p90 6928) |
| coding-v2, greedy | 20/32 executable, rubrics 1.00, repositories 4/6 | temperature 0 |
| coding-v2, sampled | 51/96 (53 %), repositories 9/18 | temperature 0.6, seeds 1–3 |
| languages | reply-language fidelity 10/10; fertility it 1.52× en | `results/baseline/lang_*` |
| NLL/KLD | PPL on the 14 nll-v1 corpora + 3 held-out; base logits saved | `results/baseline/nll_*` |

- **Thinking mode improves coding by about 11 points** (64.6 % against 53.8 %), at a cost of about 3300 tokens per
  answer, i.e. about 8 minutes at 7 tok/s. The task `c_impl_parse_long` is never solved, even with 8192 tokens: the
  model reasons about the overflow without converging.
- Tasks never solved in any mode: `c_impl_parse_long`, `ts_impl_parse_query`, `sh_terminal_find_gzip`,
  `bash_impl_count_ext` (0/3 even with thinking). They are the starting limits.
- This table is the **fixed reference** for every Phase 2 variant.

**Phase 1 is complete**: every item of `docs/PHASE1_CHECKLIST.md` is ✅.
