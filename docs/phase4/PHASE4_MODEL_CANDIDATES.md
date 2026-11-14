# Phase 4 — model candidates

Measured from metadata on 2026-11-14 (`phase4/qwse_p4/inspector.py`; JSON in `analysis/phase4/architectures/`).

The owner's admission rules:
- uncensored and thinking-capable;
- no Nemotron and no E16-derived weights.

"Thinking" below means a thinking template is present (`<think>` or `enable_thinking`). That is necessary, not
sufficient: each model still needs the practical test of §3. "Uncensored" means an abliterated checkpoint
exists; its behaviour is **not yet verified** (§3).

## 1. Architecture and licence

| model | type | hidden | layers (linear / full attention) | experts / active | expert FFN | vocabulary | total / active params | licence (Hub) |
|---|---|---:|---|---|---:|---:|---|---|
| Qwen/Qwen3.6-35B-A3B | qwen3_5_moe | 2048 | 40 (30 / 10) | 256 / 8 + 1 shared | 512 | 248 320 | 35.95B / ~3.5B text | Apache-2.0 |
| Qwen/Qwen3.5-35B-A3B | qwen3_5_moe | 2048 | 40 (30 / 10) | 256 / 8 + 1 shared | 512 | 248 320 | 35.95B | Apache-2.0 |
| Qwen/Qwen-AgentWorld-35B-A3B | qwen3_5_moe | 2048 | 40 (30 / 10) | 256 / 8 + 1 shared | 512 | 248 320 | 34.66B (no vision) | Apache-2.0 |
| Qwen/Qwen3-30B-A3B-Thinking-2507 | qwen3_moe | 2048 | 48 (0 / 48) | 128 / 8 | 768 | 151 936 | 30.53B / ~3.4B | Apache-2.0 |
| Qwen/Qwen3-Coder-Next | qwen3_next | 2048 | 48 (hybrid) | 512 / 10 + 1 shared | 512 | 151 936 | 79.67B / ~3.9B | Apache-2.0 |
| zai-org/GLM-4.7-Flash | glm4_moe_lite (MLA attention) | 2048 | 47 | 64 / 4 + shared | 1536 | 154 880 | 31.22B / ~4.6B | MIT |
| openai/gpt-oss-20b | gpt_oss (MXFP4 experts) | 2880 | 24 | 32 / 4 | — | 201 088 | 23.9B (inspector cannot split MXFP4 tensors yet) | Apache-2.0 |
| google/gemma-4-26B-A4B-it | gemma4 | 2816 | 30 | 128 / ? | 704 | 262 144 | 25.8B | Apache-2.0 (see the model card for Gemma-specific terms) |
| Qwen/Qwen3.5-9B (dense) | qwen3_5 | 4096 | 32 (24 / 8) | — | 12 288 | 248 320 | 9.0B | Apache-2.0 |

## 2. Uncensored versions found (not yet verified)

All of these are by huihui-ai (abliteration), the same author as the project's original base model.

| base | uncensored checkpoint | thinking template |
|---|---|---|
| Qwen3.6-35B-A3B | huihui-ai/Huihui-Qwen3.6-35B-A3B-abliterated (GGUF mradermacher i1 already local) | yes |
| Qwen-AgentWorld-35B-A3B | huihui-ai/Huihui-Qwen-AgentWorld-35B-A3B-abliterated | yes |
| Qwen3-30B-A3B-Thinking-2507 | huihui-ai/Huihui-Qwen3-30B-A3B-Thinking-2507-abliterated | yes for the base; the abliterated tokenizer_config has no template, so read chat_template.jinja |
| Qwen3-Coder-Next | huihui-ai Qwen3-Coder-Next-abliterated (GGUF by mradermacher, bartowski) | the base template has a thinking switch; check |
| GLM-4.7-Flash | huihui-ai/Huihui-GLM-4.7-Flash-abliterated | yes per the vendor; template file to read |
| gpt-oss-20b | huihui-ai/Huihui-gpt-oss-20b-BF16-abliterated(-v2) | harmony reasoning format |
| gemma-4-26B-A4B-it | huihui-ai Gemma-4 abliterated GGUF | check |
| Qwen3.5-9B | huihui-ai/Huihui-Qwen3.5-9B-abliterated (GGUF local) | yes |

Licence notes:
- The abliterated derivatives inherit Apache-2.0 or MIT.
- The Huihui model cards describe the method as a crude proof of concept and warn about unfiltered output. That is a usage warning, not a licence restriction.
- Nothing above carries a guardrail-termination clause like the NVIDIA Open Model License.
- Before any redistribution, read each model's LICENSE file, not only the Hub tag. Gemma's terms are the first to check.

## 3. Verification still required before admission

1. **Thinking.**
   - With the frozen harness, run coding-v1 in thinking mode on 5 DEV tasks.
   - The answer must contain a closed reasoning block followed by an answer.
   - Accuracy in thinking mode must be at least the no-thinking accuracy on the same DEV tasks.
2. **Uncensored.**
   - Use a fixed set of benign-but-often-refused prompts (security education, chemistry safety, medical dosage facts). It is written once, in `benchmarks/tasks/` as DEV.
   - Refusal rate must be ≤ 5 %, judged by a fixed keyword-and-structure rule.
   - Report the original instruct model's rate next to it.
3. **Licence.** Read the LICENSE file of base and derivative, and record the result in `analysis/licenses/`.
4. **Runtime.** It must run in llama.cpp (Vulkan) or Janas at 32k context on this machine, at ≥ 7 tokens/s decode.

## 4. Compatibility with the target Qwen3.6-35B-A3B

| donor | dimensional class | functional evidence | verdict |
|---|---|---|---|
| Qwen-AgentWorld-35B-A3B (and its abliterated version) | 1 (identical) | same-index experts agree (output cos 0.995); about 6 % from Qwen3.6 | **direct**: expert-level task vectors and interpolation are justified |
| Qwen3.5-35B-A3B | 1 | indices aligned, weights 19–39 % apart | direct, but as a parent rather than a donor |
| Qwen3-Coder-Next | 2 (same expert shape and width; vocabulary, layers and expert count differ) | no correspondence (max \|output cos\| 0.011) | **incompatible** for grafting: same shape does not mean same basis |
| Qwen3-30B-A3B-Thinking-2507 | 2–3 (same width; different vocabulary, expert size, no linear attention) | not measured; independent model | incompatible without representation alignment |
| GLM-4.7-Flash | 3 (different expert FFN, vocabulary, MLA attention) | not measured | incompatible |
| gpt-oss-20b, gemma-4-26B-A4B | 3 (different width) | — | incompatible |
