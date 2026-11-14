# Phase 4 — preliminary research (methods and sources)

Status: preliminary, 2026-11-14. Nothing here modifies a model. Each method is marked:

- **verified**: the source was read for this note (abstract or paper page);
- **known**: well-established prior work cited from the literature, not re-read here.

Each entry also says whether it meets the QWSE constraint: no training of any kind.

## 1. MoE expert pruning and merging

| method | reference | year | architectures studied | training? | QWSE-compatible | strengths | limits | use in QWSE |
|---|---|---|---|---|---|---|---|---|
| **REAP**: router-weighted expert activation pruning (verified) | Lasby et al., *REAP the Experts: Why Pruning Prevails for One-Shot MoE Compression*, ICLR 2026, arXiv:2510.13999 | 2025 | SMoE models from 20B to 1T, including Qwen3-Coder-480B and Kimi-K2 | no (one-shot, calibration data only) | yes | The criterion combines the gate value with the norm of the expert's output, which bounds the reconstruction error. Better than merging on generative tasks. Near-lossless code generation at 50 % expert pruning on the largest models. | Losses at 50 % on 30B-class models must be measured, not assumed. Needs representative calibration text. | First choice to make a 35B-A3B fit in 16 GB of RAM: drop the experts that coding, reasoning and the kept languages do not use. Community REAP prunes of Qwen3.6-35B-A3B already exist, e.g. "coding-reap50". |
| **NAEE**: expert pruning and dynamic skipping (verified) | Lu et al., *Not All Experts are Equal*, ACL 2024, arXiv:2402.14800 | 2024 | Mixtral 8x7B | no (post-training) | yes | Task-specific pruning plus dynamic skipping at inference. | Few experts per layer (8); the combinatorial search does not scale to 256 experts. | Its skipping rule (drop the second expert when its gate is small) can be simulated on routing records. |
| **HC-SMoE**: hierarchical clustering merging (verified) | Chen et al., *Retraining-Free Merging of Sparse MoE via Hierarchical Clustering*, ICML 2025, arXiv:2410.08589 | 2024 | Qwen, Mixtral | no | yes | Clusters experts by output similarity and merges them with frequency weights. | REAP shows that merging collapses the router's input-dependent control (a "functional subspace collapse") and loses to pruning on generation. | Baseline to compare against REAP, not the default. |
| **HARC**: Hessian-aware router calibration (verified, equations read) | *When Model Merging Breaks Routing: Training-Free Calibration for MoE*, ICML 2026, arXiv:2606.03391, code github.com/huangcb01/HARC | 2026 | OLMoE-1B-7B, Qwen3-30B-A3B | no (closed form, conjugate gradient) | yes | Realigns a merged router to the source routers by minimising a second-order approximation of the routing KL. | Assumes the same architecture and a common base model. Reported gains are modest: +0.5 to +0.9 points on top of the merges. | Needed only after weight-space merging of routers (e.g. Qwen3.6 + AgentWorld). Prototype in `phase4/qwse_p4/router.py`, base form, tested on synthetic routers. |
| **MergeME** (verified, abstract) | Zhou et al., *MergeME: Model Merging Techniques for Homogeneous and Heterogeneous MoEs*, NAACL 2025, arXiv:2502.00997 | 2025 | dense experts merged into an MoE | partly: routing heuristics *reduce* fine-tuning, they do not remove it | only the homogeneous, training-free part | Task vectors relative to the common base. | Heterogeneous merging relies on fine-tuning. | Supports expert-level task arithmetic inside one lineage. |
| **DUME**: training-free dynamic upcycling (found, not read) | arXiv:2603.29765 | 2026 | — | reported training-free | to check | — | — | Read before use. |

## 2. Weight-space merging and task vectors

| method | reference | training? | QWSE status |
|---|---|---|---|
| Task arithmetic (known) | Ilharco et al., ICLR 2023, arXiv:2212.04089 | no | Used in Phase 2 (E13, E16, E17). |
| Weight interpolation with the base, WiSE-FT (known) | Wortsman et al., CVPR 2022, arXiv:2109.01903 | no | Used in Phase 2, λ between 0.15 and 0.4. |
| TIES-Merging (known) | Yadav et al., NeurIPS 2023, arXiv:2306.01708 | no | Candidate when more than one donor is merged. |
| DARE (known) | Yu et al., ICML 2024, arXiv:2311.03099 | no | Candidate; it drops and rescales delta entries at random. |
| Git Re-Basin, permutation alignment (known) | Ainsworth et al., ICLR 2023, arXiv:2209.04836 | no | Aligns hidden neurons of models trained from different initialisations. Not needed inside one lineage, where we measured that the expert indices already agree. |

## 3. Transfer across models and architectures

| method | reference | training? | assessment |
|---|---|---|---|
| Model stitching with affine maps between residual streams (verified, abstract) | Chen, Merullo, Stolfo, Pavlick, *Transferring Features Across Language Models With Model Stitching*, arXiv:2506.06609, 2025 | the affine stitch is **fitted** to data (a regression). **Excluded by the owner on 2026-11-14** (PHASE4_DECISIONS.md §2): kept as a scientific reference only | It transfers SAEs, probes and steering vectors, i.e. linear features. It does not transfer whole computations. A grafted expert would also need the target's router to send it the right tokens. |
| Dense-to-MoE carving, CMoE (verified, abstract) | *CMoE: Fast Carving of Mixture-of-Experts for Efficient LLM Inference*, arXiv:2502.04416, 2025, code github.com/JarvisPei/CMoE (authors not checked for this note) | the carving and its router come from activation statistics (training-free); the "lightweight fine-tuning" recovery step is not allowed | Possible for the 9B candidate: carve its FFN into experts so that Janas can stream them. Expect a quality drop without the fine-tuning step. Low priority. |

## 4. Interpretability tools that apply to the candidates

- **Qwen-Scope** (verified), Qwen Team, arXiv:2605.11887, 2026.
  - 14 SAE groups on 7 backbones, among them Qwen3.5 2B, 9B, 27B and 35B-A3B, plus Qwen3 1.7B, 8B and 30B-A3B.
  - TopK, width up to 64×, k = 50 or 100.
  - These SAEs make the Strategy A interpretability steps possible on both Phase 4 bases.
  - Applicability to Qwen3.6, which moved 19–39 % from Qwen3.5 in expert weights, must be checked: compute the reconstruction error (FVU) before use.
- **Gated DeltaNet** (known), Yang, Kautz, Hatamizadeh, arXiv:2412.06464. These are the linear-attention layers of Qwen3.5/3.6. The recurrent state is fixed in size, so the KV cache grows only in the 10 full-attention layers. Measured: 10.6 KiB per token at q8_0, 0.33 GiB at 32k.

## 5. Measurements made for this note (facts, 2026-11-14)

- **Architectures.** Read from headers only with `qwse-architecture-inspector`; `analysis/phase4/architectures/*.arch.json`.
- **Expert alignment.** `qwse-expert-matcher`, about 75 MB of byte ranges per model; `analysis/phase4/matcher/`.
  Reading the measurements:
  - "Weight cos" is the cosine between flattened expert weights.
  - "Output cos" is the cosine between expert outputs on the same 64 Gaussian probe vectors.
  - "Same-index match" is the fraction of experts whose best output match in the other model has the same index.
  - "Δ" is the relative weight difference, ‖A − B‖ / ‖A‖.

  | pair (layers 0, 20, 39; experts 0–3) | weight cos | output cos (same index) | same-index match | relative difference |
  |---|---|---|---|---|
  | Qwen-AgentWorld-35B-A3B vs Qwen3.6-35B-A3B | 0.997–0.999 | 0.993–0.996 | 100 % | 5–7 % |
  | Qwen3.5-35B-A3B vs Qwen3.6-35B-A3B | 0.92–0.98 | — | 100 % | 19–39 % |
  | Qwen3.6-35B-A3B vs Qwen3-Coder-Next (identical expert shape 512×2048; layers 0→0, 20→24; 12×12 experts) | ≈ 0.000 | max \|cos\| 0.011 over 144 pairs | 0–17 % (chance) | — |

  - **AgentWorld vs Qwen3.6.** Taking Qwen3.5 as the parent, the task vectors of AgentWorld and Qwen3.6 have cosine 0.96–0.99. AgentWorld therefore sits about 6 % away from Qwen3.6, and both are far from Qwen3.5. Its model card names `Qwen3.5-35B-A3B-Base` as base model. The weights show that AgentWorld is either built on Qwen3.6 or both share a later checkpoint.
  - **Same lineage, unrelated models.** Inside one lineage, experts keep their index and function. Across independently trained models, even experts of identical shape have no functional correspondence on the same inputs: their residual-stream bases are unrelated.
