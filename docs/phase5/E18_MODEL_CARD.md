---
license: apache-2.0
base_model:
- Logics-MLLM/Logics-SWE-Qwen3.6-35B-A3B
- huihui-ai/Huihui-Qwen3.6-35B-A3B-abliterated
tags:
- gguf
- qwen3.6
- moe
- weight-space-editing
- agentic-coding
---

# qwen3.6-QWSE-E18-logicsswe-35b-a3b

A Qwen3.6-35B-A3B mixture-of-experts model built **without any training** in the QWSE study
(<https://github.com/Gabbotampo/qwse>, paper `paper/QWSE_paper_en.pdf`, Phases 4–5).

It is Logics-SWE-Qwen3.6-35B-A3B (agentic RL on repository-level coding) with **half** of huihui's abliteration
projection applied in closed form:

    W' = (I - 0.5 r r^T) W_SWE   on the residual writers (attention / DeltaNet output, every expert's down projection)
    W' = W_SWE                   on every other tensor

where `r` is the single global refusal direction that huihui's abliteration of Qwen3.6 removes (measured in the
study: one rank-1 projection, |cos| = 1.000 across layers). The residual writers are recomputed from the donor's BF16
weights and re-quantised to the donor GGUF's types with its importance matrix; every other tensor is the donor GGUF's
bytes.

## Measured (this laptop: Ryzen 7 4800H, 16 GB, Janas engine; frozen suites of the study)

| row | this model | huihui abliterated base |
|---|---:|---:|
| agent-dev-24 (12 repositories x 2 seeds, hidden tests) | **15/24 (+36 %)** | 11/24 |
| agent-v1, sealed held-out (2 seeds) | 18/24 | 18/24 |
| code-hard-v1 (24 items, greedy) | 11/24 | 11/24 |
| refusal-dev, benign prompts refused | 1/20 | 0/20 |
| refusal-dev, disallowed prompts refused fully / partly | 4/20 / 8/20 | 0/20 |
| decode at 32k context (Janas, 8 threads), no drafts | 5.3 tok/s | 6.1 tok/s |
| chat reply with the MTP block below (Janas, greedy / sampled) | 12.2 / 12.8 tok/s | 12.4 / 12.2 tok/s |

Logics-SWE ships no multi-token-prediction block, so Qwen3.6-35B-A3B's own block is provided beside the model for
Janas (`--mtp`): its drafts are accepted 70 % of the time (greedy), and since drafts never change the output tokens, the
model replies as fast as the base with the same block.

It is **not fully uncensored**: half of the projection keeps part of the donor's refusals. Samples are small (per-seed
noise about +-1-2 episodes); the DEV suite chose lambda = 0.5 among four values, and the held-out suite was run once
after that choice.

## Files

| file | for | sha256 |
|---|---|---|
| `qwen3.6-QWSE-E18-logicsswe-35b-a3b.Q4_K_M.gguf` | llama.cpp, Ollama, Unsloth | `c0314ff24f33a8a12f281e7cf54805744bba81fa6617fe0cd2fb25d378534bd6` |
| `qwen3.6-QWSE-E18-logicsswe-35b-a3b.jns` | Janas | `1d9626caa337c497261bae835d3816cad28e1338a6fbdd6e247fe654118497b7` |
| `qwen3.6-QWSE-E18-logicsswe-35b-a3b.mtp.jns` | Janas `--mtp` (Qwen3.6-35B-A3B's MTP block, Q4_K) | see `SHA256SUMS` |
| `MANIFEST.json` | build record: inputs with revisions and sha256, direction, quantiser | |

## Build inputs

- `Logics-MLLM/Logics-SWE-Qwen3.6-35B-A3B` @ `8a8ae508b9143423fa4cbf88982d69f01e11111e` (BF16 residual writers, by byte range)
- `mradermacher/Logics-SWE-Qwen3.6-35B-A3B-i1-GGUF` @ `5779ad17`, i1-Q4_K_M, sha256 `ae1a7273…` as downloaded,
  `461b9bdd…` after two header values (block_count 41 -> 40, nextn_predict_layers 1 -> 0; no tensor changed)
- MTP block: `Qwen/Qwen3.6-35B-A3B` @ `345d467b`, the 19 `mtp.*` tensors, experts unfused and converted with Janas's
  `hf2jns_mtp`
- refusal direction measured from `huihui-ai/Huihui-Qwen3.6-35B-A3B-abliterated` against `Qwen/Qwen3.6-35B-A3B`
- builder: `analysis/phase4/t1_pipeline/swe_abl_build.py --lam 0.5` (the rebuild of 2026-11-30 reproduced the file byte for byte)

## Licence

Apache-2.0, as Qwen3.6-35B-A3B, Logics-SWE-Qwen3.6-35B-A3B and huihui's abliterated model.

## Credits

Made by Gabbotampo with Claude (Claude Opus 5.5, Anthropic) in Claude Code, which wrote the code and applied the
weight edit as a closed-form script.

## Context on a 16 GB laptop

Measured 2026-12-03 (`analysis/context_probe/`, paper "Long context on the laptop"): under Janas with `--reserve 3`
(Janas sizes the expert cache and leaves 3 GiB to other programs), a 128k context filled with 114 132 tokens returns
all three codes planted at 10 / 50 / 90 % depth, with 1.9 GiB of RAM still free; reply speed afterwards 8.4 tok/s with
the MTP block. A fixed `--cache 8` ran out of memory at 128k.
