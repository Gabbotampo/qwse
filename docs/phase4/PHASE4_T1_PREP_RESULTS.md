# Phase 4 — T1 preparation, results of the authorised activities (2026-11-16)

Owner's authorisation of 2026-11-16 ("Autorizzazioni per la preparazione di T1"). Authorised:
1. the REAP convention correction;
2. verifications V1 and V2, read-only, under one hour;
3. the missing baselines reason-dev-v1 and ctx32k-dev-v2 on the original model;
4. the patch tool on synthetic models only;
5. disk strategy S1.

Not done, because it is not authorised:
- any conversion, GGUF or Janas variant, I0/C8/T1-a on real checkpoints;
- transplant, weight change, REAP, T0-d, inference on modified models;
- held-out runs, moving or deleting files, downloads.

The frozen Phase 4 plan is unchanged (`sha256sum -c FROZEN_phase4-plan.sha256`: 0 mismatches).

Evidence labels: [V] verified, [E] estimate, [I] inference.

---

## 1. REAP convention: corrected

Canonical (owner, 2026-11-16):
- **A: Qwen3.6 → REAP → AgentWorld transplant**;
- **B: Qwen3.6 → AgentWorld transplant → REAP recomputed**.

This equals the frozen PHASE4_REAP_PLAN §4.

| document | change |
|---|---|
| PHASE4_T1_PREPARATION.md §3.9 | the uncertainty note is withdrawn and replaced by the canonical convention; the table already used it; mentions of "transplant first" now say "REAP order B" |
| PHASE4_TRANSPLANT_PROPOSAL.md §8.8 | erratum added; the letters recorded on 2026-11-15 are superseded, and the content of both orders is unchanged |
| frozen files | none changed |

No order is chosen; both remain to be evaluated.

## 2. Read-only verifications V1 and V2 [V]

- Script: `analysis/phase4/t1_v1v2_quant_checks.py`. Report: `analysis/phase4/t1_v1v2_quant_checks/report.json`.
- **Run:** 120 s; 0.25 GB of byte-range reads of official Qwen3.6 slices (revision 345d467b), nothing stored.
  AgentWorld was read locally (read-only, revision 60d2b043). Memory was capped at 3 GB. No model file was written.
- **Sample, fixed in the script:** layers 30–39, 4 experts each (indices (37·L + {0, 64, 128, 192}) mod 256), so
  40 experts and 120 matrices:
  - gate and up are Q4_K in every sample;
  - down is Q6_K in 28 samples (layers 31, 34–39) and Q4_K in 12 (layers 30, 32, 33).
- **These are weight-level measurements with Gaussian probes, not evidence that a capability transfers.**

### V1 — what re-encoding to Q8_0 changes in unmodified values (the C8 control)

| matrix, base type | drift ‖deq(Q8_0(W_b)) − W_b‖ / ‖W_b‖, median [min–max] | for reference: to Q6_K |
|---|---|---|
| gate, Q4_K (40) | 0.0054 [0.0053–0.0063] | 0.0175 |
| up, Q4_K (40) | 0.0054 [0.0053–0.0060] | 0.0175 |
| down, Q4_K (12) | 0.0053 [0.0053–0.0056] | 0.0174 |
| down, Q6_K (28) | 0.0053 [0.0053–0.0055] | 0.0007 |

- Expert output on Gaussian probes after re-encoding all three matrices: cos 1.0000, relative error 0.0092
  [0.0083–0.0097].
- Re-encoding is **not bit-identical** but small: about 0.5 % of the weights' norm.
  - This is 8 % of the λ = 1 change and 16 % of the λ = 0.5 change (V2, "Q8_0 drift / ‖λΔ‖").
  - It is 13 times smaller than the base's own Q4 error (base vs official: 0.073 for gate and up).
- Its functional effect is unmeasured. That is what C8 is for, once a C8 build is authorised.

### V2 — does AgentWorld's Δ survive in layers 30–39? Each matrix is measured on its own

Retention = ⟨R, λΔ⟩/‖λΔ‖², where R is the change that lands in the file. Values are medians [min–max].

| λ | matrix, base type | Δ / base | Q8_0: retention | Q8_0: cos | Q8_0: error | at the base's own type: retention, cos | Q6_K (experimental): cos |
|---|---|---|---|---|---|---|---|
| 0.5 | gate, Q4_K | 0.032 | 1.0001 | 0.973 [0.956–0.983] | 0.24 | 0.085, 0.144 | 0.789 |
| 0.5 | up, Q4_K | 0.033 | 1.0000 | 0.975 [0.960–0.984] | 0.23 | 0.088, 0.150 | 0.801 |
| 0.5 | down, Q4_K | 0.035 | 1.0001 | 0.977 [0.971–0.981] | 0.22 | 0.122, 0.200 | 0.815 |
| 0.5 | down, Q6_K | 0.032 | 0.9997 | 0.973 [0.956–0.984] | 0.24 | 0.973, 0.870 | (base type) |
| 1.0 | gate, Q4_K | 0.064 | 1.0000 | 0.993 [0.989–0.996] | 0.12 | 0.537, 0.557 | 0.930 |
| 1.0 | up, Q4_K | 0.067 | 1.0000 | 0.994 [0.990–0.996] | 0.12 | 0.588, 0.586 | 0.935 |
| 1.0 | down, Q4_K | 0.070 | 1.0000 | 0.994 [0.993–0.995] | 0.11 | 0.645, 0.625 | 0.941 |
| 1.0 | down, Q6_K | 0.064 | 0.9999 | 0.993 [0.988–0.996] | 0.12 | 1.000, 0.962 | (base type) |

Expert output change on Gaussian probes, all three matrices in Q8_0:
- λ 0.5: cos 0.974 with the intended change;
- λ 1.0: cos 0.993.

**Reading [V on the sample]:**
- In layers 30–39, Q8_0 keeps AgentWorld's delta for **gate, up and down alike**: retention 1.000, cos 0.97 at
  λ 0.5 and 0.99 at λ 1.0.
- The down matrices were measured directly, 40 of them with both base types. They are not inferred from gate/up.
- Leaving the base's types unchanged would erase most of the change in the Q4_K matrices: 9–12 % retained at
  λ 0.5, 54–65 % at λ 1.0.
- Q6_K keeps the projection but adds noise, cos 0.79–0.94, so it stays experimental.

**Limits:**
- 4 of 256 experts per layer (1.6 %).
- Gaussian probes, not real activations.
- Only layers 30–39.
- Weight survival, not capability.

Observation [I]: the base's down matrices stored in Q6_K differ from the official weights by 2.7–3.0 %, against
7.3 % for Q4_K matrices. That is consistent with Q6_K's finer grid. Whether abliteration touched any expert is not
determined by this measurement.

## 3. Additional quantisation verification requested (point 6): what is still needed

The owner's request: before proposing Q8_0 for all experts of layers 30–39, check that the results apply to the
other FFN tensors involved, without extending gate/up results to them.
- V2 above measured the down matrices directly, as part of the authorised V2.
- The checks below are **documented only, not run**.

| id | check | why | needs | status |
|---|---|---|---|---|
| Q1 | larger sample in the band: 16 experts per layer (640 experts, about 1 GB of byte-range reads), all three matrices, per-expert tails | 4 experts per layer cannot bound the worst experts | read-only authorisation | not run |
| Q2 | activation-weighted error: expert outputs on real MoE-input states routed to each expert, instead of Gaussian probes | real inputs are not Gaussian; errors could concentrate on the directions that matter | T0-d states (not authorised) | not run |
| Q3 | model-level effect of re-encoding alone: C8 on DEV, plus KLD on nll-v1 against the base | V1 shows a 0.5 % weight drift; only a model run shows its effect | C8 build and evaluation (not authorised) | not run |
| Q4 | model-level fidelity of the patch: KLD and DEV of T1-a against C8 and the base | weight survival is not functional transfer | T1-a (not authorised) | not run |
| Q5 | shared expert (`ffn_*_shexp`: gate/up Q4_K; down Q6_K or Q4_K) | not part of T1-a; needed only for the separate shared-expert arm | read-only, ≤ 3 GB | not run |
| Q6 | router columns (r1 arm) | F32, so no quantisation; a hash check is enough | none | — |
| Q7 | Janas numerics for Q8_0 expert matrices (CPU and GPU kernels; the GPU MoE path for Q8_0 is untiled) | the runtime must compute what the file holds | Janas's own self-checks (`gpu_check`) on Q8_0, then the first variant | not run |
| Q8 | Q6_K, experimental: a functional check before any use | V2: cos 0.79–0.94, i.e. noise added | after Q3/Q4 | not run |

## 4. Missing baselines on the original model

- Unit `qwse-p4t1base` runs `scripts/run_t1prep_baselines.sh`. Before starting, it checks the freezes and the base
  `model.jns` sha256 (`da1fc9d1…`).
- The two runs go one at a time, each after `wait_idle.sh`.
- `t0a_measure.py` records RSS, GTT, swap and wall time.
- Only DEV suites are used.

### 4.1 ctx32k-dev-v2

- **First attempt (21:31–22:02): no result.** The harness's HTTP read timeout of 1800 s per request
  (`LlamaServer.complete` default) expired during the first item: 29 743 prompt tokens plus up to 2048 generated
  took more than 30 minutes on Janas.
- Not a model or protocol failure. Resources stayed safe: RSS peak 7.85 GiB, GTT 7.40 GiB, swap peak 3.26 GiB
  (growth 0.72 GiB).
- **Second attempt** (`scripts/run_ctx32k_v2_retry.sh`, unit `qwse-p4ctx32kretry`) keeps the frozen protocol
  unchanged:
  - frozen items, greedy, thinking off, n_predict 2048, context 32768, frozen scoring;
  - only the client timeout is raised, to 7200 s, by a wrapper, so no frozen file changes.

**Result (second attempt, 2026-11-16 22:23 – 2026-11-17 00:06) [V]: 3/3.** The rule needed ≥ 2 of 3 depths.
Results are in `results/t0a_q36_35b_ctx32k_v2/quality_20261116-222357/` (`summary.json` sha256 `51c2bf81…`).

| item | needle depth | prompt tokens (Janas usage) | prefill tok/s | generated | decode tok/s | pass |
|---|---|---:|---:|---:|---:|---|
| ctx32k2_d10 | 10 % | 0 (*) | — | 117 | 7.34 | yes |
| ctx32k2_d50 | 49 % | 29 816 | 11.4 | 116 | 6.76 | yes |
| ctx32k2_d90 | 90 % | 29 607 | 10.8 | 116 | 7.34 | yes |

- (*) Janas reported 0 uncached prompt tokens for the first request. The count is recorded as given; the prompt
  holds 29 743 tokens by the official tokenizer (`ctx32k_v2_tokens.json`).
- **Memory:** wall 6134 s, about 34 min per item. Janas RSS peak 8.23 GiB, GTT 7.47 GiB, system RAM peak
  12.4 GiB, swap peak 4.51 GiB (growth **1.64 GiB**: above the frozen ≤ 0.5 GiB memory row, as in T0-a).
- **Prefill observation [V, not a speed claim]:** reading a ~29.8k-token prompt through `janas-server` ran at about
  11 tok/s. janas-bench measured 34.5 tok/s prefill at 32k in T0-a. The two measure different things (a server
  request on a cold prompt, against the benchmark's prefill at depth). This explains the first attempt's timeout.
  A variant's ctx32k time and its speed figures must be compared like with like.

### 4.2 reason-dev-v1

- **Runner v1 was wrong, and its run is invalid.** It was stopped with the owner's approval after 1 of 96 attempts
  (22:06–22:18). The run is marked in `results/t0a_q36_35b_reason_dev/INVALID.md`; nothing was deleted.
  - Janas's raw `/v1/completions` returns only the text after `</think>` and drops the reasoning
    (`~/janas/src/server/chat_out.c`, `text_choice`).
  - The runner therefore counted and cut the answer as if it were the thinking: 209 tokens counted, where Janas
    reported 1389 generated.
  - **The T0-a thinking screen is not affected.** It counts unclosed traces by `stopped_by_limit` (finish reason
    or token count) and scores the code after `</think>`, which is exactly the text Janas returns.
- **Runner v2** (`benchmarks/harness/run_reason_dev.py`, frozen in `FROZEN_reason-dev-runner-v2.sha256`; the v1
  freeze is marked superseded):
  - the trace comes from `/v1/chat/completions`: the model's own template, the same as `chatml` with `<think>\n`
    opened, reasoning on, `max_completion_tokens` 4352 counting the reasoning;
  - that route returns `reasoning_content` and `content` apart;
  - closed = an answer was written, or the reply stopped by itself;
  - the cut answers stay raw continuations of `chatml(prompt) + "<think>\n" + first b thinking tokens +
    "\n</think>\n\n"`.
  - Tested with a fake server: natural answers, cuts of exactly 512 tokens, unclosed traces.
- The protocol is otherwise unchanged:
  - REASONING_EFFICIENCY_TRANSFER §9–§10: 48 DEV problems × seeds 1 and 2, temperature 0.6, top-k 20, top-p 0.95,
    budgets 512/1024/2048/4096;
  - the greedy answer after a cut;
  - the DEV items' sha256 asserted (`46a41261…`); held-out never loaded;
  - the token round trip checked exactly on all 48 prompts.
- Queued as unit `qwse-p4reasonv2` (`scripts/run_reason_dev_v2.sh`, tag `t0a_q36_35b_reason_dev_v2`), after the
  ctx32k retry, one at a time, after `wait_idle.sh`.

**Result (2026-11-17 00:10–19:34, runner v2, unit `qwse-p4reasonv2`) [V]:** 96 attempts (48 DEV problems × seeds
1 and 2), exit code 0. Results in `results/t0a_q36_35b_reason_dev_v2/reason_dev.json` (sha256 `2000fb58…`).

| budget b | successes / 96 | problems solved in ≥ 1 seed / 48 | in both seeds | premature answers |
|---|---:|---:|---:|---:|
| 512 | **19** | 11 | 8 | 0 |
| 1024 | **21** | 13 | 8 | 0 |
| 2048 | **24** | 14 | 10 | 0 |
| 4096 | **35** | 22 | 13 | 0 |

Per cell (successes of 8 attempts at b = 512/1024/2048/4096; unclosed traces; mean thinking tokens):

| cell | acc@b | unclosed | mean thinking |
|---|---|---:|---:|
| maths easy | 8/8/8/8 | 0 | 972 |
| maths hard | 4/5/6/7 | 1 | 2173 |
| logic easy | 0/0/0/1 | 7 | 4248 |
| logic hard | 0/0/0/0 | 8 | 4387 |
| deduction easy | 0/0/0/3 | 1 | 4005 |
| deduction hard | 0/0/0/3 | 3 | 3912 |
| planning easy | 0/0/0/4 | 2 | 3639 |
| planning hard | 0/0/0/0 | 8 | 4351 |
| code easy | 0/0/3/3 | 4 | 3134 |
| code hard | 0/0/0/1 | 7 | 4304 |
| debug easy | 6/5/5/5 | 3 | 2201 |
| debug hard | 1/3/2/0 | 8 | 4352 |

Reading:
- **Unclosed traces: 52/96**, all stopped by the generation limit (`finish_reason: length`).
  - The cap is the protocol's: 4096 thinking tokens plus 256 for the answer, 4352 in total. The context (32 768)
    is not the cause: prompts are at most 215 tokens.
  - The traces are not loops: the 8-token repetition rate has a median of 0.18 in unclosed traces, against 0.1 in
    closed ones; 3 of 52 exceed 0.3.
  - On logic, deduction, planning and hard code, the base needs more than 4096 thinking tokens.
- Median thinking: 4351 tokens over all attempts, 1404 over the 33 naturally closed and correct answers.
- Ten closed traces failed because the thinking ended so close to the cap that the answer was cut. That follows the
  protocol and applies equally to every variant (paired comparison).
- **Headroom for the pre-registered rule (REASONING_EFFICIENCY_TRANSFER §10, D(b) ≥ 5 at 2048 and 4096):** the base
  leaves 72 and 61 failed attempts there, so the rule is measurable.
- Many failures are budget-limited rather than wrong. A variant that thinks *shorter* could gain at b ≤ 4096 without
  being better at reasoning in an unlimited setting. Token efficiency is a separate, pre-registered row (B), so the
  two are reported apart.
- The runner's two recorded rules (greedy answer after a cut; a 4352-token shared cap) are part of this baseline.
  Variants must use the same runner (`FROZEN_reason-dev-runner-v2.sha256`).

**Time and memory (`results/t0a_q36_35b/reason_dev_v2.measure.json`):**
- wall 69 884 s (**19.4 h**, against the 10 h estimate): about 12 min per attempt;
- decode 7.7 tok/s mean;
- Janas RSS peak 8.55 GiB, GTT 6.76 GiB, system RAM peak 14.72 GiB, swap peak 4.08 GiB (growth 0.74 GiB);
- unit memory peak 10.6 GB under `MemoryMax=11G`;
- no OOM and no error.

## 5. Patch tool (synthetic models only) [V, level S]

- `phase4/qwse_p4/gguf_patch.py` (sha256 `5de71db3…`) and `phase4/tests/test_gguf_patch.py` (`b60f0011…`).
- **11/11 tests pass** on tiny synthetic GGUFs written by gguf-py: 2 MoE layers, 4 experts, Q4_K/Q6_K, F32 router.
- Tests ran in a scope with 2 GB `MemoryMax`, at the lowest priority on one thread, while ctx32k ran.
- No real checkpoint was read or written. The tool refuses base files above 1 GiB unless `allow_real=True`; that
  guard is tested.

What the tool does:
- **Writing:** the header's key/value section is copied verbatim, with no metadata added (provenance goes to
  `<out>.patch.json`).
  - The tensor-info section is rebuilt with the new types and offsets; data keep their original order and
    alignment.
  - Untouched tensors are copied byte for byte.
  - Patched matrices are rewritten whole in the target type with llama.cpp's `ggml_quantize_chunk`.
- **Operations:**
  - `delta`: W' = deq(W_base) + λ(W_donor − W_reference) on the selected experts;
  - `requant`: the C8 control;
  - no operation: the I0 control.
  - Selecting only some experts of a matrix is refused unless `allow_reencode_unmodified` is set. Re-encoding the
    others is not bit-identical (V1), so it needs the owner's approval.
- **Integrity:**
  - the base sha256 is checked before anything else;
  - the output is written as `.partial` and renamed only when complete; an existing output is refused;
  - an inconsistent base layout is refused (alignment declared but not followed), because byte identity could
    not be guaranteed;
  - the manifest records per-tensor output sha256, per-expert input and output sha256, and the tool, library and
    spec hashes;
  - `verify` re-reads base and output independently.
- **Backup and rollback:**
  - optional backup of the original bytes of every rewritten tensor, with sha256;
  - `rollback` rebuilds the base from the variant plus the backup, and checks the base sha256;
  - a corrupted backup is detected.

| test | result |
|---|---|
| parser equals gguf-py's reader (names, types, offsets, sizes) | ok |
| **I0**: no operation → output byte-identical to the base (sha256), both written and hash-only (no disk) | ok |
| I0 with a custom alignment (64) | ok |
| inconsistent layout refused | ok |
| wrong base sha256, existing output, file above the "real" limit, unknown mode, C8 on a subset, delta without sources: all refused | ok |
| **C8**: layer 1 re-encoded to Q8_0; other tensors byte-identical; gguf-py opens the file; drift < 1 % | ok |
| delta at λ 0.5 and 1.0: landed change against intended, cos > 0.9 and retention 1 ± 0.05 per expert and matrix; untouched layer byte-identical; `verify` ok | ok |
| expert subset refused without approval; with it, unselected experts re-encoded and flagged | ok |
| determinism: two builds give the same sha256 | ok |
| backup and rollback restore the exact base; a corrupted backup is detected | ok |
| `verify` detects a flipped byte in an untouched tensor | ok |

The first test run found one bug: in the parser, `pos += take(...)` lost the 8-byte length read when skipping
string values. It was fixed before any result was used.

### 5.1 I0 and C8, specified for a future real run (not authorised now)

- **I0 (identity):**
  - `build({"base": <base GGUF>, "base_sha256": "17409d9b…", "ops": []}, out=None, allow_real=True)`;
  - pass if the output stream's sha256 equals `17409d9b…`;
  - no file is written, 0 bytes of disk;
  - it reads the 21.2 GB base twice (hash check and stream), a few minutes [E].
  - If it fails, the base layout is not reproducible and no variant is built until that is understood.
- **C8 (re-quantisation only):**
  - ops `[{"layer": L, "mode": "requant", "target_type": "Q8_0"}]` for L = 30…39;
  - output 24.71 GB, plus 24.71 GB for its `.jns` [V, sizes from the header];
  - `verify` must pass, with every tensor outside the 30 rewritten matrices byte-identical.
  - Expected weight drift: 0.53–0.63 % (V1).
  - Evaluated with gates G0–G2 as the control for T1-a.
- Before either: disk re-check and peak computation (S1), and authorisation.

## 6. Disk (2026-11-16, after the activities) [V]

| filesystem | free | change |
|---|---:|---|
| `/` | 16.04 GB | none |
| `/home` | 77.53 GB (2026-11-17 19:36) | −8.2 GB since the morning, from files outside QWSE (a build in `~/Programmi/horizon-dev`); QWSE wrote < 10 MB of results |
| QWSE_DATA (USB) | 11.22 GB | none |

- Strategy **S1** chosen by the owner: the internal disk only.
- Under S1, one complete L30–39 variant (GGUF 24.71 GB plus JNS 24.71 GB) still fits, with about 28 GB left at today's free space.
- Before any conversion: re-check space and the temporary peak.
- Deleting temporary GGUFs needs a per-file authorisation.
- The 23 series-E files are **not** moved.

## 7. Authorisations still needed

| # | what |
|---|---|
| 1 | Q1 (larger read-only sample in the band) and Q5 (shared expert), if wanted |
| 2 | I0 on the real base (hash-only, no disk) |
| 3 | the T1 spec freeze: band, selection mode, λ, router arm, controls, and the reason-dev rule for T1 (baseline now in: 35/96 at 4096) |
| 4 | C8 and T1-a builds: conversion, GGUF and JNS creation, weight modification, about 32 GB of byte-range reads of official slices; per-file deletion of temporary GGUFs under S1 |
| 5 | evaluation of C8 and T1-a (G0–G3) |
| 6 | T0-d pilot and base capture (for Q2, selection mode M2, and both REAP orders) |
| 7 | REAP A and/or B (canonical convention above) |
| 8 | held-out confirmation of 1–2 finalists |

Work stops here until a new explicit authorisation.
