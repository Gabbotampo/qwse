# Plan of the next experiments (Phase 1, for Phase 2)

*English translation of `EXPERIMENT_PLAN.md` (2026-12-03). The Italian original is the reference. The outcomes are in
`PHASE2_STATUS.md` / `PHASE2_STATUS.en.md` and in the paper.*

Ordered by **feasibility × expected benefit**. Every experiment:
- produces a GGUF in `models/experimental/<id>/` with a `MANIFEST.json`, which holds: the tensors touched, the method,
  the source hash and the result hash;
- is measured with `scripts/run_baseline.sh <gguf> <id>` and compared with `results/baseline/`.

Nothing in `models/original/` or `models/working/` is ever overwritten.

## E0 — Measurement infrastructure (prerequisite, no risk) — STATE: completed 2026-11-07
Results:
- `nll-v1` corpora frozen (14 corpora, `benchmarks/corpora/nll-v1/manifest.json`);
- a byte-exact writer whose round trip gives the same sha256;
- per-layer FFN runtime through a patch, verified;
- NLL/KLD harness (`benchmarks/harness/bench_nll.py`) and base logits in `checkpoints/kld_base/`.

Details in `claude.md`.
1. **Validated numpy reference forward pass** (`weight_editor/reference_forward.py`): compared with llama-server on
   top-1 and probabilities. Already written. Validation: see `results/validation/`.
2. **Per-layer fp16 cache on disk** (about 16 GiB in `checkpoints/cache_fp16/`): avoids dequantising at every pass.
3. **Fixed NLL evaluation corpora**, prepared from local files, without downloads.
   The best source found: the system's gettext catalogues, about 520 `.mo` files per language in
   `/usr/share/locale/{it,zh_CN,ja,ko,de,fr,ru}`, extractable with `msgunfmt`. They are **parallel** (English msgid →
   translation) and in the software domain: they allow comparing NLL on the same content. There are also the man
   pages in `/usr/share/man/{it,ja,ko,zh_CN,zh_TW,de,fr,ru}` and 339 Rust crates in `~/.cargo/registry/src`.
   Sources:
   - code from the system (`/usr/lib/python3.14`, `/usr/include`, Rust sources of `~/.cargo/registry` if present);
   - technical documentation in English (man pages);
   - Italian;
   - zh/ja/ko: short parallel technical texts written for the project.

   Metric: mean NLL per token and per byte. Per byte allows comparing languages with different tokenizations.
4. **Byte-exact GGUF writer** (`weight_editor/`, to be written):
   - copy of the untouched quantised blocks;
   - removal of rows and layers;
   - zeroing of rows through the scales;
   - re-quantisation of the modified tensors only.

   Mandatory test: rewriting the model **without changes** must give a file whose tensors are identical byte for
   byte (same data sha256).
5. **Runtime check**: does llama.cpp `39febd2ad` accept per-layer `feed_forward_length` and `head_count`? Test with a
   toy GGUF derived from the working copy (e.g. 2 layers), and check the output against the numpy forward pass.
6. ✅ Done: llama.cpp `39febd2ad` built in `tools/llama.cpp`. NLL and perplexity are measured with
   `llama-perplexity`. Per-neuron statistics use `llama-imatrix` (`in_sum2` of `ffn_down` = the energy of each FFN
   neuron; of `attn_output` = the energy per head channel). The numpy forward pass stays for ablations and hooks
   that llama.cpp does not provide.

## E1 — Runtime control (not a weight gain; reported apart)
- `ngl=99` (everything on the iGPU) instead of Ollama's automatic fit: +15–40 % tok/s measured
  (`results/baseline/perf_*.json`).
- In Ollama this is `PARAMETER num_gpu 99` in a **new** Modelfile. The existing model is not touched.

## E2 — Per-layer sensitivity map (measurement only, high feasibility)
- Block influence (`1 − cos(x_in, x_out)`) and "angular distance over n layers", on code and it/en calibration.
- Ablation of one layer at a time in the numpy forward pass (skipping the block), with ΔNLL on code, it, en, zh, ja,
  ko.
- Output: a ranking of the layers that are candidates for removal. Estimated cost: 36 × passes over about 8k tokens,
  about one night on the CPU.

## E3 — Byte-exact layer pruning (high feasibility, medium benefit)
- Remove 1, 2, 4, 6 layers following the E2 ranking, with the full benchmark.
- Expected: −2.4 % of bytes and about +2.5 % tok/s per layer. The quality loss is what must be measured.

## E4 — FFN activation statistics by domain (measurement only, high feasibility)
- For each neuron (36 × 12288): mean |a|, mean a², activation frequency, LAPE (entropy of the activation probability
  per language; Tang et al. 2024).
- Corpora: code, it, en, zh, ja, ko.
- Output: language-specific neurons, neurons "dead" on code, overlaps between languages. Answers the questions of
  section 5 of the project directly.

## E5 — Selective ablation of per-language neurons (measurement, no risk to the file)
- In the numpy forward pass, zero the neurons specific to ja and ko, then zh, and measure ΔNLL on code/it/en.
- Hypotheses H-L2/H-L3 (see `analysis/languages/LANGUAGE_ANALYSIS.md`).
- If ΔNLL(code, it, en) ≈ 0 and ΔNLL(ja, ko) ≫ 0, the separability hypothesis is supported.

## E5b — Almost-zero neurons of layers 1–4 (high feasibility, low-medium benefit, low risk)
- Phase 1 data, from the weights only: 20 656 neurons (6930 in layer 1, 7401 in 2, 5183 in 3, 1142 in 4) have
  ‖gate‖·‖up‖·‖down‖ below 10 % of the global median.
- First confirm them with the activations (E4) and with the ablation in the numpy forward pass (ΔNLL ≈ 0?).
- Then remove them in multiples of 256 per layer. Take care not to touch the few large neurons of the same layers
  (massive activations).
- Expected: −4.7 % of the FFN neurons, about −150 MB, about +3 % tok/s. The first real pruning experiment
  recommended.

## E6 — Activation-guided structured FFN pruning (medium feasibility, high benefit)
- Neuron scores from E4 (code + it/en calibration). Removal in multiples of 256 per layer, with a non-uniform
  budget.
- Gate/up byte-exact, `ffn_down` re-quantised. Control: re-quantisation of `ffn_down` without pruning.
- Steps: −5 %, −10 %, −20 %, −30 % of the FFN neurons. Expected: up to −0.9 GB at −30 %.

## E7 — Vocabulary reduction (medium feasibility, low-medium benefit, selective by language)
- First: frequency of the candidate tokens (Hangul, Kana, Thai, Arabic, Hebrew, then Han) on real code corpora.
- Then: a GGUF with reduced `output.weight` and `token_embd`, and a remapped tokenizer.
- Expected: −3/4 % of bandwidth for about 50k tokens, −0.5 GB of RAM.

## E8 — Pruning of KV groups (medium feasibility, low benefit, KV cache −12.5 % per group)
- Importance per group from E2/E4, with care for long-context tasks (repositories).

## E9 — Directional orthogonalisation of behaviours (medium feasibility, qualitative benefit)
- Directions to suppress: replies in Chinese to it/en prompts, verbosity. Estimated from activation differences.
- Needs the re-quantisation of the matrices that write to the residual stream.

## E10 — Mixed re-quantisation with a coding imatrix (quantisation axis, separate)
- imatrix from the numpy forward pass, then `llama-quantize --allow-requantize --imatrix` on the least important
  tensors.
- To be reported as a quantisation gain, not a weight gain.

## Excluded or postponed
Unstructured pruning (no gain in the runtime), SliceGPT and low-rank (they need runtime changes or re-quantising
everything), SparseGPT (to be confirmed whether closed-form reconstruction is allowed).
