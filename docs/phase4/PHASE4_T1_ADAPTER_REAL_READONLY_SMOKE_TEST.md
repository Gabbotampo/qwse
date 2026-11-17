# Phase 4 — gguf_patch adapter: real read-only smoke test on one expert (2026-11-17)

- **Authorised by the owner on 2026-11-17** (autonomous session, priority A): one real read-only check of
  `phase4/qwse_p4/gguf_patch_sources.py` on a **single** (layer, expert) pair, at most 64 MiB of transfers.
- **Not done:**
  - the F-B formula was not applied to real weights;
  - no variant, GGUF or Janas file, inference or benchmark;
  - no second expert;
  - no weight was stored: the report holds hashes, ranges and sizes only.
- **Conclusion: verified synthetically, and also on one real sample** (details in §5). That is **not** a validation
  for the T1 build.

## 1. Method

| item | value |
|---|---|
| script | `analysis/phase4/t1_adapter_real_smoke.py` (sha256 `14044e6c…`) |
| adapter under test | `gguf_patch_sources.py` sha256 `df8c276e…`, after the Content-Range hardening of the same evening (PHASE4_GGUF_PATCH_ADAPTER §6) |
| result | `analysis/phase4/t1_adapter_smoke/report.json` (sha256 `5da0f4cb…`) |
| Qwen3.6 | `Qwen/Qwen3.6-35B-A3B@345d467b117d1fd5eda9b879a5988de9ae5f47a7`, through the adapter's `HubRange` |
| AgentWorld | `Qwen/Qwen-AgentWorld-35B-A3B@60d2b0434a53d2e62a7c00a489586815d94ebffb`, through the adapter's `LocalFiles` on the verified local copy (35/35 files, PHASE4_T0B_INTEGRITY) |
| run | 7.2 s, in a `MemoryMax=2G` scope |

**Qwen3.6 access:**
- The declared shards were limited to the two that hold layer 30's expert tensors, `model-00020-of-00026` and
  `model-00021-of-00026`.
- Their sizes and LFS oids come from the Hub metadata saved at the pinned revision.
- Their identity was re-checked just before the read by HEAD without body: `X-Linked-Etag` and `X-Linked-Size`
  equal the tree's oid and size for both.
- Every answer had to be status 206, with exactly the requested `Content-Range` (total = file size), the exact
  `Content-Length` and no content encoding. A 64 MiB cap was checked before every request.

**Independent second read of the same byte ranges, by a separate path:**
- offsets from the inspector arch JSON for Qwen3.6, and from `tensorio.header_local` for AgentWorld, not the
  adapter's header parser;
- `urllib` instead of `requests`, with its own Range/Content-Range/Content-Length checks;
- plain file reads locally;
- a separate BF16 decoder.

## 2. Sample (fixed before reading)

- `analysis/phase4/t1_adapter_smoke/SELECTION.md` (sha256 `7d844058…`), written before any new read.
- Rule: the first expert of the L3 sample, in the report's own order, for which L3 recorded the raw-row sha256 of
  both tensors for both models.
- Selected: **layer 30, expert 86**. Tensors:
  - `model.language_model.layers.30.mlp.experts.gate_up_proj[86]`, with gate = rows 0–511 and up = rows 512–1023;
  - `…down_proj[86]`.

## 3. What was read [V]

| source | shard | tensor row | byte range | bytes requested / received | HTTP | raw sha256 |
|---|---|---|---|---|---|---|
| Qwen3.6 (adapter) | 00020-of-00026 | gate_up_proj[86] | 1031800704–1035995008 | 4 194 304 / 4 194 304 | 206, `bytes 1031800704-1035995007/3409971072`, final host `us.aws.cdn.hf.co` | `24cfcdae…700f` |
| Qwen3.6 (adapter) | 00021-of-00026 | down_proj[86] | 1262114336–1264211488 | 2 097 152 / 2 097 152 | 206, `bytes 1262114336-1264211487/1633331744` | `7b811678…00a3` |
| Qwen3.6 (adapter, headers) | 00020 and 00021 | 8-byte lengths + header JSON | 0–8 and 8–1920; 0–8 and 8–4896 | 6 816 in total | 206, exact Content-Range | — |
| Qwen3.6 (independent, urllib) | same | same rows | same ranges | 4 194 304 and 2 097 152 | 206, same Content-Range | equal to the adapter's |
| AgentWorld (adapter, local) | 00016-of-00021 | gate_up_proj[86] | 2508260184–2512454488 | 4 194 304 | — | `c9d35c14…10df` |
| AgentWorld (adapter, local) | 00016-of-00021 | down_proj[86] | 1791034200–1793131352 | 2 097 152 | — | `839c5580…2102` |
| AgentWorld (independent, local) | same | same rows | same | same | — | equal |

- **Network transfer:** 12 589 728 bytes (12.0 MiB, of the 64 MiB cap), i.e. two expert rows and two small headers,
  twice (adapter and independent path). No shard or checkpoint was downloaded.
- AgentWorld was read locally: 6 291 456 bytes by each path.

## 4. Comparisons [V]

| check | result |
|---|---|
| Qwen3.6 gate_up_proj[86] raw sha256 = L3's recorded sha256 (same representation: raw BF16 bytes of row 86) | **equal** |
| Qwen3.6 down_proj[86] raw sha256 = L3 | **equal** |
| AgentWorld gate_up_proj[86] raw sha256 = L3 | **equal** |
| AgentWorld down_proj[86] raw sha256 = L3 | **equal** |
| independent path: same byte ranges as the adapter (Qwen3.6) | **equal** |
| independent path: raw sha256 = L3, all four rows | **equal** |
| decoded float32 gate, up, down (both models): adapter output = independent decode, element for element | **equal** (6/6); shapes [512, 2048], [512, 2048], [2048, 512]; float32; all finite; returned read-only |
| `pair(AgentWorld, Qwen3.6, [30])` | 256 experts, ffn 512, hidden 2048, BF16/BF16 on both |

- Hashes were compared only where the representation is identical: raw BF16 bytes of the same row of the same
  tensor.
- The AgentWorld whole-tensor hashes (`agentworld_band_tensor_sha256.json`) cover a different portion and were not
  compared.
- Decoded hashes are not compared with any earlier report, because no earlier report recorded decoded hashes.

**Memory:**
- tracemalloc peak during the adapter reads: 34.0 MB. This includes parsing the 21 local AgentWorld headers and the
  six float32 matrices.
- Process maximum RSS: 119 MiB.

## 5. Conclusion and limits

**Classification: the adapter is verified synthetically, and also on one real sample.**
- On layer 30, expert 86, the adapter reads exactly the intended byte ranges of the real checkpoints: HubRange for
  Qwen3.6 at its pinned revision, LocalFiles for AgentWorld.
- It returns gate, up and down that equal an independent read bit for bit, and the raw bytes equal the hashes
  recorded by L3.
- HTTP partial content behaved as required through the Hub's redirect to its CDN: 206 and exact Content-Range on
  every request.

**Limits:**
- One expert of one layer, in two of the 26 Qwen3.6 shards. It says nothing about the other experts, layers or
  shards, about the tool's behaviour over a full build (thousands of reads, network errors, rate limits), or about
  throughput.
- Only the shards holding layer 30 were declared to `HubRange`, so duplicate-name detection across all 26 Qwen3.6
  shards was not exercised on real data (it is tested synthetically).
- The F-B arithmetic and the Q8_0 output were not exercised on real data (by instruction).
- **This is not a validation for the T1 build. C8 and T1-a remain not authorised.**

## 6. Repository note

- The script, `SELECTION.md` and `report.json` were included by mistake in commit `6f05112`, the adapter-hardening
  commit, instead of a separate one.
- This document is published in its own commit.
- History was not rewritten.
