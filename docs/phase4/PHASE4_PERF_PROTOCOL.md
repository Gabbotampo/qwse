# Phase 4 — performance protocol

No speed claim is assumed from size. REAP removes experts but keeps 8 active per token, so any speed change must
be measured.

## 1. Fixed conditions (recorded in every report)

- **Machine.** Ryzen 7 4800H, Radeon Renoir iGPU, 16 GB DDR4. Kernel, Mesa and GTT limit from `uname -r`,
  `vulkaninfo --summary` and `mem_info_gtt_total`. Mains power, governor `schedutil`.
- **Runtime.**
  - llama.cpp fork at an exact commit (qwse-p3 plus patches), with build flags;
  - Janas at an exact commit;
  - runtime flags fixed per comparison: `-ngl`, `-fa`, KV cache q8_0, threads, `GGML_VK_FA_WG_PER_CORE`,
    Janas `--quality`, `--cache`, `--reply-on`.
- **Inputs.**
  - Fixed prompt files: a code prompt and a prose prompt, each built to the target depth by the same deterministic
    builder.
  - Fixed generation: greedy, 128 tokens decoded after the prompt, no speculation unless the row says so.
- **Idle machine.** `scripts/wait_idle.sh` before each run. No other project job runs. The desktop is idle, as
  the gtt_guard incidents of Phase 3 showed this matters.

## 2. Procedure per variant and context

The contexts are 4k, 8k, 16k and **32k** (reported apart from the others), and 64k if it fits.

1. Cold start: drop nothing from the page cache (an unprivileged run). Start the server and measure the **load
   time** until the health check passes. The sampler records the "load" phase.
2. **Warm-up**: one request of 512 tokens prompt and 16 tokens generated, discarded.
3. **5 repetitions** of: prompt at the target depth, then 128 decoded tokens.

   Recorded per repetition:
   - **TTFT**: client-side wall time from sending the request to the first streamed token;
   - **prefill tok/s**: prompt tokens / prompt time, from server timings (`prompt_ms`) or Janas `input_seconds`;
   - **decode tok/s**: generated tokens / generation time (`predicted_ms`, Janas `output_seconds`);
   - memory by `qwse_p4.memsample.MemSampler` at 0.25 s: system RAM in use, swap in use, GTT in use and server RSS,
     separately for the phases load / warmup / prefill / decode.
4. **Report**: median and min–max over the 5 repetitions for TTFT, prefill and decode; peak and mean memory per
   phase; swap growth over the whole run.
5. **Variability check.** If (max − min) / median exceeds 10 % for decode, the five runs are repeated once and both
   sets are reported. The cause is investigated: thermal throttling, swap, or another process.

## 3. Comparisons

- Same day, same build, alternating variants (A B A B …) for decode, so that drift affects both.
- llama-bench (`-d` depths, `-r 5`) and janas-bench (`--ctx`, `--rounds`) are run in addition, for comparability with
  Phase 3.
- `qwse-context-profiler` parses both into one table.
- A variant meets the speed target only with a median decode ≥ 7 tok/s at 32k, and with no swap growth above
  0.5 GiB during the run.

## 4. Evidence level

All protocol results are level F (full checkpoint) by construction. A speed figure measured on a partial or mini
model is never quoted as a variant's speed.
