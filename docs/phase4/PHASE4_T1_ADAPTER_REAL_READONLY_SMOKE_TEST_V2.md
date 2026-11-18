# Phase 4 — gguf_patch adapter: real read-only smoke test V2 (current adapter, same expert) (2026-11-18)

- **Authorised by the owner on 2026-11-18 (priority B):** repeat the single-expert real check with the current
  adapter, i.e. after the 12 corrections of 2026-11-17 and the optional row cache.
- **Same expert only:** layer 30, expert 86. At most 64 MiB.
- **Not done:** F-B was not applied; no variant, conversion, inference or second expert; no weight stored.

## 1. What was verified, and by what kind of test

| kind | what | where |
|---|---|---|
| synthetic | 19/19 adapter tests (mapping, integrity, Range/Content-Range refusal including a server answering 200 with the whole file, efficiency, F-B arithmetic, λ = 0, I0) and 11/11 `gguf_patch` tests | PHASE4_GGUF_PATCH_ADAPTER §3, §6–§9 |
| **real smoke test V2** (this document) | one expert of the real checkpoints, read with adapter sha256 `33111ac7…`, compared with L3's recorded hashes and with an independent read | §2–§4 |
| not validated | everything beyond this one expert: other layers, experts and shards; behaviour over a full build (thousands of reads, network errors, rate limits, throughput); F-B and Q8_0 on real data | §5 |

## 2. Method

- **Script:** `analysis/phase4/t1_adapter_real_smoke_v2.py` (sha256 `f187671d…`).
  - It is a copy of the first smoke script. Only the output paths, the selection file, a no-overwrite guard and two
    extra records (adapter sha256, header accounting) differ.
- **Result:** `analysis/phase4/t1_adapter_smoke/report_v2.json` (sha256 `984eaa00…`). The first report is untouched.
- **Sample file:** `analysis/phase4/t1_adapter_smoke/SELECTION_V2.md` (sha256 `7599a7da…`), written before the read.
- **Qwen3.6:** `Qwen/Qwen3.6-35B-A3B@345d467b117d1fd5eda9b879a5988de9ae5f47a7`.
  - The adapter's `HubRange` was limited to the two shards that hold layer 30's experts.
  - Their identity was re-checked by HEAD without body: `X-Linked-Etag` and `X-Linked-Size` equal the saved LFS oid
    and size for both shards.
- **AgentWorld:** `@60d2b0434a53d2e62a7c00a489586815d94ebffb`, the verified local copy, through `LocalFiles`.
- **Independent path:** offsets from the inspector arch JSON (Qwen3.6) or `tensorio.header_local` (AgentWorld),
  `urllib` with its own Range/Content-Range/Content-Length checks, and a separate BF16 decoder.
- Run: 11.8 s, in a `MemoryMax=2G` scope.

## 3. Requests and bytes [V]

| request (Qwen3.6, adapter) | HTTP | Content-Range | bytes requested = received |
|---|---|---|---:|
| shard 00020 header length | 206 | `bytes 0-7/3409971072` | 8 |
| shard 00020 header JSON | 206 | `bytes 8-1919/3409971072` | 1 912 |
| shard 00021 header length | 206 | `bytes 0-7/1633331744` | 8 |
| shard 00021 header JSON | 206 | `bytes 8-4895/1633331744` | 4 888 |
| gate_up_proj[86] | 206 | `bytes 1031800704-1035995007/3409971072` | 4 194 304 |
| down_proj[86] | 206 | `bytes 1262114336-1264211487/1633331744` | 2 097 152 |

- The final host after the redirect was `us.aws.cdn.hf.co` for every request.
- The independent read repeated the two row ranges with the same Content-Range.
- **Network total: 12 589 728 bytes (12.0 MiB of the 64 MiB cap).** The adapter's new header accounting reports
  6 816 header bytes, equal to the four header requests above.
- AgentWorld locally: 6 291 456 bytes of rows by each path, and 93 200 header bytes for its 21 shards (strict
  parser: no duplicate keys, integer shapes and offsets).
- No full shard or checkpoint was transferred. No response other than an exact 206 occurred. The refusal of a
  full 200 response is proven by the synthetic test, since it cannot be provoked safely on the real server.

## 4. Comparisons [V]

All 16 checks are equal, the same as in the first smoke test:

| check | result |
|---|---|
| raw sha256 of Qwen3.6 `gate_up_proj[86]` and `down_proj[86]` = L3's recorded hashes (identical representation: raw BF16 bytes of the row) | equal, equal |
| raw sha256 of AgentWorld `gate_up_proj[86]` and `down_proj[86]` = L3 | equal, equal |
| independent path reads the same byte ranges (Qwen3.6) | equal, equal |
| independent path's raw sha256 = L3 (four rows) | equal × 4 |
| decoded float32 gate, up, down (both models): adapter = independent decode, element for element | equal × 6; shapes [512, 2048], [512, 2048], [2048, 512]; finite; read-only |

**Memory:** tracemalloc peak 34.0 MB during the adapter reads; process maximum RSS 119 MiB.

## 5. Conclusion and limits

- **Classification: verified synthetically, and also on one real sample with the current version (`33111ac7…`).**
- **One expert does not validate the adapter for the T1 build.**
- Not exercised on real data:
  - duplicate detection across all 26 Qwen3.6 shards (only two shards were declared);
  - the optional raw-row cache, which a single read cannot exercise;
  - a long sequence of reads with retries and network failures;
  - F-B and Q8_0.
- C8 and T1-a remain not authorised.
