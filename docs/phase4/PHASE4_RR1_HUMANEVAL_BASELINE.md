# Phase 4 — rr1 baseline: HumanEval DEV (2026-11-20)

**Run:** original base model only, under protocol rr1, unit `qwse-rr1-regr`, suite `humaneval_dev`. Authorised by
the owner on 2026-11-20. **This is a baseline measurement, not a variant result.**

**Identity:**
- model `Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf`, sha256 `17409d9b…`, and `model.jns` (`da1fc9d1…`),
  checked before the run;
- Janas commit `71f65ea`;
- frozen DEV files checked (`FROZEN_phase4-dev.sha256`); inputs hashed in
  `results/rr1_q36_35b/regression_inputs.sha256`;
- command (unchanged from T0-a): `bench_quality.py --tasks benchmarks/tasks/humaneval_dev.py --n-predict 1024`,
  greedy, thinking off.

**rr1 settings:**
- `--cache 6.1 --keep-memory 0.7 --keep-disk 0 --keep 2 --quality high --no-store`, context 32768;
- `JANAS_WARM=0`;
- a fresh copy of the seed as `XDG_CACHE_HOME` (`~/QWSE_phase4_state/runs-rr1/humaneval_dev`);
- mains power (AC = 1);
- no foreign application.
- The guard saw the startup line "expert cache 6.1 GiB", without warm loading.

**Result:** `results/rr1_q36_35b_he_dev/quality_20261120-065827/` (`summary.json` sha256 `dbe65d7f…`).

| | rr1 (2026-11-20 06:58–07:28) | historical (T0-a, 2026-11-15) |
|---|---:|---:|
| **passed** | **39/41** | 39/41 |
| failed items | `he_116`, `he_132` | (same) |
| items with a different outcome | **0 of 41** | — |
| stopped by the 1024-token limit | 1 (`he_116`, failed) | — |
| generated tokens, mean decode | 11 794 tokens, 8.0 tok/s | — |
| wall time | 1 795 s | 1 819 s |
| system RAM in use, peak | 13.44 GiB | 12.01 GiB |
| system swap growth | 0.12 GiB | 0.22 GiB |
| MemAvailable minimum (guard) | 1.55 GiB | — |
| cgroup `memory.peak` / `memory.swap.peak` | 8.68 GiB / 0.00 GiB | — |
| Janas RSS / PSS / SwapPss / VmSwap (single process; the group = 1 process) | 8.63 / 8.63 / 0.004 / 0.004 GiB | RSS 7.93 GiB |
| whole command PSS | 8.66 GiB | — |
| CPU Tctl mean / max, mean frequency | 96.5 / 103.9 °C, 3 649 MHz | not recorded |
| exit code, guard | 0, no intervention | 0 |

- Status: **valid**. No missing metrics and no fallbacks.
- The higher RAM and Janas RSS come from the fixed 6.1 GiB cache, against the automatic 5.8 GiB of T0-a.
- The score is identical item for item.
