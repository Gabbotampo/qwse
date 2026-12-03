# Phase 1 — closing checklist (requirement → evidence)

*English translation of `PHASE1_CHECKLIST.md` (2026-12-03). The Italian original is the reference.*

Every item of the original request (sections 1–10), with its state and the file that documents it.
✅ done and verified · 🟡 done with declared limits · ⏳ in progress.

**State: PHASE 1 COMPLETE (2026-11-09 21:52). Every item is ✅.**

## 1. Starting model
| requirement | state | evidence |
|---|---|---|
| identify the exact checkpoint | ✅ | blob `sha256-6da140c1…`, tag `qwen3-8b-uncensored-32k`; `claude.md` (registry source: `huihui_ai/qwen3-abliterated:8b-v2`, `docs/REPRODUCIBILITY.md` §4) |
| path and format | ✅ | GGUF v3, 399 tensors, 5 027 779 392 bytes; `analysis/architecture/MODEL_ANALYSIS.md` §1 |
| quantisation and precision | ✅ | Q4_K_M (Q4_K / Q6_K / F32), 4.905 bits per weight; §3 |
| configuration and tokenizer | ✅ | §2; `analysis/languages/tokenizer_analysis.json` |
| how it is run | ✅ | Ollama 0.40.14, llama-server `39febd2ad`, Vulkan, exact command; `analysis/hardware/HARDWARE.md` |
| changes of the uncensored version | ✅ | one direction projected out of the 72 matrices that write to the residual stream; no layer removed; MODEL_ANALYSIS §6 |

## 2. Safe copy
| requirement | state | evidence |
|---|---|---|
| independent copy; originals intact | ✅ | `models/original/` (444), `models/working/`; identical sha256 before and after (`logs/sha256_*`) |
| reflink and no hard link | ✅ | ext4 has no reflink, so a full copy; distinct inodes, link count 1, different extents |
| separation original / working / experimental | ✅ | `models/original`, `models/working`, `models/experimental/<id>` with a MANIFEST |
| integrity check | ✅ | hashes, and the byte-identical round trip of the writer |

## 3. Hardware
| requirement | state | evidence |
|---|---|---|
| CPU, GPU, RAM, swap, disk, FS, OS, kernel, runtime, libraries | ✅ | `analysis/hardware/HARDWARE.md` |
| tools that do not load everything into RAM | ✅ | `weight_editor/gguf_tools.py` (memmap, one tensor or block of rows at a time), layer-by-layer numpy forward pass |
| no cloud GPU, no system changes | ✅ | only system change: `spirv-headers`, installed by the user |

## 4. Baseline
| requirement | state | evidence |
|---|---|---|
| tok/s, RAM, process memory, load time | ✅ | `results/baseline/perf_*.json`; repeated A/B runs (7.4–7.5 tok/s with full offload) |
| test conditions recorded | ✅ | every JSON holds load, memory, governor and power source; guard `wait_idle.sh` |
| code behaviour and quality, debugging | ✅ | coding-v1 (21 tasks) greedy + 80 sampled attempts |
| understanding of repositories and documentation | ✅ | coding-v1 (rubrics) + **coding-v2** (6 executable multi-file repositories) |
| tests in C++, Python, Rust, Bash, Java, C, JS/TS | ✅ | coding-v1 and v2 cover all 7 languages, with self-tests and negative controls |
| prompts, parameters and results kept | ✅ | frozen tasks in `benchmarks/tasks/`; parameters in every `summary.json` |
| thinking mode (Ollama's default) | ✅ | 31/48 (64.6 %), 8192 tokens, 3 seeds; `results/baseline_think8k/` |
| reference NLL/KLD | ✅ | 14 nll-v1 corpora + held-out ja/ko/zh; `checkpoints/kld_base/` |
| do not confuse runtime, quantisation and weights | ✅ | same build and configuration in every A/B; E10 reported apart as the quantisation axis |

## 5. Languages
| requirement | state | evidence (`analysis/languages/LANGUAGE_ANALYSIS.md`) |
|---|---|---|
| tokenizer and token distribution | ✅ | §1 and §2 (fertility) |
| shared representations, overlaps | ✅ | §2b (E4): a shared core in layers 6–20, specificity at the edges |
| role of the embeddings | ✅ | §2d |
| consequences of selective interventions | ✅ | §2c (E5), verified on unseen texts |
| language ↔ code dependencies | ✅ | §2b, §6; overlap with the code neurons |
| Chinese handled with care | ✅ | zh close to en (E4); zh intact when ja/ko are switched off (E5); slight zh drop with E6 (documented) |

## 6–7. Techniques and specialisation
| requirement | state | evidence |
|---|---|---|
| evaluation of ablation, pruning (structured and unstructured), layers, heads, channels, rescaling, representations | ✅ | `analysis/hypotheses/TECHNIQUES.md`, with the constraints verified (K-quant, runtime) |
| direct manipulation only, no training | ✅ | every variant is a selection or a closed-form projection; no gradient |

## 8–9. Autonomy and structure
| requirement | state | evidence |
|---|---|---|
| project structure | ✅ | README, `claude.md`, PROJECT_SPEC, models/analysis/weight_editor/benchmarks/results/logs/checkpoints/scripts/docs |
| `claude.md` as the central log | ✅ | updated at every step, with rules, incidents and commands |

## 10. Required results
| # | result | state |
|---|---|---|
| 1 | original model identified and verified | ✅ |
| 2 | independent, verified copy | ✅ |
| 3 | detailed description of the hardware | ✅ |
| 4 | performance baseline | ✅ (thinking included) |
| 5 | architecture and tensor analysis | ✅ |
| 6 | preliminary language analysis | ✅ (beyond preliminary: E4/E5) |
| 7 | evaluation of applicable techniques | ✅ |
| 8 | ordered future experiments | ✅ `docs/EXPERIMENT_PLAN.md` + outcomes in `docs/PHASE2_STATUS.md` |
| 9 | documentation up to date | ✅ |
