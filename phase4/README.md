# QWSE Phase 4 tools

Package `qwse_p4`: numpy, requests and the gguf-py of the project's llama.cpp. No PyTorch.

| module | purpose |
|---|---|
| `inspector.py` | architecture from headers only (Hub by HTTP range, local safetensors, GGUF); compatibility class |
| `tensorio.py`, `safetensors_io.py` | single tensors and expert rows (mmap or Hub byte range); exact BF16 codec; safe writer |
| `matcher.py` | expert similarity between checkpoints (weights, task vectors, outputs, index alignment) |
| `graft.py` | small row-level edits with backup and verified rollback |
| `stream.py` | BF16 streaming prune + expert-level merge, dry run, verify, resume |
| `gguf_prune.py` | lossless expert slicing on quantised GGUFs, full verification |
| `reap.py` | REAP selection with protected corpora; selection comparison |
| `router.py` | routing statistics, pruning simulation, router agreement, HARC (base form) |
| `moe_capture.py` | reader for `llama-qwse-moe` captures; tiny qwen3moe GGUF builder for tests |
| `context.py` | memory model 4k–64k; llama-bench / janas-bench parsers |
| `langprune.py` | language-selectivity analysis (never removes anything) |

Corpora: `corpora/build_calib.py` builds `calib-v1`. The texts stay local; the manifest is published.

## Regression tests

```bash
cd phase4
python -m unittest discover -s tests -v                       # synthetic + runtime tests
QWSE_REAL_TESTS=1 python -m unittest discover -s tests -v     # + real Qwen3.6 / AgentWorld tensors (~200 MB once)
```

| test file | covers | evidence level (PHASE4_EVAL_CRITERIA §1c) |
|---|---|---|
| `test_core.py` | BF16 codec, safetensors I/O, header parsing, inspector roles and classes, matcher (lineage vs unrelated, permutation), graft apply/check/rollback | S |
| `test_router.py` | routing, statistics, REAP saliency, task specificity, pruning simulation, router comparison, HARC (identity and improvement), routing records | S |
| `test_context_lang.py` | KV and recurrent-state memory, benchmark parsers, language pruner protections | S |
| `test_stream.py` | streaming prune and merge, verify (including tampering), plan problems, writer guards, **resume after an interruption** (identical output); real tensors: prune + merge on Qwen3.6/AgentWorld, graft on real rows | S; P with `QWSE_REAL_TESTS=1` |
| `test_reap.py` | selection with protected corpora, rare-but-strong experts, scores and indices kept, selection comparison, selection → stream | S |
| `test_memsample.py` | RAM/GTT/swap/RSS sampler with phases | S (this machine's /proc and sysfs) |
| `test_dev_sets.py` | DEV suites agent-dev-v1, zh-dev-v1, ctx32k-dev-v1 (references pass, initial/buggy/stale code fails, rubric controls), no window shared with calibration, scripted calibration corpora reproducible | S (no model; executed in the benchmark sandbox) |
| `test_moe_capture.py` | `llama-qwse-moe` against a numpy router on a tiny qwen3moe (ids, weights, output norms); `gguf_prune` on F32 and on a 3-layer Q4_K_M with Q4_K and Q6_K expert tensors (every block, metadata, alignment, indices); **no-op prune leaves every tensor and the routing identical** | M (tiny qwen3moe run by llama.cpp) |

Status on 2026-11-14: 40 tests pass with `QWSE_REAL_TESTS=1` (266 s).

Levels: S synthetic, M mini model on the real runtime, P real tensors of a partial checkpoint, F full checkpoint.
No test file here is level F. The only F-level check so far is the structural check of the real 21.2 GB Q4_K_M
(`analysis/phase4/real_q4km_structural_check.json`). The deep check comes after the queues.

## llama.cpp patches

`llama.cpp-patches/0001–0007` apply with `git am` on llama.cpp commit `39febd2ad`. Checked on 2026-11-14: the
patched tree is identical to the project fork, git tree `11139a433fd62347270cbae3be22a66d8d63f027`. Patch 0007 adds
`tools/qwse-moe` (target `llama-qwse-moe`).

Build:

```bash
cmake -B build -DGGML_VULKAN=ON && cmake --build build --target llama-qwse-moe llama-server llama-quantize
```
