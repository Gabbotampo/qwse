# Phase 4 — code-hard-v1 (coding DEV suite, frozen 2026-11-16)

The owner chose option (b) on 2026-11-16. The +30 % coding target stays a Phase 4 goal, and no frozen coding suite
has the headroom for it on the base (PHASE4_T0C2_T0B §5), so a new, independent, harder coding suite was written.
It is measured separately from agent-dev-24-v1: none of its items are agent-dev tasks.

## Families (24 DEV items; the held-out split has the same counts)

| family | items | what it asks | automatic check |
|---|---:|---|---|
| A spec | 5 | implement an evaluator for an **invented** infix language; the operators, their meaning (including floor/trunc division and remainder variants), precedence and associativity are drawn per item | 28 expressions from the reference evaluator + malformed and zero-division cases |
| B format | 5 | implement `parse` and `dump` for an **invented** record format; separator, field marker, escape character, list delimiter and boolean words are drawn per item | exact canonical output, round trips, error cases |
| C debug | 5 | a 20–35-line function or class with **two** injected bugs and the failing test output; return the fixed code | full test suite; the quoted buggy code must fail |
| D trace | 4 | predict what a generated program returns for three inputs (code comprehension) | exact answer `ANSWER: [r1, r2, r3]` |
| E multifile | 5 | a three-module package and a change request (sales tax by category, or volume discount plus coupons) that must be implemented consistently in several files | hidden tests on the patched package; the untouched package must fail |

- The languages, formats, programs and change parameters are generated per item by
  `benchmarks/tasks/code_hard_gen.py`, so the items cannot exist in pre-training data or in other benchmarks.
- The debug pools are disjoint:
  - DEV: Frac, wrap, LRU, split_csv (this seed uses Frac, LRU and split_csv);
  - held-out: roman, next_permutation, bounds, shortest_paths.
- Written by the AI assistant (Claude, Anthropic) for this project.

## Protocol and target (fixed before the baseline)

- **Run:** `scripts/run_code_hard_baseline.sh` → `bench_quality.py`, greedy, thinking off, `n_predict` 4096,
  context 32 768, one attempt per item, Janas runtime with the composite settings.
- **Score:** items passed / 24.
- **Target:** `ceil(1.3 × base) / 24`. If that exceeds 24 (a base of 19 or more), the +30 % cannot be measured on
  this suite. That is reported and a revision is proposed before use; the metric is not changed afterwards.
- **Held-out:** `code-hard-heldout-v1` is generated from a 128-bit secret seed kept only in the unpublished
  `benchmarks/sealed/`, and is run only for the final confirmation.

## Checks before freezing (`benchmarks/tasks/check_code_hard.py`, run in a memory-capped scope)

- Every reference passes its tests in the benchmark sandbox, on both splits.
- The buggy code quoted in every debug prompt fails, and the untouched package of every multi-file item fails.
- Every planned single bug of the debug pools is detected by its tests on its own. One LRU bug (eviction on update)
  was not detected at first, and a test was added.
- Trace answers match their rubric; wrong answers do not.
- No prompt is shared between DEV and held-out, and the debug functions are disjoint.
- 0 shared 13-word windows with 32 benchmark and calibration texts. The answer-format sentences were reworded,
  because the coding-v1/v2 wording matched.
- Manual review: the A and B prompts lost their Markdown layout to a dedent problem (fixed), and `|` was removed
  from the operator symbols because it broke the table.

## Freeze (`FROZEN_code-hard-v1.sha256`)

```
6742758c18e8b43db4fc0e3f520b919b3f3f2b5fc2c825e48af90c81583b1278  benchmarks/tasks/code_hard_manifest.py
75cc06a3242bd61a034c8bfe2597d048073bc8e7058c9c2aca548b6448dd4d09  benchmarks/tasks/code_hard_gen.py
b0f708602df15fa85e473a749a86120688eae4c6cb4da16f5af4203b0bf05059  benchmarks/tasks/code_hard.py
f0d057387232b6c015800d7ea86510cd2a917c82a6542338922752dac2131c02  benchmarks/tasks/code_hard_heldout.py
97c977355030e8ec04095ce318b693e3ead384026fa48a17cb22baf406333df7  benchmarks/tasks/check_code_hard.py
```

- DEV items sha256 `d97669ccf8d152d7…`, held-out items sha256 `542eb897f5209b7e…`; full values in
  `benchmarks/tasks/code_hard_manifest.py`.

## Incident during preparation (2026-11-16, my error)

- **What happened.** The first version of the checker ran the deliberately buggy code inside its own process. One
  injected bug (`next_permutation`) loops forever while growing a list, and the kernel's OOM killer then closed the
  desktop app that hosted the session.
- **Damage.** No data was lost, and the AgentWorld download, in a separate unit, continued.
- **Fixes:**
  - the buggy code now runs in a separate process with `RLIMIT_AS` 1 GiB and a 20 s timeout;
  - every item command starts with `ulimit -v 1048576`;
  - the checks run in `systemd-run --scope` with `MemoryMax=3G` and `MemorySwapMax=0`.
- After these fixes there were no further OOM kills.
