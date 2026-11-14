# Phase 4 — routing capture

## Tool

`llama-qwse-moe` is a separate executable in the project's llama.cpp fork:
- source: `tools/llama.cpp-p3/tools/qwse-moe/`;
- commit 2bcfeb9fb, exported as a patch in `llama.cpp-patches/`.

Normal inference (llama-server, Ollama, Janas) is not affected: profiling happens only when this tool runs.

```bash
QWSE_MOE_STATES=1 QWSE_MOE_LAYERS=0,20,39 tools/llama.cpp-p3/build/bin/llama-qwse-moe \
  -m model.gguf -ngl 0 -c 8192 -b 512 -ub 512 -f corpus.txt -o corpus.moe [--parse-special]
python -m qwse_p4.moe_capture read corpus.moe --task code_python --record corpus.npz
```

Recorded per MoE layer and token, from the graph tensors of llama.cpp's `build_moe_ffn`:

| field | source tensor | notes |
|---|---|---|
| selected experts | `ffn_moe_topk-L` | It is a strided view of the argsort over all experts; the tool reads it with its row stride. Reading it as a contiguous tensor was a real bug, found by the test: only token 0 was right. |
| gate weights | `ffn_moe_weights_norm-L`, else `ffn_moe_weights-L` | After top-k renormalisation when the model does it. |
| output norm per selected expert | `ffn_moe_down-L` | L2 norm before weighting: the REAP quantity. |
| FFN input (optional) | `attn_post_norm-L` (qwen35moe), `ffn_norm-L` (qwen3moe) | float16. For HARC, offline routing and real-input matcher probes. |
| token ids, positions | the input | Position = index in the file. The task category is the corpus file. |

**Every token is an output.** llama.cpp prunes the last layer to the output rows, and without this the last layer
would be missing.

**Prompt vs generation.** The tool processes text, i.e. teacher forcing. Generation is profiled by feeding
the model's own generated traces back as text (the DEV thinking traces of Phase 3). The record tags them with a
separate task, so prompt and generation routing can be compared.

## Verification

`phase4/tests/test_moe_capture.py`. A tiny random-weight qwen3moe GGUF with the real Qwen tokenizer runs on CPU.
Then:
- the captured ids agree with a numpy router applied to the captured FFN inputs (≥ 97 % of tokens; fp16 inputs
  allow rare ties);
- the gate weights agree within 2e-2;
- the output norms agree within 3 % with the numpy SwiGLU experts;
- after `gguf_prune`, the pruned model (F32, and Q4_K_M) runs and routes only among the kept experts.

## Use on the 35B

- **Cost.** The Q4_K_M is 21 GB and RAM is 15 GiB: with `-ngl 0` and mmap, part of the experts is read from disk at
  each ubatch. Expect slow prompt processing, to be measured. Run it alone, overnight.
- **Restricted layers.** `QWSE_MOE_LAYERS` limits the capture to the layers being studied, for the matcher and HARC.
- **Corpora** (PHASE4_REAP_PLAN.md §2):
  - code in 7 languages;
  - multi-file repositories;
  - tool calls;
  - reasoning traces;
  - Italian, English and Chinese prose;
  - Chinese-comment code;
  - Chinese instructions;
  - about 20k tokens each.
- **Output size.** One record per corpus, about 3.5 MB per 10k tokens for all 40 layers with k = 8; FFN states add
  4 KB per token per layer.
