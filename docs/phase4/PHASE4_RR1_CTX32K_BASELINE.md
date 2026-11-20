# Phase 4 — rr1 baseline: ctx32k-dev-v2 (2026-11-20)

**Run:** original base model only, protocol rr1, unit `qwse-rr1-regr`, suite `ctx32k_dev_v2`, 2026-11-20 10:43–11:32.
**This is a baseline measurement, not a variant result.**

**Identity:**
- model sha256 `17409d9b…` and `model.jns` (`da1fc9d1…`), checked;
- Janas commit `71f65ea`;
- `FROZEN_ctx32k-dev-v2.sha256` checked.
- **Command:** `scripts/rr1_ctx32k_v2.sh`. Its self-check and token-count block is **identical** to the frozen
  `scripts/run_ctx32k_dev_v2.sh` (checked with `diff`):
  - the base GGUF's own tokenizer, the same as the official Qwen3.6 tokenizer on these prompts;
  - refusal to run if prompt + 2048 > 32768;
  - then the 3 items greedy, thinking off, `n_predict` 2048, context 32768.
  - The only change is the client HTTP timeout, 7200 s instead of 1800 s, set by a wrapper exactly as in the
    successful run of 2026-11-16. No frozen file changes.

**rr1 settings:** cache 6.1 GiB, `--keep-memory 0.7 --keep-disk 0 --keep 2 --quality high --no-store`,
`JANAS_WARM=0`, a fresh seed copy, AC = 1, no foreign application. The guard saw "expert cache 6.1 GiB" and no warm
loading.

**Result:** `results/rr1_q36_35b_ctx32k_v2/quality_20261120-104331/` (`summary.json` sha256 `95775e94…`); token count
`ctx32k_v2_tokens.json` (`36e7a187…`).

| item (needle depth) | prompt tokens (official tokenizer) | passed rr1 / historical | prefill tok/s rr1 | generated tokens rr1 / historical | decode tok/s rr1 |
|---|---:|---|---:|---:|---:|
| ctx32k2_d10 (10.4 %) | 29 743 | yes / yes | 31.7 | 117 / 117 | 7.97 |
| ctx32k2_d50 (49 %) | 29 816 | yes / yes | 31.8 | 116 / 116 | 6.95 |
| ctx32k2_d90 (90.2 %) | 29 607 | yes / yes | 31.8 | 116 / 116 | 8.01 |
| **total** | | **3/3** / 3/3 (rule: ≥ 2 of 3) | | | |

The token counts are identical to the 2026-11-16 count. No item reached the output limit, and there were no
timeouts.

| | rr1 | historical (second attempt, 2026-11-16) |
|---|---:|---:|
| wall time | **2 905 s** | 6 134 s (the first attempt, 1 826 s, ended on the client timeout) |
| prefill (Janas usage, per item) | 31.7–31.8 tok/s | 11.4 / 10.8 tok/s on d50 / d90 (d10 reported 0 prompt tokens) |
| system RAM in use, peak | 13.72 GiB | 12.40 GiB |
| system swap growth | 0.32 GiB | 1.64 GiB |
| MemAvailable minimum (guard) | 1.64 GiB | — |
| cgroup `memory.peak` / `memory.swap.peak` | 9.41 GiB / 0.16 GiB | — |
| Janas RSS / PSS / SwapPss / VmSwap | 9.36 / 9.36 / 0.04 / 0.04 GiB | RSS 8.23 GiB (sampled peak) |
| CPU Tctl mean / max, frequency | 100.1 / 106.6 °C, 3 176 MHz | not recorded |
| exit code, guard | 0, no intervention | 0 |

- Status: **valid**.
- This is the only rr1 suite in which Janas used a little swap of its own: SwapPss and VmSwap 0.04 GiB, cgroup
  swap peak 0.16 GiB. That is the largest Janas footprint seen under rr1 (RSS 9.36 GiB, KV cache for 30k tokens).
- **Observation [I]:** under rr1, reading a ~29.8k-token prompt took about 31.7 tok/s, close to janas-bench's
  34.7. The 2026-11-16 server run read at about 11 tok/s and needed the longer timeout. The protocol's differences
  are the plausible cause: no background warm loading of experts competing for disk and CPU, and no
  disk-kept conversation states being written (`--keep-disk 0`). This is not proven by a controlled test.
