# Phase 4 — technical design and executive roadmap

## 1. Tools

Package `phase4/qwse_p4`, tests in `phase4/tests`.
- **Dependencies:** numpy, requests, and the gguf-py of the project's llama.cpp. No PyTorch.
- **Run the tests:** `cd phase4 && python -m unittest discover -s tests -v`. 28 tests pass (synthetic, real tensors with `QWSE_REAL_TESTS=1`, real llama.cpp runs).

| tool | module | status | what it does |
|---|---|---|---|
| qwse-architecture-inspector | `inspector.py` | **working**, used on 12 Hub models | Architecture from `config.json` plus safetensors headers read by HTTP range (no weights). Also local GGUF. Gives roles of tensors (router, experts, shared expert, linear and full attention, MTP, vision), parameters by role, tokenizer and template flags, and a dimensional compatibility class (1–4). Output in JSON and Markdown. |
| tensor I/O | `tensorio.py`, `safetensors_io.py` | **working**, tested | One tensor, or one expert row of a fused tensor: memory-mapped locally, or one byte range from the Hub. Exact BF16 decode and round-to-nearest-even encode. A safetensors writer that refuses to overwrite. |
| qwse-expert-matcher | `matcher.py` | **working**, used on 3 real pairs | Weight cosine, relative difference, task-vector cosine against a parent, output cosine on probe inputs, and index alignment (does the best match have the same index?). Analysis only. |
| qwse-expert-graft | `graft.py` | **prototype**, tested on synthetic checkpoints only | Plan in JSON, then static check, apply, report and rollback. Transforms: replace, interpolate (T + λ(D − P)), low-rank SVD, projection. Output always goes to a new directory: unchanged shards are symlinked, changed shards are written new. Hashes before and after each op, a backup of the replaced rows, and a rollback verified bit for bit. |
| qwse-expert-profiler / router-analyzer | `router.py` | **prototype**, tested | Standard routing record (npz) and a numpy reference router. Gives frequency, mean gate, mass, REAP saliency, entropy, load spread, unused experts, task specificity (KL and share), pruning simulation, router agreement, and HARC calibration (base form, conjugate gradient). |
| qwse-context-profiler | `context.py` | **working** (estimates and parsers) | KV and recurrent-state memory per context length against the GTT and RAM limits. Parsers for llama-bench JSONL and janas-bench tables. |
| qwse-language-pruner | `langprune.py` | **prototype**, analysis only | Selectivity per corpus, removal candidates that must be unremarkable on code and reasoning, and agreement between independent statistics. Never removes anything. |
| qwse-stream | `stream.py` | **working**, tested on synthetic checkpoints and on real Qwen3.6/AgentWorld tensors | BF16 streaming prune and expert-level merge into a new directory: dry-run plan with space check, streaming writer, manifest, verification (PHASE4_STREAMING_DESIGN.md). |
| qwse-gguf-prune | `gguf_prune.py` | **working**, tested on F32 and Q4_K_M GGUFs run by llama.cpp | Lossless expert slicing on quantised GGUFs, for the DEV pruning curve. |
| REAP selection | `reap.py` | **working**, tested | Per-corpus REAP saliency × frequency, max over corpora, protected corpora pin their top experts; writes a keep-list for stream or gguf_prune. |
| routing capture | `moe_capture.py` + C++ `llama-qwse-moe` | **working**, verified end to end against numpy on a tiny qwen3moe | Selected experts, gate weights, expert output norms, optional FFN inputs (PHASE4_ROUTING_CAPTURE.md). |

## 2. Missing pieces

To be built in Phase 4 proper, in this order:

1. ~~Capture of FFN-input states and router outputs~~: **done** (`llama-qwse-moe`, 2026-11-14). Originally:
   capture of FFN-input states and router outputs for `qwen35moe` at chosen layers.
   - Extend the project's `llama-qwse-hidden` tool (llama.cpp fork, patches 0003/0004) with a `--moe` mode that writes the routing record. Gate weights and selected ids come from the `ffn_moe_*` graph tensors; expert output norms come from `ffn_moe_down`.
   - Alternatively, use Janas's own instrumentation if it exposes routing; check before building.
2. **Corpora for profiling** (§5.3 of the brief):
   - coding in several languages;
   - multi-file and repository work;
   - terminal and tool calling;
   - reasoning traces;
   - Italian and English prose;
   - kept apart from every held-out suite.

   Built from the existing DEV material and the calibration traces, with hashes in a manifest.
3. **Streaming merge for a 72 GB BF16 checkpoint**: shard by shard, one fused expert tensor at a time (≈ 1 GiB per layer per tensor). The output goes to the ThinkPad archive disk or the external SSD.
4. **MoE quantisation path**:
   - BF16 → F16 GGUF → imatrix → Q4_K_M with per-tensor pins (as in Phases 2–3);
   - then `gguf2jns` for Janas.
5. **Thinking and uncensored admission tests** (PHASE4_MODEL_CANDIDATES §3).

## 3. Executive roadmap

Starts when Phase 3 ends; each step gates the next.

| # | step | output | gate |
|---|---|---|---|
| 0 | Phase 3 composite of Qwen3.5-9B and Qwen3.6-35B-A3B (running), Janas GPU benchmark | composite, tokens/s at 32k | the frozen rule picks the base, or reports that neither qualifies |
| 1 | Admission tests (thinking, refusals, licence files) on the chosen base and on the donor (AgentWorld abliterated) | report | pass, or replace the checkpoint |
| 2 | Routing capture (tool), profiling corpora, routing records for base and donor | npz records, router report | statistics stable between two corpus halves |
| 3 | Pruning curve: REAP saliency, then 25 / 40 / 50 % of experts removed (per layer, protected sets for code, reasoning, Italian), DEV composite and KLD at each point | curve | choose the largest cut within −1 task on DEV and the fit-in-RAM target |
| 4 | Expert-level merge with AgentWorld (λ ∈ {0.15, 0.3, 0.5} on DEV), then HARC calibration if routing agreement drops | variants | DEV improvement over step 3 |
| 5 | Steering and SAE features (Qwen-Scope for Qwen3.5-35B-A3B; check the reconstruction error on 3.6 first) | optional variant | causal effect on DEV, else skip |
| 6 | Quantisation formats, Janas conversion, speed at 4k–32k (context profiler) | final file | ≥ 7 tokens/s at 32k |
| 7 | One held-out validation: composite, languages, refusals, thinking | result | composite ≥ 101 = goal met |
| 8 | Name `qwen3.6-QWSE-E18-35b-a3b` (or as the base dictates), install, publish to the private repositories | release | owner's decision |
