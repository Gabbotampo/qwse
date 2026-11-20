# Phase 4 — rr1 baseline: zh-dev (2026-11-20)

**Run:** original base model only, protocol rr1, unit `qwse-rr1-regr`, suite `zh_dev`, 2026-11-20 09:10–09:48.
**This is a baseline measurement, not a variant result.**

**Identity:**
- model sha256 `17409d9b…` and `model.jns` (`da1fc9d1…`), checked;
- Janas commit `71f65ea`;
- frozen files checked (`benchmarks/tasks/zh_dev.py`, `scripts/run_zh_dev.sh` in `FROZEN_phase4-dev.sha256`);
- command (unchanged): `scripts/run_zh_dev.sh <model.jns> rr1_q36_35b_zh`:
  - self-test first;
  - sets (a)–(c) greedy without thinking;
  - set (d) greedy with thinking, `--n-predict 3072`.

**rr1 settings:** cache 6.1 GiB, `--keep-memory 0.7 --keep-disk 0 --keep 2 --quality high --no-store`,
`JANAS_WARM=0`, a fresh seed copy, AC = 1, no foreign application. The guard checked **both** server starts (one per
part): "expert cache 6.1 GiB", no warm loading.

**Results:**
- `results/rr1_q36_35b_zh/quality_20261120-091041/` (sets a–c, `summary.json` sha256 `83cbcde7…`);
- `results/rr1_q36_35b_zh/quality_20261120-092659_think/` (set d, `696585e7…`).

| set (5 items each) | rr1 | historical (T0-a) | frozen rule (≥ parent − 1) |
|---|---:|---:|---|
| (a) Chinese prose (`zh_prose`) | 4/5 | 4/5 | — |
| (b) code with Chinese comments (`zh_comment`) | **5/5** | 4/5 | — |
| (c) coding from Chinese instructions (`zh_instr`) | 5/5 | 5/5 | — |
| (d) reasoning on Chinese content, with thinking (`zh_reason`) | 4/5 | 4/5 | — |
| **total** | **18/20** | 17/20 | |
| failed items | `zh_prose_deadlock`, `zh_reason_liars` | + `zh_comment_median` | |
| items with a different outcome | **1 of 20**: `zh_comment_median` (fail → pass) | — | |
| stopped by the token limit | 1 item | — | |
| generated tokens, mean decode | 16 691, 8.21 tok/s | — | |
| wall time | 2 220 s | 3 044 s | |
| system RAM in use, peak | 13.26 GiB | 14.55 GiB | |
| system swap growth | 0.42 GiB | 2.21 GiB | |
| MemAvailable minimum (guard) | 1.73 GiB | — | |
| cgroup `memory.peak` / `memory.swap.peak` | 9.44 GiB / 0.00 GiB | — | |
| Janas RSS / PSS / SwapPss / VmSwap (one process at a time) | 8.57 / 8.57 / 0.00 / 0.00 GiB | RSS 7.66 GiB | |
| CPU Tctl mean / max, frequency | 97.5 / 103.1 °C, 3 688 MHz | not recorded | |
| exit code, guard | 0, no intervention | 0 | |

- Status: **valid**. No missing metrics.
- Test (e) of the frozen criterion, the overlap of zh experts with those of it/en coding, needs a routing capture.
  It is not part of this suite run, so it is **not available**.
- The one changed item (b, `zh_comment_median`) is greedy. Its flip is consistent with the runtime-configuration
  effect documented in PHASE4_BASELINE_REPRODUCIBLE_RERUN §3, the same as code-hard `ch_E4` [I].
