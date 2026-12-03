# E5b — FFN neurons with almost-zero weights in layers 1–4: report

*English translation of `E5B_REPORT.md` (2026-12-03). The Italian original is the reference.*

Date: 2026-11-07/08. State: **completed**, except section 5 (additional coding evaluations).
Legend: [V] measured · [I] interpretation.

## 1. Hypothesis
In Phase 1 the analysis of the weights alone had found 20 656 FFN neurons (4.7 % of the total) with
‖gate‖·‖up‖·‖down‖ < 0.1 × the global median, concentrated in layers 1–4. Hypothesis: they are dead neurons and can
be removed without harm, giving fewer bytes and therefore more speed.

## 2. Experiments
| id | intervention | file |
|---|---|---|
| E5b-a | byte-exact zeroing (gate/up block scales set to 0) of 20 655 neurons | same size |
| random control | the same number of neurons per layer, chosen at random (seed 0) | same size |
| requant control | `ffn_down` of layers 1–4 → F32 → re-quantised to the original type, nothing removed | same size |
| **E5b-b** | **removal** of 20 224 neurons (6912 / 7168 / 5120 / 1024, multiples of 256), gate/up byte-exact, `ffn_down` re-quantised | **−152.6 MiB (−3.2 %)** |

Automatic check of E5b-b: 387 tensors byte-identical to the original, 12 modified as intended, 0 discrepancies. The
runtime patch for non-uniform FFNs is needed (`docs/patches/0001-qwen3-per-layer-ffn.patch`, published as
`llama.cpp-patches/0001-*`).

## 3. Divergence from the original model [V]
14 `nll-v1` corpora (7 programming languages, en/it man pages, parallel en/it/zh/ja/ko UI strings), 8192 tokens each,
KL divergence paired on the same tokens.

| variant | mean KLD | identical top-1 | mean ΔPPL | worst ΔPPL |
|---|---:|---:|---:|---:|
| requant control | 0.0051 | 97.8 % | −0.07 % | — |
| E5b-a zeroing | 0.0166 | 96.5 % | +0.07 % | +0.64 % |
| **E5b-b removal** | **0.0155** | **96.5 %** | **+0.06 %** | +0.48 % |
| random control | 0.1408 | 89.2 % | +3.87 % | +7.43 % |

- Selection by weight magnitude is valid: the random control costs 6 to 19 times more on every corpus.
- Removing costs as much as zeroing. A third of the divergence comes from re-quantising `ffn_down` alone.
- [I] The effect is slightly larger on ja/ko (KLD 0.026–0.028) than on code (0.007–0.017).

## 4. Speed and memory [V]
Alternating A/B (original, pruned, original, pruned) with the PC idle (`scripts/wait_idle.sh`), same build, same
quantisation, same configuration (ngl 99, ctx 32k, KV q8_0).

| | gen tok/s, short prompt | gen tok/s, 1692-token prompt | GPU memory |
|---|---:|---:|---:|
| original | 7.31 ± 0.18 | 6.35 ± 0.25 | 7.45 GiB |
| pruned | 7.65 ± 0.003 | 6.76 ± 0.003 | 7.19 GiB |
| Δ | +4.7 % | +6.4 % | −0.26 GiB |

Against the second, more stable pair alone: +3.2–3.6 %, consistent with −3.2 % bytes per token.
**It is a gain due to the weights alone.**

## 5. Coding quality
- Greedy, 1 sample (coding-v1): 8/16 executable against 9/16; rubrics 0.917 against 1.0. The outcomes of
  `bash_fix_backup` (missing `nullglob`), `dbg_c_asan_uaf` (wrong final fix) and `repo_multi_file` (less precise)
  change. 9/21 answers textually identical.
- Noise threshold [V]: the same suite on the re-quantisation-only control (KLD 0.005) gives 9/16 executable and
  rubrics 0.95, with 15/21 answers identical to the original. The changed outcome of `dbg_c_asan_uaf` already appears
  there, so it is perturbation noise. 2 changes of 21 remain attributable to the pruned model.
- Sampling [V] (temperature 0.6, top-k 20, top-p 0.95, seeds 1–5, 16 executable tasks = 80 attempts per model;
  `results/e5b_remove_dead_thr0.1_sampled/sampled_vs_baseline_sampled.json`):
  - original 43/80 (53.8 %), **pruned 48/80 (60.0 %)**;
  - Fisher on the total p = 0.52; sign test over tasks p = 0.22 (pruned better on 5, worse on 1);
  - `bash_fix_backup`: pruned 5/5 against original 3/5, so the greedy failure was noise.

  **No measurable loss in coding.** With 80 attempts the resolution is about ±8 points: large losses are excluded,
  small ones are not.

## 6. Conclusion
- **E5b-b is the first successful improvement obtained from the weights alone.**
- Reduction: −3.2 % of bytes and −0.26 GiB of GPU memory; speed +3–5 % at equal runtime and quantisation.
- Divergence: small (KLD 0.016, perplexity unchanged on 14 corpora).
- Coding: no measurable loss (greedy within the noise threshold; sampled 48/80 against 43/80, not significant).
- Current candidate: `models/experimental/e5b_remove_dead_thr0.1/model.gguf`.
- Limit: the pruned model does not run in Ollama 0.40.14, only in the project's llama-server, until the patch is
  accepted into official llama.cpp.
