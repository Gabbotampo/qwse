# Phase 4 — final decisions (owner, 2026-11-14)

Stated by the owner, Gabbotampo, and binding for Phase 4. Earlier documents are not rewritten; where they
differ, this file wins.

1. **Strategy C (hybrid)** is selected. Its application is conditional on the Phase 3 composite:
   - if Qwen3.6-35B-A3B wins → strategy C;
   - if only Qwen3.5-9B wins → strategy A on the 9B;
   - if the results are not conclusive → analysis and a recommendation before any choice.
2. **Model stitching is excluded.** No training, no fine-tuning, no gradient descent, and no adapters or linear
   maps estimated from pairs of activations, least squares included. A transformation fitted to activation data is
   learning new parameters.
   - Allowed: SVD and projections determined by the weights themselves; weight interpolation; algebra on tensors;
     training-free analytic calibration; HARC in its original formulation.
   - Model stitching (arXiv:2506.06609) stays a scientific reference only.
3. **Italian and English are mandatory.** Chinese is kept provisionally and tested before any pruning, along five
   lines:
   - language;
   - code with Chinese comments;
   - coding from Chinese instructions;
   - reasoning over Chinese content;
   - overlap with the experts used for Italian and English coding.

   Other languages may become removal candidates only after their contribution is measured. An expert is never
   called "linguistic" from the language of the prompts that activate it. The tokenizer and vocabulary are never
   modified.
4. **REAP is the primary memory-reduction method** for the 35B. It is applied definitively only after the DEV
   curve (baseline, 20, 30, 40, 50 %).
5. **Expert-level merge with Qwen-AgentWorld.**
   - The checkpoints, configs, tensor names, shapes, orientation and hashes are verified first.
   - The functional match is re-measured on a representative sample, including after pruning.
   - Both orders are compared: prune then merge, and merge then prune.
6. **HARC only if needed**: only when routing measured after a merge shows a real problem on DEV, compared with
   the original router on the same prompts and seeds.
7. **Steering and SAE features only with causal evidence**: activation, an intervention or ablation test, a
   measurable effect, side-capability checks, and reproducibility. Directions found on E16 are not assumed to
   transfer.
8. **Streaming BF16 pipeline** for checkpoints of about 72 GB:
   - memory-mapped reads, one tensor at a time, work in blocks;
   - output to a new directory, sources immutable;
   - hashes and verification;
   - a dry run with the space needed, measured at execution time;
   - no superfluous full copies.

Fixed numbers carried forward:
- **Agentic results:** original 2/24, E16 8/24, E17 5/24.
- **Composite (/152):** original 77, E16 87, E17 82. The goal is **≥ 101** (+30 % of 77 = 100.1; integer scores; fixed 2026-11-14, before any result).
- **Targets:** at least 7 tokens/s (10–13 desired), 32 768 tokens of context, thinking always available.
- **No Nemotron**, and no weights derived from E16.
