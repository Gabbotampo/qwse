# Phase 3 — state (updated 2026-11-12, evening)

*English translation of `PHASE3_STATUS.md` (2026-12-03). The Italian original is the reference; its last two sections
were already in English and are copied as they are.*

User's brief of 2026-11-12. Main baseline: **E16 λ 0.15** (`qwse-8b` in Ollama); secondary baseline: the original.
[V] measured · [I] interpretation. Details in `claude.md` (sections P3-*).

## Phase A — consolidation
- **Integrity** [V]: the sha256 of E16 (`931ca6fa…`), of the Ollama blob of `qwse-8b` (the same file) and of the
  original (`6da140c1…`, blob and reference copy) were verified. E16 is now read-only (`chmod 444`).
- **Reboot** done at 11:15: kernel 7.2.15, Ollama 0.40.16, USB quirk loaded at boot. A/B after the reboot (ctx 32k,
  ngl 99): original 7.11 / 6.35 tok/s, E16 7.04 / 6.30 (equal; about 4 % below the Phase 2 measurements).
- **Licences** (`analysis/licenses/LICENSES.md`):
  - Qwen3-8B Apache-2.0;
  - Qwen-Scope SAEs Apache-2.0 (the repository's LICENSE file);
  - **Nemotron-Cascade: the NVIDIA Open Model License automatically terminates the rights of anyone who bypasses or
    reduces the effectiveness of a "safety guardrail" of the model.** E16 applies the abliteration also to the part of
    the weights that comes from Nemotron. An ambiguous point, for the user to decide; publishing E16 is not advised
    until it is clear. Alternatives: MIT/Apache donors with the same base. (Outcome: E16 is not distributed; E17 uses
    the MIT DeepSeek donor.)

## Phase B — speed (in progress)
Weights read per generated token: **4.672 GB** (file 5.02 GB; `token_embd` is not read in full).
Breakdown: ffn_down 26.8 %, ffn_gate 21.8 %, ffn_up 21.8 %, **output 10.9 % (Q6_K)**, attn_q/o 7.3 % each, k/v 4 %.
At 7.5 tok/s the effective bandwidth is about 35 GB/s (theoretical DDR4-3200 peak 51.2 GB/s).

| measure (llama-bench, E16, ngl 99, FA, KV q8_0) | result |
|---|---|
| tg128 at context 0 | 7.53 tok/s |
| tg128 at context 4096 | **5.60 tok/s (−26 %)** |
| cost of a batch of k tokens (speculative verification) | k=2 1.11×, k=3 1.31×, k=4 1.62×, k=6 2.8×, k=8 3.5× the cost of k=1 |

[I] Consequences:
1. **Speculative decoding**: verifying 2–3 tokens costs little more than one. With a good draft (acceptance ≥ 0.6)
   the theoretical gain is 1.4–1.6×. It is the largest lever available; quantisation and pruning are worth a few per
   cent.
2. **Long context**: the drop at 4096 tokens is 4× what the KV cache traffic explains (about 6 %). Probable cause:
   Vulkan flash attention in decoding uses `split_k = 2·CU / KV heads = 14/8 = 1`, i.e. 8 workgroups that walk the
   whole context. A runtime patch (`GGML_VK_FA_WG_PER_CORE`, branch `qwse-p3`, default unchanged) is under test.

## Phase B — results of 2026-11-12 (after the reboot, kernel 7.2.15)
**Runtime: the flash-attention patch** (`GGML_VK_FA_WG_PER_CORE`, build `tools/llama.cpp-p3`), llama-bench, E16,
KV q8_0, tok/s at context 0 / 4k / 16k / 32k:

| | 0 | 4k | 16k | 32k |
|---|---:|---:|---:|---:|
| stock | 7.20 | 5.55 | 3.05–3.16 | 2.13 |
| **patch, value 8** | **7.43** | **6.62** | **4.85** | **3.54 (+66 %)** |
| patch, value 32 | 7.57 | 6.65 | 4.90 | 3.05 ± 0.31 |

Correctness: with a 21 928-token prompt the greedy text is **identical** at values 2, 8 and 32. Patch adopted
(value 8).

**Speculative decoding** (SPEED-DEV load, context 8k, patch active), tok/s:

| method | file edit | new code | thinking | explanation | total | GTT |
|---|---:|---:|---:|---:|---:|---:|
| normal | 6.7–7.0 | 7.2–7.5 | 7.2–7.4 | 7.0–7.2 | 7.0–7.2 | 5.6 GiB |
| **ngram-simple** (default) | **31.6** | **13.7** | 7.18 | 7.10 | **12.35** | = |
| ngram-mod | 24.0 | 11.0 | 7.10 | 6.84 | 11.29 | = |
| **draft Qwen3-0.6B Q8, 2 tokens** | 9.79 | 10.66 | **8.44** | 7.25 | 9.17 | 6.83 |
| DFlash Q4 (converted with numpy), 3 tokens | 10.84 | 12.24 | 8.04 | 6.80 | 9.47 | 6.97 |
| DFlash Q4, 5 / 8 tokens | 8.7 / 7.7 | 9.1 / 9.7 | 4.9 / 3.5 | 4.2 / 3.0 | 6.55 / 5.16 | 7.0 |

- N-gram: ×4.5 on file rewrites (typical of the agent), ×1.8 on new code, nothing on thinking.
- The 0.6B draft is the only one that speeds up thinking (+18 %, acceptance 70–75 %). DFlash accepts only 45 % in
  thinking: it is trained on the official Qwen3-8B, not on E16. With long blocks it is slower than normal, because
  here verifying 6–9 tokens costs 3–4× (batch measurement).
- In greedy mode the text matches except 1–3 long thinking answers, which diverge late (after 900–2900 characters):
  block verification uses different kernels, so a near-tie token can change. The model is the same.
- Next: n-gram + draft together; a test at 32k (at 32k the 0.6B draft does not fit in the GTT: draft on the CPU).
- Ollama 0.40.16 supports `DRAFT` in the Modelfile (`docs/PHASE3_SPEED_RESEARCH.md`).

## Phase B — speculative combinations and 32k (2026-11-13 01:00–02:00)
Context 8k (B5e), tok/s, FA patch active:

| config | file edit | new code | thinking | explanation | total | GTT |
|---|---:|---:|---:|---:|---:|---:|
| normal | 6.80 | 7.21 | 7.14 | 6.87 | 6.97 | 5.64 GiB |
| ngram-simple | 31.50 | 13.96 | 7.38 | 7.11 | 12.59 | 5.66 |
| draft 0.6B, 2 tokens | 10.11 | 11.18 | 8.77 | 7.46 | 9.50 | 6.93 |
| **ngram-simple + draft 0.6B (2)** | 26.75 | **17.45** | **8.78** | 7.44 | **13.80 (×1.98)** | 6.96 |
| ngram-mod + draft 0.6B (2) | 23.45 | 14.43 | 8.82 | 7.49 | 13.14 | 6.97 |

- **Best overall configuration: `--spec-type ngram-simple,draft-simple --spec-draft-n-max 2` with Qwen3-0.6B Q8 on
  the GPU**: ×2 on the total, new code ×2.4, thinking +23 %, rewrites ×3.9. RAM 1.25 GiB, swap 0.

Context **32k** (B5d): normal 7.25 tok/s (GTT **7.46 GiB of 7.49**); ngram-simple n6/m16 11.14 (rewrites 19.4, new
code 13.2, thinking 7.3). **0.6B draft and DFlash on the CPU at 32k: the GTT was exhausted anyway** (the draft's Vulkan
buffers). `qwse-gttguard` stopped both servers within 1 s (`logs/gtt_guard.log`); no other application crashed.
[V] At 32k, with the target entirely on the GPU, only n-gram speculation fits. A draft needs (a) a larger GTT (kernel
parameter `ttm.pages_limit`, the user's decision) or (b) a smaller context. The draft's context equals the target's by
construction (`common/speculative.cpp`: `cparams.n_ctx = llama_n_ctx(ctx_tgt)`).

## GPU incident 13:52–13:56
`llama-perplexity` at 16k exhausted the GTT and LM Studio crashed. The `qwse-gttguard` watchdog is now in place
(`claude.md`).

## Phase F — coding agent (prepared)
- `benchmarks/agent/` (**agent-v1**): 12 new repositories (9 Python, 2 JavaScript, 1 C). Categories: multi-file bug,
  feature, refactor, stack trace, circular dependencies, tests failing after an API change, coordinated configuration
  change, performance debugging, repository understanding.
- Tools in Qwen3's native format (`<tool_call>`): list_files, read_file, write_file, edit_file, run, finish. Same
  prompts, limits (24 turns, 40k tokens, 75 min), sampling and seeds for every model.
- Correctness checked on the repository: visible tests restored, hidden tests, bwrap sandbox.
- Self-check (the initial state fails, the reference solution passes) to be run on an idle PC.

### R3 runtime settings and upstream master (2026-11-13, finished 20:50)

- Results in `results/p3_speed/b1_postreboot/` and `results/p3_speed/b2/wg16.jsonl`.
- No setting beats the default: threads 1–8 no effect; output matrix on CPU −9 %; `GGML_VK_PREFER_HOST_MEMORY` −8 %;
  `GGML_VK_DISABLE_FUSION` −2 %; MMVQ on/off, `RADV_PERFTEST=nogttspillas` neutral.
- wg16 = wg8 (3.54 tok/s at 32k). wg8 stays adopted.
- Upstream master a8575a3ef: 7.63 / 5.68 / 3.21 tok/s at 0 / 4k / 16k (patched 4.82 at 16k). At 32k it exhausted GTT
  and aborted with `vk::DeviceLostError` (20:50, short, no other process affected). The FA fix is still needed upstream.

### E17 λ0.15 held-out validation (2026-11-14, run once)

| | v1 thinking | v2 (greedy+2 seeds) | v2 repo | HE held-out | thinking time | languages |
|---|---:|---:|---:|---:|---:|---:|
| original | 20/32 | 55/96 | 10/18 | 101/123 | 290 min | 10/10 |
| E16 | 22/32 | 57/96 | 14/18 | 105/123 | 226 min | 10/10 |
| E17 λ0.15 | 21/32 | 56/96 | 10/18 | 102/123 | 228 min | 10/10 |

E17 between original and E16 on every test; no repository gain. agent-v1 seed 1: E17 2/12 (E16 4/12, original 0/12);
seed 2 running. Results: results/{e17_lam0.15_think8k,v2_e17_lam0.15,v2_e17_lam0.15_sampled,he_held_e17_lam0.15,lang_e17_lam0.15,agent_e17_lam0.15}.
