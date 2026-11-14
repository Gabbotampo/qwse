# Phase 4 — streaming design for large checkpoints

## 1. Two paths

| path | module | input | output | lossless | used for |
|---|---|---|---|---|---|
| **GGUF expert slicing** | `qwse_p4/gguf_prune.py` | a quantised GGUF (e.g. the local Huihui Qwen3.6-35B-A3B abliterated i1-Q4_K_M, 21.16 GB) | a new GGUF with a subset of experts per layer | **yes**: each expert is one contiguous block of bytes, so this is an exact copy | the DEV pruning curve (20–50 %), with no download and no requantisation |
| **BF16 streaming rebuild** | `qwse_p4/stream.py` | BF16 safetensors of target and donor (memory-mapped) | new BF16 safetensors: experts pruned, expert-level interpolation with the donor, routers sliced and/or blended | yes for copies and slices; merges are computed in float32 and rounded to BF16 | the final model and the merge experiments, followed by F16 GGUF, imatrix and Q4_K_M |

Pruning in the GGUF is exact because in llama.cpp's layout the experts are the outermost dimension:
- `ffn_{gate,up,down}_exps` are [n_embd, ffn, n_expert];
- `ffn_gate_inp` is [n_embd, n_expert].

Verified: on Q4_K and Q6_K tensors the sliced bytes are identical to the source rows, and the pruned model runs in
llama.cpp and routes only among the kept experts. Test: `tests/test_moe_capture.py::TestGGUFPruneQuantised`.

## 2. `qwse_p4.stream`

- **Plan, i.e. dry run.** `python -m qwse_p4.stream plan spec.json` reports:
  - tensors by kind (copy, rows, merge_rows, merge_whole);
  - source and output bytes, and the free space measured now;
  - the expert count after pruning;
  - every incompatibility: donor names, shapes or dtypes, non-uniform keep-lists, out-of-range experts, layers
    without a keep-list.

  Nothing is written.
- **Run.**
  - The output directory must not exist.
  - Each output shard mirrors a source shard and is written by `StreamWriter`. Its header is computed from the plan
    first; then the data stream tensor by tensor, in chunks of at most 256 MiB (expert rows are about 4 MiB each).
  - No shard is ever held in RAM.
  - A failed run leaves `<shard>.partial` and a `FAILED` marker, never a file that looks finished.
  - `config.json` gets the new expert count. Tokenizer, chat template, generation config and licence are copied.
  - `STREAM_MANIFEST.json` holds the spec, the plan, the sha256 of every output file and the expert map
    (new index → source index).
- **Verify.** `python -m qwse_p4.stream verify spec.json` checks:
  - file hashes against the manifest;
  - every planned tensor present with the planned shape and dtype;
  - sampled rows equal to the sources, byte for byte for copies, recomputed for merges;
  - byte-for-byte copies of all small tensors.
- **Rollback.** Sources are never opened for writing, so rollback means discarding the output directory. The
  graft tool (`graft.py`) is kept for small row-level edits with a backup of the replaced rows; for 72 GB
  checkpoints the streaming path is used.

## 3. Disk budget

Measured on 2026-11-14. Re-measured by `plan` at run time.

| item | size | where |
|---|---:|---|
| target BF16 (Qwen3.6-35B-A3B, or its abliterated version) | ~71.9 GB | external SSD or ThinkPad, read-only |
| donor BF16 (Qwen-AgentWorld-35B-A3B, abliterated) | ~69.3 GB (no vision tower) | idem |
| output BF16 at REAP 0 / 20 / 30 / 40 / 50 % | 71.9 / 58.7 / 52.1 / 45.5 / 38.9 GB | new directory |
| F16 GGUF intermediate (one at a time) | ≈ output BF16 | temporary |
| Q4_K_M at REAP 0 / 20 / 30 / 40 / 50 % | 21.16 / 17.24 / 15.28 / 13.32 / 11.36 GB (computed from the local GGUF's tensor sizes; the public REAP50 file is 11.37 GB) | models/candidates |
| margin | 5 % of the output | — |
| free now | /home 32 GB, external SSD 41 GB (frees as the ThinkPad archive completes), ThinkPad 293 GB | — |

Consequences:
- The DEV curve is done entirely in GGUF space: about 60 GB for four variants. They are created one or two at a
  time and archived after measurement.
- The BF16 sources do not fit on /home. They go to the external SSD (one model, after the archive frees it) and the
  ThinkPad (the other). The ThinkPad is reached over Wi-Fi at about 4.3 MB/s, so an Ethernet cable is advised:
  reading 70 GB takes about 4.5 h on Wi-Fi.
- Instead of a local copy, the donor's kept experts can be read by HTTP byte range from the Hub at a pinned
  revision (`tensorio.HubReader`, already used by the matcher). This costs one download pass per build.
- A full BF16 rebuild needs the owner's go-ahead once the base is chosen (decision 8).

## 4. Not covered yet

- Converting BF16 safetensors of `qwen3_5_moe` to GGUF needs llama.cpp's `convert_hf_to_gguf.py`, which imports
  torch, not installed. The alternative is a numpy converter for this one architecture, in the style of
  `scripts/convert_dflash_numpy.py`.
- Abliteration of the 35B from BF16 ("our own provenance"): direction finding as in Phase 1. The projection is
  applied in stream as a `merge_whole`-like transform on o_proj / down_proj. To implement.

## 5. Traceability and resumption

Every Phase 4 variant gets its own directory and never reuses another's:
- GGUF variants: `models/phase4/<variant>/`;
- BF16 variants: on the external SSD or the ThinkPad.

The directory holds:

| file | written by | content |
|---|---|---|
| `VARIANT.json` | the queue script, before the run | variant id, parent variant, the full spec (keep-list, λ, router options), git commit of the project and of the llama.cpp fork, command lines |
| `STREAM_MANIFEST.json` or `<file>.prune.json` | `stream` or `gguf_prune` | sha256 of every source file (cached by path, size and mtime), sha256 of every output file, kept and removed expert indices per layer, expert map, REAP scores of all experts |
| `STREAM_PROGRESS.json` | `stream` | completed shards with their sha256, updated atomically after each shard |
| `logs/` | the queue | build, quantise, benchmark logs |
| `results/phase4/<variant>/` | harnesses | per-category results (PHASE4_EVAL_CRITERIA.md §4) |

Rules:
- **No overwrite.** Every writer refuses an existing output (`FileExistsError` / `StreamError`). Baselines (the
  original, E16, E17, the Phase 3 candidates) are only ever read.
- **Atomic files.** GGUF prunes are written as `<file>.partial` and renamed when complete. A failure leaves
  `<file>.partial.failed`. Safetensors shards are written by `StreamWriter`; on failure they leave
  `<shard>.partial` and a `FAILED` marker.
- **Resumption.**
  - `stream.run` with `"resume": true` continues an interrupted run only if its spec is identical, compared by the
    hash of the spec.
  - Shards recorded as done whose sha256 still matches are kept.
  - Partial or unverified shards are renamed aside (`.stale*`, `.unverified`) and rebuilt, never deleted
    silently.
  - Tested: interrupted in the second shard, resumed, the output files are identical to an uninterrupted run.
- **Verification before use.** No variant is benchmarked before its `verify` passes.
