# Phase 4 — gguf_patch donor/reference adapter, synthetic tests (2026-11-17)

Authorised by the owner on 2026-11-17 (with Addendum 1, phase B): implement the missing adapter of `gguf_patch`
that reads the AgentWorld and Qwen3.6 tensors, and test it **on synthetic data only**. It closes open item 3 of
t1a-spec-v2 §9.

**Not done:**
- no real weight was read for the tests;
- no real checkpoint or GGUF was opened by the new tests;
- no variant, conversion, inference or benchmark.

**Unchanged:**
- `gguf_patch.py`, frozen in t1a-spec-v1/v2, sha256 `5de71db3…`;
- its 11 tests (`b60f0011…`);
- v1, v2, Addendum 1 and the frozen plan.

The new module only supplies the `.matrix(L, e, m)` objects that `gguf_patch.build()` already expects.

## 1. What was inspected first [V]

- **`gguf_patch.build(spec, out, donor, reference)`** calls `donor.matrix(L, e, m) − reference.matrix(L, e, m)`,
  each float32 [rows, cols] in GGUF row orientation:
  - gate/up [ffn, hidden];
  - down [hidden, ffn];
  - GGUF dims (ggml order) [hidden, ffn, E] and [ffn, hidden, E].
- **The HF layout of AgentWorld, Qwen3.6 and the Qwen3.5 Base** (L1, `analysis/phase4/architectures/*.arch.json`):
  - `model.language_model.layers.{L}.mlp.experts.gate_up_proj` [256, 1024, 2048], BF16, with gate = rows 0–511 and
    up = rows 512–1023;
  - `…experts.down_proj` [256, 2048, 512], BF16;
  - no transposition.
  - The 692 text names are identical across the three. A tensor sits in different shards in each checkpoint (21
    against 26 shards), so the shard is resolved from the headers, never assumed.
- **Existing partial-read code:**
  - `tensorio.HubReader` / `LocalReader` (byte span per row, BF16 decoded exactly);
  - the L1–L3 script's `fetch()`, which requires 206 and the exact length.

## 2. The adapter: `phase4/qwse_p4/gguf_patch_sources.py` (sha256 `07d7fab8…`)

| requirement | how |
|---|---|
| map tensors between the checkpoints | names built from `model.language_model.layers.{L}.mlp.experts.{gate_up_proj,down_proj}`; the shard comes from the parsed headers; an optional `model.safetensors.index.json` must agree with them |
| check names, shapes, sizes | `shapes(L)` requires fused [E, 2F, H] and [E, H, F]; `pair(donor, reference, layers)` requires equal E, F and H; `check_against_gguf(layout, …)` requires the GGUF dims to match |
| missing or duplicate tensors | a missing name raises; a name in two shards raises; an index entry absent from the headers, or pointing to another shard, raises |
| dtype incompatibility | `pair` refuses different dtypes unless `allow_dtype_mismatch=True` is passed explicitly; non-float dtypes are refused |
| precision | BF16, F16 and F32 decoded exactly to float32 (`tensorio.decode`); the arithmetic stays in gguf_patch (float32, as the spec says) |
| NaN or infinite values | checked on every matrix read; raises |
| multi-shard checkpoints | headers of all shards are parsed; each read goes to the tensor's own shard |
| one tensor at a time, no whole checkpoint in RAM | `matrix()` reads **only one expert's row** of the fused tensor (`Ref.row`). gate and up share one read, with only one expert cached; down is a separate read. Each read is capped at 64 MiB by default; one real expert is about 6.3 MB |
| offsets and bounds | headers: length bound (≤ 100 MB and inside the file), valid JSON object, known dtype, non-negative shape, ordered offsets, span = elements × dtype size, end inside the file, no overlap; reads: short reads raise |
| hashes and amounts read | every read is logged: tensor, row, file, byte range, bytes, sha256 of the raw bytes; `bytes_read` is the total |
| explicit failure | every check raises `SourceError` with the reason |
| backends | `LocalFiles` (`os.pread` on local shards) and `HubRange`: HTTP Range on a **40-character pinned revision**, refused unless the answer is 206 with exactly the requested length, so the body of a full-file answer is never read; ranges are checked against the declared file size; its HTTP function is injectable |

## 3. Tests: `phase4/tests/test_gguf_patch_sources.py` (sha256 `2715088f…`), 11/11 pass

- The fixtures are synthetic and built in temporary directories:
  - two-shard fused-MoE safetensors checkpoints (layer 0 in shard 1, layer 1 in shard 2), with an index file, extra
    non-expert tensors, BF16 and F32 variants;
  - a 64-expert layer for the memory test;
  - the synthetic base GGUF of `test_gguf_patch` (Q4_K/Q6_K).
- The tests ran in a `MemoryMax=2G` scope.
- The whole Phase 4 suite (`python -m unittest discover -s tests`) also passes, with the 2 skips it already had.

| group | test | checks |
|---|---|---|
| mapping | `test_names_shapes_and_shards` | every gate/up/down matrix of every expert equals the BF16 values written, across both shards; shapes reported correctly |
| mapping | `test_missing_and_duplicate_tensors` | missing layer; the same tensor in two shards; index pointing to the wrong shard; index naming an absent tensor: all refused |
| mapping | `test_pair_shape_and_dtype_checks` | `pair` accepts matching checkpoints; refuses BF16 against F32 unless explicitly allowed; refuses a hidden-size mismatch; `check_against_gguf` accepts the GGUF and refuses wrong dims |
| integrity | `test_read_hashes_match_the_file_bytes` | each logged sha256 equals the sha256 of the same byte range read independently from the file; `bytes_read` = sum of the log |
| integrity | `test_bad_offsets_truncation_and_malformed_headers` | offsets beyond the file, span mismatch, overlap, unknown dtype, reversed offsets, truncated shard, implausible header length, malformed JSON: all refused |
| integrity | `test_nan_and_inf_are_refused` | a NaN, then an Inf, in one expert: that expert raises, others stay readable |
| integrity | `test_hub_range_backend_with_fake_server` | correct 206 reads give exact values; a server ignoring Range (200, full length) is refused **without reading the body**; short body, a range beyond the declared size and an unpinned revision are refused |
| efficiency | `test_partial_reads_one_expert_at_a_time` | after the headers, exactly two reads per expert (gate_up row, down row) of the exact row sizes; gate then up read once; no read ≥ shard size / E; header reads small; the per-read cap is enforced |
| efficiency | `test_memory_stays_per_expert` | 64-expert layer: peak Python allocation (tracemalloc) under 1/8 of the layer in float32 and under 6 expert rows; `bytes_read` exactly 8 experts' rows |
| formula | `test_formula_lambda_half_and_one` | through `gguf_patch.build` with the adapter as donor and reference: for λ 0.5 and 1.0, every output expert's Q8_0 bytes equal Q8_0(deq(W_base) + λ·(W_AW − W_Q36)), computed independently from the written BF16 values; `verify` ok |
| formula | `test_lambda_zero_returns_the_starting_weight` | λ = 0 gives exactly deq(W_base) for gate/up/down; the I0 build (no operation) with sources attached is byte-identical to the base |

The first run found two errors in the **tests**:
- the header-rewrite helper assumed a fixed header length;
- the memory test's 4-expert fixture was too small for its ratio.

A third problem made the module fail to import under `unittest discover`. The adapter needed no change for any of
them; all three were fixed in the tests.

## 4. Limits

- **Synthetic level only (S).** Tiny shapes (E = 4 or 64, F = H = 256), BF16 and F32. No real checkpoint, no real
  Hub request: the Hub backend was tested with a fake HTTP function.
- Before a real build, the adapter's first use would be a one-expert read-only check against the existing L3 data:
  the sha256 of the same Qwen3.6 and AgentWorld rows are in `analysis/phase4/agentworld_base_l1l3/l3_report.json`.
  That needs authorisation.
- λ = 0 through `delta` re-encodes in Q8_0 (C8-like). The byte-identical λ = 0 control remains I0 (no operation),
  as the spec defines.
- Memory figures are Python allocations (tracemalloc), not process RSS.

## 5. State after this work

- t1a-spec-v2 open items:
  - 1 and 2 are closed by Addendum 1;
  - 3 is done at synthetic level by this adapter.
- **C8 and T1-a remain not authorised.** Each needs a new explicit authorisation, with the disk re-check required by
  S1.

## 6. Changes of 2026-11-17 22:40 (before the real read-only smoke test)

The owner's priority A required checking `Content-Range` on every HTTP answer. The adapter did not do that, so it was
fixed first. Adapter sha256 after this change: `df8c276e…`; tests: `aa2f9e5f…`.

| defect | fix | new test |
|---|---|---|
| `HubRange` accepted any 206 with the right `Content-Length`, without checking `Content-Range` | it now requires `Content-Range: bytes a-(b-1)/size`, exactly the requested range and the declared file size | `test_hub_range_content_range_encoding_and_errors`: shifted range, wrong total, missing header, wrong length, gzip; the body is never read |
| a compressed answer would be read raw and its length misjudged | it sends `Accept-Encoding: identity` and refuses any `Content-Encoding` other than identity | same test |
| network exceptions escaped as `requests` errors | they become `SourceError` with the cause | same test (connection error) |
| an undeclared file gave a `KeyError`; an empty range built an invalid `Range` header; the revision was checked for length only | each is an explicit `SourceError`; the revision must be 40 lowercase hex characters | same test |
| a tensor with 0 experts caused a division by zero | `Ref.row` refuses it | `test_zero_expert_tensor_is_refused` |
| arrays returned by `matrix()` were writable views of the cached expert | they are read-only | `test_returned_arrays_are_read_only_and_inputs_untouched`, which also checks that input files are unchanged after reads |
| — | every HTTP request is recorded in `HubRange.http_log` (status, Content-Range, Content-Length, final host, bytes) | same test |

- One existing test's fake server was made realistic: it now sends `Content-Range` as the Hub does. Its assertions
  are unchanged; none was removed or relaxed.
- Adapter tests: **14/14**.
- Whole Phase 4 suite: OK, with 2 skips, both pre-existing and both needing real network data
  (`QWSE_REAL_TESTS=1`, not authorised): `test_stream.TestGraftReal` and `test_stream.TestStreamReal`.

## 7. Technical review of 2026-11-17 (autonomous session, priority C)

Reviewed areas:
- header and index parsing; name and shape association; multi-shard reads; offsets;
- HTTP Range and the redirect to the Hub CDN; pinned revisions; truncation; network errors;
- dtypes; precision; NaN and infinite values;
- resource handling; one tensor at a time; exceptions; writes to inputs; accidental full loads.

Five defects were found. Each was **reproduced first by a new synthetic test that failed**, then fixed in the adapter
only.

| defect | effect before | fix | test |
|---|---|---|---|
| shape entries were passed through `int()` | `5.7` silently became `5` and `"3"` was accepted, so a malformed header could be read with the wrong geometry | shapes and offsets must be JSON integers (not floats, strings or booleans) | `test_header_strictness_review_2026_11_17` |
| float offsets were accepted | a later `TypeError` in `os.pread`, not an explicit error | same | same |
| a key repeated in one header was resolved silently, last wins (Python `json`) | an ambiguous tensor could be read from the wrong span | `object_pairs_hook` refuses duplicate keys | same |
| `np.prod(…, dtype=int64)` | a huge shape could overflow and pass the size check | exact `math.prod` | same (shape [2^40, 2^40, 2^40]) |
| the non-float dtype check ran after the row was read and logged | wasted reads and a misleading log entry | checked before any byte is read | `test_non_float_dtype_refused_before_reading` |
| header reads were not counted | `bytes_read` covered expert rows only | `header_bytes` and `header_log` per shard; `header_bytes + bytes_read` = every byte read | `test_header_bytes_are_accounted` |

**Checked and found correct** (no change):
- every HTTP answer other than an exact 206 is refused before its body is read: 200 (whole file), wrong or missing
  Content-Range, wrong length, compressed body, multipart (no Content-Range);
- the redirect to the CDN keeps the Range header: verified on real data in the smoke test, with final host
  `us.aws.cdn.hf.co`;
- file descriptors and responses are closed in `finally`; inputs are opened read-only, and the unchanged mtime and
  sha256 of inputs after reads are tested;
- returned arrays are read-only;
- reads are row-sized, with a per-read cap;
- BF16, F16 and F32 decoding is exact;
- non-finite values are refused.

**Verification:**

| check | result |
|---|---|
| adapter tests | **17/17** (the 11 original + 3 of the 22:40 hardening + 3 of this review); none removed or relaxed |
| `gguf_patch` tests (frozen tool) | 11/11 |
| both suites with `python -X dev` and ResourceWarning as error | no warning |
| whole Phase 4 suite | OK, 2 skips, both pre-existing: `test_stream.TestGraftReal` and `test_stream.TestStreamReal`, which need `QWSE_REAL_TESTS=1` (real network data, not authorised) |
| static checks | `py_compile` OK, no unused imports (AST check). The project defines no linter configuration, and `pyflakes`/`ruff` are not installed (nothing installed) |
| new strict parser on the **real** AgentWorld headers, headers only, local, no weight byte read | 21 shards, 693 tensors, 93 200 header bytes; the 693-entry index is consistent; layers 30 and 39 give the expected shapes |

- Adapter sha256 after the review: `c638acab…`; tests: `3ec36353…`.
- `gguf_patch.py` is unchanged (`5de71db3…`).
- The real smoke test (PHASE4_T1_ADAPTER_REAL_READONLY_SMOKE_TEST) ran with the earlier `df8c276e…`. The review's
  changes are stricter header validation, a dtype check moved earlier and byte accounting; the row-reading path is
  unchanged. Re-reading real weights with the new version was not done: it is not authorised.

## 8. Supplementary pre-build finding (2026-11-17): double reads in a real build, and an optional raw-row cache

**Finding [V, synthetic count].**
- `gguf_patch.build` (frozen) rewrites a layer one tensor at a time: first `ffn_gate_exps` for all experts, then
  `ffn_up_exps` for all experts.
- The adapter cached only the last expert, so **every `gate_up_proj` row was read twice per source**: once for the
  gate pass, once for the up pass.
- A synthetic build read 2 621 440 bytes per source against a minimum of 1 572 864, i.e. **1.67×**.
- For the real T1-a band that is **≈ 26.8 GB of Qwen3.6 byte-range reads per λ pass**: 2560 experts × (2 × 4 MiB
  + 2 MiB). t1a-spec-v1/v2 §8/§5 state **≈ 16.1 GB**, which is the minimum.
- The frozen specifications are not edited. This understatement is recorded here, for a future erratum if the
  owner wants one.

**Optional fix in the adapter only:**
- `ExpertSafetensors(..., row_cache_bytes=N)`, an LRU of **raw** rows (bytes as read, never written to disk).
- Default **0 = off**, so the behaviour is unchanged unless asked for.
- With N ≥ one layer of `gate_up` rows (256 × 4 MiB = **1 GiB** per source), each row is read once: ≈ 16.1 GB per
  λ pass, as the specification says. That costs about 1 GiB more RAM for that source.
- Only the reference (network) needs it. The donor is local, so re-reading costs disk time only. The build's
  4 GB `MemoryMax` (spec §5) leaves room for one 1 GiB cache [I]. Whether to use it is a build-time decision for
  the owner.

| test | checks |
|---|---|
| `test_raw_row_cache_avoids_double_reads_in_a_build` | a full `gguf_patch.build` with the cache off and on: identical output sha256; off = the old 1.67× reads; on = each row read exactly once; the up pass served from the cache; budget respected |
| `test_raw_row_cache_respects_its_budget` | LRU eviction keeps the held bytes ≤ the budget; hits are counted; the values are correct after a hit |

- Adapter tests **19/19** and `gguf_patch` 11/11 (with `-X dev`, no warnings).
- Whole Phase 4 suite OK, with the same 2 pre-existing network skips.
- Adapter sha256 `33111ac7…`; tests `1e0f33d2…`.

## 9. Corrections of 2026-11-17 22:57

- §7 and §8 first carried the date 2026-11-18. The work was done on 2026-11-17 between 22:40 and 22:55, and the
  dates are corrected.
- The test `test_header_strictness_review_2026_11_18` was renamed `…_2026_11_17`. Its content is unchanged.
- Current sha256: adapter `33111ac7…`, unchanged; tests `c64ab807…`, previously `1e0f33d2…` because of the rename.
- 19/19 adapter tests pass.

## 10. 2026-11-18: one more synthetic test (real tensor order)

- `test_raw_row_cache_with_the_real_tensor_order`: the real base stores each layer as down → gate → up. With that
  order and a one-layer budget, each row is read once, the up pass comes from the cache, the output is identical,
  and the budget is respected.
- Adapter tests: **20/20**; adapter unchanged (`33111ac7…`). See PHASE4_T1_NETWORK_IO_ERRATUM_1.md.
