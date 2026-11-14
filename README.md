# QWSE — Qwen Weight-Space Engineering

Making a local 8B coding model **better and faster on a laptop, without any training**. Every change is a
closed-form edit of the weights or a change of the inference runtime: no fine-tuning, LoRA, gradient descent,
reinforcement learning or training-based distillation.

- Starting model: Huihui Qwen3-8B Abliterated v2, GGUF Q4_K_M.
- Hardware: AMD Ryzen 7 4800H, integrated Radeon Vega (7 compute units), 16 GB shared DDR4, Vulkan (Mesa RADV).
- **Paper:** [paper/QWSE_paper_en.pdf](paper/QWSE_paper_en.pdf) — a step-by-step account of every experiment,
  including the failed ones, with all sources.

This repository contains the code, the frozen benchmarks, the measured results and the paper. The model weights
are on Hugging Face: **[huggingface.co/Gabbotampo/qwse-variants](https://huggingface.co/Gabbotampo/qwse-variants)**.

## Results at a glance

| | original | **E16** (Phase 2 result) |
|---|---:|---:|
| coding-v1, thinking (of 32) | 20 | **22** |
| coding-v2 total (of 96) | 55 | **57** |
| multi-file repositories (of 18) | 10 | **14** |
| HumanEval held-out (of 123) | 101 | **105** |
| agent-v1, unseen repositories (of 12, seed 1) | 0 | **4** |
| thinking time on coding-v1 | 290 min | **226 min** |

E16 = Qwen3-8B + 0.15 × (Nemotron-Cascade-8B − Qwen3-8B), with the abliteration re-applied, quantised once to
Q4_K_M with an importance matrix. Same size and speed as the original. Sample sizes are small: the consistency
across tests matters more than any single difference.

| speed (runtime only, same weights) | before | after |
|---|---:|---:|
| decoding at 32k context (flash-attention split patch) | 2.13 tok/s | **3.54 tok/s** |
| decoding at 16k context | 3.05 tok/s | **4.85 tok/s** |
| overall, speculative n-gram + 0.6B draft (8k) | 6.97 tok/s | **13.8 tok/s** |
| file rewrites, n-gram speculation | 6.8 tok/s | **31.5 tok/s** |

![Speculative decoding](paper/figures/fig5_speculative.svg)
![Flash attention patch](paper/figures/fig4_fa_patch.svg)

## Status

- **Phase 1** (analysis, verified copies, baseline): complete.
- **Phase 2** (weight interventions): complete. Result: E16.
- **Phase 3** (speed, agentic evaluation, permissive donor, interpretability): in progress.
  - E17 uses the MIT-licensed DeepSeek-R1-0528-Qwen3-8B donor: slightly better than the original, slightly worse
    than E16.
  - Stronger Apache-2.0 bases (Qwen3.5-9B, Qwen3.6-35B-A3B) are being evaluated on the same held-out composite.

## Licences of the models

- **E16 is not distributed.** It contains weights derived from Nemotron-Cascade-8B, released under the NVIDIA Open
  Model License, which includes a termination clause tied to safety guardrails. `analysis/donors/E16_REPRODUCE.md`
  explains how to rebuild it from the public checkpoints for your own use.
- Every other variant (E5–E15, E17: 20 GGUF files with their build manifests and sha256) is on Hugging Face:
  [huggingface.co/Gabbotampo/qwse-variants](https://huggingface.co/Gabbotampo/qwse-variants). Third-party models are referenced by repository and revision in [NOTICE.md](NOTICE.md).

## Layout

- `paper/` — the paper (PDF, Markdown source, figures, build script).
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

## Authors and credits

- **Gabbotampo**: idea, goals and constraints, every decision on models, licences and publication, the machine.
- **Claude (Anthropic)**, Claude Opus 5.5 running in Claude Code: experiment design, all the code (weight editor,
  builders, patches, harnesses, benchmarks), every closed-form weight edit (written as scripts and applied to
  the GGUF/BF16 tensors, never by training), the runs and their analysis, and the paper.

## Licence

Code: MIT ([LICENSE](LICENSE)). Paper, figures and results: CC BY 4.0 ([LICENSE-docs.md](LICENSE-docs.md)).
Third-party material and models: [NOTICE.md](NOTICE.md).
