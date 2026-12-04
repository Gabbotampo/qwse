# QWSE — Qwen Weight-Space Engineering

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24843949.svg)](https://doi.org/10.5281/zenodo.24843949)

Making local coding models **better and faster on a laptop, without any training**. Every change is a closed-form
edit of the weights or a change of the inference runtime: no fine-tuning, LoRA, gradient descent, reinforcement
learning or training-based distillation.

- Hardware: AMD Ryzen 7 4800H, integrated Radeon Vega (7 compute units), 16 GB shared DDR4, no discrete GPU.
- Phases 1–3: Huihui Qwen3-8B Abliterated v2 (GGUF Q4_K_M, llama.cpp/Vulkan).
- Phase 4: Huihui Qwen3.6-35B-A3B abliterated (GGUF i1-Q4_K_M, 21 GB), run on Janas, which streams the MoE experts
  from the SSD.
- **Paper:** [paper/QWSE_paper_en.pdf](paper/QWSE_paper_en.pdf) — a step-by-step account of every experiment,
  including the failed ones, with all sources.
- **Reproducing every phase from public inputs:** [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md) — tool versions, the 31 pinned inputs, and the sha256 and recipe of every model and data file (112).

This repository contains the code, the frozen benchmarks, the measured results and the paper. The final models are
on Hugging Face: [qwen3-QWSE-E17-deepseek-8b-uncensored](https://huggingface.co/Gabbotampo/qwen3-QWSE-E17-deepseek-8b-uncensored) and
[qwen3.6-QWSE-E18-logicsswe-35b-a3b](https://huggingface.co/Gabbotampo/qwen3.6-QWSE-E18-logicsswe-35b-a3b).

## Final models

| name | what | status |
|---|---|---|
| `qwen3-QWSE-E16-nemotron-8b-uncensored` | Qwen3-8B abliterated + 0.15 × (Nemotron-Cascade-8B − Qwen3-8B), abliteration re-applied | not distributed (NVIDIA licence) |
| [`qwen3-QWSE-E17-deepseek-8b-uncensored`](https://huggingface.co/Gabbotampo/qwen3-QWSE-E17-deepseek-8b-uncensored) | the same with DeepSeek-R1-0528-Qwen3-8B (MIT) as donor, λ 0.15 | on Hugging Face (GGUF) |
| [`qwen3.6-QWSE-E18-logicsswe-35b-a3b`](https://huggingface.co/Gabbotampo/qwen3.6-QWSE-E18-logicsswe-35b-a3b) | Logics-SWE-Qwen3.6-35B-A3B with half of huihui's abliteration projection, shipped with Qwen3.6's MTP block for Janas | final model: agentic DEV +36 %, held-out 18/24 = base; with the MTP block it replies as fast as the base |

## Every model, every suite

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="paper/figures/gh-dark/fig21_all_models.svg">
  <img alt="Every model measured in QWSE, on every suite" src="paper/figures/gh-light/fig21_all_models.svg">
</picture>

## Phase 4 at a glance (35B-A3B base)

- **Agentic (DEV, 24 episodes with hidden tests):** E18 solves **15/24** against 11/24 for the base: **+36 %**,
  above both the minimum (+25 %) and the stretch target (+30 %).
- **Agentic (held-out, 24 sealed episodes):** 18/24 (9 + 9), equal to the base: no regression.
- **Speed at 32k (Janas):** decode 5.3 tok/s against 6.1 for the base (-13 %), prefill 30.9 against 32.7.
- **Coding (code-hard, 24 items):** E18 equals the base (11/24). None of the 8 public coding fine-tunes of the
  Qwen3.6 lineage beats the base.
- **Cross-architecture transplant** (Qwen3-Coder-Next experts into Qwen3.6): a closed-form linear map reaches only
  R² ≤ 0.27 on 45k tokens. Not possible without training.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="paper/figures/gh-dark/fig14_p4_agent_dev.svg">
  <img alt="agent-dev-24: base, unmodified donor and every Phase 4 variant" src="paper/figures/gh-light/fig14_p4_agent_dev.svg">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="paper/figures/gh-dark/fig13_p4_code_hard.svg">
  <img alt="code-hard: base, every unmodified coding donor and our variants" src="paper/figures/gh-light/fig13_p4_code_hard.svg">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="paper/figures/gh-dark/fig16_p4_items.svg">
  <img alt="code-hard item by item" src="paper/figures/gh-light/fig16_p4_items.svg">
</picture>

## Phases 5–6 at a glance (speed and the remaining training-free techniques)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="paper/figures/gh-dark/fig22_p5_speed.svg">
  <img alt="decode speed at 32k: base, E18, pruned and re-quantised variants, MTP drafts" src="paper/figures/gh-light/fig22_p5_speed.svg">
</picture>

## Phases 1–3 at a glance (8B base)

| | original | **E16** |
|---|---:|---:|
| coding-v1, thinking (of 32) | 20 | **22** |
| coding-v2 total (of 96) | 55 | **57** |
| multi-file repositories (of 18) | 10 | **14** |
| HumanEval held-out (of 123) | 101 | **105** |
| agent-v1, unseen repositories (of 24, 2 seeds) | 2 | **8** |
| thinking time on coding-v1 | 290 min | **226 min** |

| speed (runtime only, same weights) | before | after |
|---|---:|---:|
| decoding at 32k context (flash-attention split patch) | 2.13 tok/s | **3.54 tok/s** |
| decoding at 16k context | 3.05 tok/s | **4.85 tok/s** |
| overall, speculative n-gram + 0.6B draft (8k) | 6.97 tok/s | **13.8 tok/s** |
| file rewrites, n-gram speculation | 6.8 tok/s | **31.5 tok/s** |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="paper/figures/gh-dark/fig15_composite.svg">
  <img alt="Held-out composite of every candidate base" src="paper/figures/gh-light/fig15_composite.svg">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="paper/figures/gh-dark/fig5_speculative.svg">
  <img alt="Speculative decoding by workload" src="paper/figures/gh-light/fig5_speculative.svg">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="paper/figures/gh-dark/fig4_fa_patch.svg">
  <img alt="Flash attention patch" src="paper/figures/gh-light/fig4_fa_patch.svg">
</picture>

## Status

- **Phases 1–3:** complete. Results: E16 (personal use), E17 (distributable), and the change of base to
  Qwen3.6-35B-A3B (133/152 on the held-out composite, +73 % on the original 8B).
- **Phase 4:** complete. E18 reaches the agentic target on DEV (+36 %) with no regression on the held-out suite; coding
  is unchanged and it is 13 % slower in decode at 32k.
- **Phase 5:** complete. Expert pruning (REAP, 12.5 % and 25 %) recovers the speed only by losing the agentic gain;
  only 26 of 10 240 experts are language-specific, too few and too scattered to remove; the base's own MTP block,
  borrowed, makes E18 reply as fast as the base (12.2 vs 12.4 tok/s with drafts, identical output).
- **Phase 6:** complete, negative. Per-layer mixed precision (6.5 tok/s but 12/24 agentic), MPOA, RegMean with
  diagonal Gram matrices and an orthogonalised AgentWorld delta all fail the agentic row, although most keep
  perplexity within 2 % of E18.

## Licences of the models

- **E16 is not distributed.** It contains weights derived from Nemotron-Cascade-8B, released under the NVIDIA Open
  Model License, which includes a termination clause tied to safety guardrails. `analysis/donors/E16_REPRODUCE.md`
  explains how to rebuild it from the public checkpoints for your own use.
- The experimental variants (E5–E15, the other λ values, the Phase 4–6 variants) are not published as weights: each
  is rebuilt byte for byte from public inputs with the recipe and sha256 in
  [docs/reproduce/ARTIFACTS.md](docs/reproduce/ARTIFACTS.md). Third-party models are referenced by repository and
  revision in [NOTICE.md](NOTICE.md).

## Layout

- `paper/` — the paper (PDF, Markdown source, figures, build script; `figures/gh-light` and `gh-dark` are the
  README variants in GitHub's colours).
- `scripts/` — model builders (`make_e13_donor.py`, `quant_from_f16.py`, `convert_dflash_numpy.py`) and the run
  queues of every experiment.
- `weight_editor/` — GGUF reading and writing, streaming from Hugging Face safetensors, a restricted `.pt` reader
  (no PyTorch), a numpy reference forward pass.
- `benchmarks/` — frozen task suites (`tasks/`), the agentic benchmark agent-v1 (`agent/`, hidden tests, frozen
  hashes), harnesses for quality, speed, speculative decoding and NLL/KLD (`harness/`), corpus builders
  (`corpora/`).
- `analysis/` — architecture, tensors, languages, reasoning directions, donors and task vectors, SAE pipeline.
- `llama.cpp-patches/` — the project's patches on top of llama.cpp (per-layer FFN width, baked steering bias,
  hidden-state dump, flash-attention split override for small GPUs).
- `results/` — every benchmark run: summaries (`summary.json`), the full answer of the model for each task
  (`<task>.md`), the code extracted from it and executed against the tests (`workdirs/`), and for agent-v1 the
  transcript of every episode and the repository as the agent left it (`work/`).

## Reproducing

1. Build llama.cpp at commit `39febd2ad` with the patches in `llama.cpp-patches/` (`git am`), Vulkan backend.
2. Download the models listed in [NOTICE.md](NOTICE.md) at the given revisions.
   `scripts/fetch_hf_files.sh` and `scripts/fetch_hf_checkpoint.sh` verify every file against the Hub's sha256.
3. Build the NLL corpora: `python benchmarks/corpora/build_corpora.py`. They are excerpts of files already
   installed on the machine and are not redistributed here; `manifest.json` lists their sources and hashes.
4. Run the self-tests, then the queues in `scripts/`:

```bash
python benchmarks/harness/bench_quality.py --self-test
python benchmarks/agent/harness.py --self-test
```

The scripts were written for one machine. Paths to model files and to an external data disk
(`$QWSE_DATA`) may need adjusting.

Some benchmark prompts are in Italian and Chinese **by design**: they test that the model answers in the user's
language.

## Citing

Archived on Zenodo: [doi:10.5281/zenodo.24843949](https://doi.org/10.5281/zenodo.24843949) (this DOI always points to the latest version; v1.0.0 is
[doi:10.5281/zenodo.24843950](https://doi.org/10.5281/zenodo.24843950)). GitHub's "Cite this repository" button reads
[CITATION.cff](CITATION.cff). To cite the software:

```bibtex
@software{qwse_2026,
  author    = {Gabbotampo},
  title     = {QWSE software: code, frozen benchmarks, results and model recipes},
  year      = {2026},
  version   = {1.0.0},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24843949},
  url       = {https://doi.org/10.5281/zenodo.24843949}
}
```


The paper alone (English and Italian PDFs) has its own record: [doi:10.5281/zenodo.24844950](https://doi.org/10.5281/zenodo.24844950).
To cite the paper:

```bibtex
@misc{qwse_paper_2026,
  author    = {Gabbotampo},
  title     = {{QWSE}: Improving Local Coding Models on a Laptop Through Weight-Space Engineering and Runtime
               Optimisation, Without Training},
  year      = {2026},
  publisher = {Zenodo},
  note      = {Preprint, version 1.0.0},
  doi       = {10.5281/zenodo.24844950},
  url       = {https://doi.org/10.5281/zenodo.24844950}
}
```

## Authors and credits

- **Gabbotampo**: idea, goals and constraints, every decision on models, licences and publication, the machine.
- **Claude (Anthropic)**, Claude Opus 5.5 running in Claude Code: experiment design, all the code (weight editor,
  builders, patches, harnesses, benchmarks), every closed-form weight edit (written as scripts and applied to
  the GGUF/BF16 tensors, never by training), the runs and their analysis, and the paper.

## Licence

Code: MIT ([LICENSE](LICENSE)). Paper, figures and results: CC BY 4.0 ([LICENSE-docs.md](LICENSE-docs.md)).
Third-party material and models: [NOTICE.md](NOTICE.md).
