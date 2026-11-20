# Phase 4 — rr1 baseline: thinking screen (2026-11-20)

**Run:** original base model only, protocol rr1, unit `qwse-rr1-regr`, suite `think_screen`, 2026-11-20 07:32–09:07.
**This is a baseline measurement, not a variant result.** It is not reason-dev, which is already measured under rr1.

**Identity:**
- model sha256 `17409d9b…` and `model.jns` (`da1fc9d1…`), checked;
- Janas commit `71f65ea`; frozen DEV files checked;
- command (unchanged from T0-a): `bench_quality.py --tasks benchmarks/tasks/humaneval_dev.py --only <25 ids of
  benchmarks/tasks/humaneval_dev_screen_ids.txt> --think --temperature 0.6 --seed 1 --n-predict 4096`.

**rr1 settings:**
- cache 6.1 GiB, `--keep-memory 0.7 --keep-disk 0 --keep 2 --quality high --no-store`, context 32768;
- `JANAS_WARM=0`; a fresh seed copy;
- AC = 1; no foreign application.
- The guard saw "expert cache 6.1 GiB" and no warm loading.

**Result:** `results/rr1_q36_35b_screen/quality_20261120-073207_think_t0.6_s1/` (`summary.json` sha256
`706f5b34…`).

| | rr1 | historical (T0-a, 2026-11-15) |
|---|---:|---:|
| **passed** | **19/25** | 19/25 |
| failed | `he_068`, `he_104`, `he_116`, `he_120`, `he_128`, `he_156` | the same six |
| stopped at the 4096-token limit (reasoning not closed) | the same six | the same six |
| items with a different outcome | **0 of 25** | — |
| items with a different number of generated tokens | 1 of 25 (`he_136`: 3 739 against 3 640, passed in both) | — |
| mean generated tokens per item (reasoning + answer) | 1 688 | 1 684 |
| total generated, mean decode | 42 197 tokens, 7.94 tok/s | — |
| wall time | 5 687 s | 5 923 s |
| system RAM in use, peak | 13.61 GiB | 14.49 GiB |
| system swap growth | 0.08 GiB | 0.56 GiB |
| MemAvailable minimum (guard) | 1.62 GiB | — |
| cgroup `memory.peak` / `memory.swap.peak` | 9.08 GiB / 0.00 GiB | — |
| Janas RSS / PSS / SwapPss / VmSwap (one process) | 8.65 / 8.65 / 0.00 / 0.00 GiB | RSS 8.17 GiB |
| whole command PSS | 8.67 GiB | — |
| CPU Tctl mean / max, frequency | 97.5 / 105.1 °C, 3 664 MHz | not recorded |
| exit code, guard | 0, no intervention | 0 |

- Status: **valid**. No missing metrics.
- The harness records generated tokens per item and the limit flag. It does not split reasoning and answer tokens
  for this suite, so that split is not available.
- Thinking integrity: the six items at the limit are exactly those without a closed reasoning block, the same as
  in T0-a.
- Even with sampling at temperature 0.6 and seed 1, 24 of 25 items generated the same number of tokens as in T0-a.
