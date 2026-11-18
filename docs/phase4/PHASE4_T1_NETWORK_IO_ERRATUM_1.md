# Phase 4 — Network I/O Erratum 1 for the T1-a specifications (2026-11-18)

- **Applies to:** t1a-spec-v1 (`PHASE4_T1_SPEC_FROZEN.md` §8) and t1a-spec-v2 (`PHASE4_T1_SPEC_V2.md` §5). Both state
  "≈ 16.1 GB of byte-range reads per λ pass".
- **Unchanged:** the specifications, their JSON and their freeze hashes. This erratum records the condition under
  which that figure holds.
- **Basis:** the current code. No real weight was read for this erratum.
  - `gguf_patch.py` (frozen, `5de71db3…`) and `gguf_patch_sources.py` (`33111ac7…`);
  - synthetic read counts;
  - the tensor layouts already recorded: the base GGUF header and the Qwen3.6 inspector JSON.

## 1. Correction

| condition | Qwen3.6 bytes read per λ pass (layers 30–39, 256 experts) | for both λ passes |
|---|---:|---:|
| **adapter row cache off** (default, `row_cache_bytes = 0`) | **26 843 545 600 B = 26.84 GB = 25.00 GiB** | 53.69 GB |
| **adapter row cache on**, budget ≥ 1 GiB for the reference | **16 106 127 360 B = 16.11 GB = 15.00 GiB** | 32.21 GB |

> **The specifications' "≈ 16.1 GB per λ pass" (and "≈ 32 GB" for both) assumes the adapter's row cache is ON.
> Without it, the figure is ≈ 26.8 GB per pass (≈ 53.7 GB for both).**

- GB means 10^9 bytes and GiB 2^30.
- AgentWorld is read from the local disk: the same pattern of reads, no network.

## 2. Derivation [V]

- **Row sizes (BF16):**
  - `gate_up_proj[e]` = 1024 × 2048 × 2 = 4 194 304 B;
  - `down_proj[e]` = 2048 × 512 × 2 = 2 097 152 B;
  - 2560 experts in the band (10 layers × 256).
- **Reads per expert and source, from the code:**
  - `gguf_patch.build` rewrites a layer one tensor at a time, over all 256 experts each. The base GGUF's data
    order for a layer is **down, gate, up**, read from its header (`gguf_patch.parse`, header only, no weights).
  - The adapter keeps only the last expert's `gate_up` row by default, so the gate pass and the up pass each read
    it. That is **2 × gate_up + 1 × down** per expert = 10 485 760 B.
  - With the row cache it is 1 × gate_up + 1 × down = 6 291 456 B.
- **Synthetic counts confirm both:**
  - `test_raw_row_cache_avoids_double_reads_in_a_build`: off = 1.67 × the minimum, on = the minimum, identical
    output;
  - `test_raw_row_cache_with_the_real_tensor_order` (new, down → gate → up order): each row read once, the up pass
    entirely from the cache, identical output.
- **Headers, counted separately by the adapter (`header_bytes`):** all 26 Qwen3.6 shards hold about 131 368 B of
  `8 + header` (from the inspector JSON). The smoke test, with two shards declared, measured 6 816 B. That is
  negligible next to the rows.
- **Cache memory:** one layer of `gate_up` rows = 256 × 4 194 304 = 1 073 741 824 B = **1.00 GiB** of raw bytes,
  plus small per-row Python overhead.
  - In the down → gate → up order the cache first holds down rows; the gate rows evict them, so it never exceeds its
    budget (tested).
  - Only the reference (network) needs it. The donor is local and can stay at 0.
  - The build's memory cap (spec §5: build ≤ 4 GB `MemoryMax`) has to include this 1 GiB if it is used [I].

## 3. Decision status

- **The cache is not enabled automatically.** It stays off by default (`row_cache_bytes = 0`).
- Using it in a future C8 or T1-a build is an explicit decision for the owner. It trades about 1 GiB of RAM for
  about 10.7 GB less network per λ pass.
- C8 itself reads no donor or reference (re-quantisation only), so neither figure applies to it.
- C8 and T1-a remain not authorised.
