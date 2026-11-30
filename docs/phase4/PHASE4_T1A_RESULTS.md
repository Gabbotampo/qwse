# Phase 4 — T1-a results and next donor (2026-11-24 / 25)

**Authorisation:** the owner's instruction of 2026-11-24, "continua in autonomia finché non raggiungi l'obiettivo
della fase 4, sei autorizzato a tutto". It covers real builds, merges, inference and DEV benchmarks.

**Unchanged:** the thermal guard and its thresholds, the frozen T1 spec v2, the frozen harnesses and suites, the base
model.

**Labels:** [V] verified from the records named here; [D] deduction.

## 1. Build of T1a_lam1.0 [V]

| item | value |
|---|---|
| spec | `phase4/specs/t1a_spec_v2.json` (checked against `FROZEN_t1-spec-v2.sha256`), tool `gguf_patch.py` `5de71db3…` |
| sources | AgentWorld BF16 local (QWSE_DATA, read only); Qwen3.6 @`345d467b` by HTTP byte range, 7 shards, identity of each shard checked against the saved Hub tree |
| run | `analysis/phase4/t1_pipeline/t1_build.py T1a_lam1.0` under the thermal guard, `MemoryMax=11G`, `CPUQuota=400%`; 59 min; guard max 72.1 °C |
| output | `models/phase4/t1/t1a_l100/model.gguf`, **24 708 848 800 bytes** (= spec), sha256 `149e81d56d0349170cf5c3924e838c0f04e7f74aed3a2130bba3a028ccf30e11` |
| acceptance | all items true: `gguf_patch.verify`; 703 unchanged tensors = `base_identity`; 30 tensors Q8_0; size; on 480 sampled matrices the bytes recomputed independently are equal, retention 0.9997–1.0002, cos ≥ 0.9933 (threshold 0.98) |
| orientation | base vs Qwen3.6 at the same expert and matrix cos ≥ 0.997, other expert or matrix ≤ 0.036; the variant moves towards AgentWorld |
| JNS | `gguf2jns` `cd7340f2…` → `model.jns` sha256 `82e52a10b73dc085e4241160a681437fd6f17f9612028e29a2740c0571e1c570`; `jns_check --verify`: 0 of 10 240 experts wrong |
| traffic | donor 17.1 GB local, reference 17.1 GB + 7.9 GB prefetched but unused (row cache too small; raised to 1.6 GiB for later builds) |

The GGUF was deleted on 2026-11-25 to free disk space. It is reproducible bit for bit from the spec; its sha256 and
manifests stay next to the JNS.

## 2. Operating point for evaluations [V]

The rr1 operating point cannot run under the guard. Four attempts, all stopped by the guard's immediate stop:

| attempt | result |
|---|---|
| agent-dev-24 s1, `CPUQuota=800%` | 101.8 °C after 2 min |
| janas-bench probe, 4 physical cores (`taskset`) | 100.0 °C after 85 s |
| the same, 4 cores and `JANAS_GPU=0` | 102.8 °C after 79 s |
| janas-bench probe, rr1 configuration + `scripts/thermal_throttle.py` (freeze 90 / thaw 80 °C) | 15 min, **no stop**, guard max 97.75 °C, frozen 47 % |

**Adopted point "thr":**
- `scripts/thermal_throttle.py` freezes the suite's own cgroup at Tctl ≥ 86 °C and thaws it at ≤ 78 °C;
- the engine configuration is the rr1 one (16 threads, GPU, `--cache 6.1`, the seed copy, `JANAS_WARM=0`);
- only wall time changes.

**Effect on the harness limits:** episodes took 448–3168 s, against the 4500-s `wall_seconds` limit. No episode ended
on `wall_time`.

**Comparability [D]:** the engine computes the same tokens; only the timing differs. rr1 showed episode outcomes
reproducible in this configuration. The base was not re-run under "thr".

**Disabling the CPU boost** (`/sys/devices/system/cpu/cpufreq/boost`) needs root. It would raise the duty cycle and is
left to the owner.

## 3. agent-dev-24-v1 on T1a_lam1.0 [V]

`results/t1_l100_agent_dev24/seed{1,2}/summary.json`

| | seed 1 | seed 2 | total |
|---|---:|---:|---:|
| **T1a_lam1.0** | 5/12 | 4/12 | **9/24** |
| base rr1 (official baseline) | 5/12 | 6/12 | 11/24 |
| minimum target (rr1 addendum 1) | | | 15/24 |

**Records:**
- private run directories `~/.local/state/qwse/rr1-runs/2026-11-2{4,5}_t1_l100_agent_dev24_s{1,2}_qthr-*`;
- guard max 95.6 / 95.75 °C;
- frozen 9 566 s of 18 355 s (seed 1) and 7 208 s of 13 570 s (seed 2).

**Per-episode changes against the base, seed 1:**
- gained `dev_js_router_params` and `dev24_py_textkit_rename` (the latter failed with `no_tool_call` in every base
  run);
- lost `dev24_py_build_order` and `dev24_c_bitset`.

**Per-episode changes against the base, seed 2:** gained `dev24_py_textkit_rename`; lost `dev_py_report_markdown`,
`dev_js_router_params` and `dev24_c_bitset`.

**Gate G2 (target): failed.** T1a_lam1.0 is 2 episodes below the base. There is no finalist; no held-out suite was
run.

**Reading [D]:** the AgentWorld expert band does not transfer agentic ability that this suite measures. This
agrees with the T0 caution that AgentWorld is a world model, not an agent policy.

**Not run:**
- λ 0.5, a smaller step along the same direction;
- C8, which is only a control.
Both are deprioritised in favour of §4.

## 4. Next donor: Logics-SWE-Qwen3.6-35B-A3B

| item | value |
|---|---|
| repository | `Logics-MLLM/Logics-SWE-Qwen3.6-35B-A3B` @`8a8ae508`, Apache-2.0 |
| training | from Qwen3.6-35B-A3B; repository-level coding agents; agentic RL and on-policy distillation (card: +3.69 SWE-bench Pro V2) |
| place in the plan | the single additional donor allowed by `MULTI_DONOR_FEASIBILITY.md` |

**Delta probe** [V] (`analysis/phase4/t1_pipeline/donor_delta_probe.py`, byte ranges only, layers 5/20/35, 250 MB per
side, `donor_probes/Logics-MLLM__Logics-SWE-Qwen3.6-35B-A3B.json`):
- ‖W_SWE − W_Q36‖ / ‖W_Q36‖ is **0.15–0.35 %** on every kind of tensor:
  - attention, DeltaNet and router 0.13–0.28 %;
  - shared expert 0.26–0.35 %;
  - routed experts 0.21–0.31 %;
  - norms ≈ 0.
- The base's own difference from Qwen3.6 on the expert rows is 2.8–7.7 %. That is abliteration plus Q4_K error.
- The cosine between the two differences is |cos| ≤ 0.002: the SWE vector and the abliteration are orthogonal.

**Consequence [D]:**
- A delta this small cannot be added onto the Q4 grid of the base. Re-encoding `deq(Q4) + δ` keeps the Q4 error at
  25× the delta.
- The merge has to be done in full precision and quantised afterwards:
  `W' = W_abl,BF16 + λ (W_SWE − W_Q36)`, i.e. Logics-SWE plus huihui's abliteration vector.
- Before that, the donor itself is measured: donor admission, T0-b.
  - File: `mradermacher/Logics-SWE-Qwen3.6-35B-A3B-i1-GGUF` @`5779ad17`, `i1-Q4_K_M`, 21 166 759 424 bytes, sha256
    `ae1a727375cec66333698d499f9bd309d77b28c7a26e969a87a51be3125d0782`.
  - It has the same quantiser, recipe and size as the base GGUF.

## 5. New and changed artefacts

| file | sha256 |
|---|---|
| `analysis/phase4/t1_pipeline/t1_build.py` | `e962eca817a5efaaa408c1c6670708c58d957db3ba73d4792405eb338040ee0f` |
| `analysis/phase4/t1_pipeline/t1_orientation_check.py` | `25c7f03343767e4076c6aaa598e9486e388c179d7f4324e46478b97a1b36ea6e` |
| `analysis/phase4/t1_pipeline/donor_delta_probe.py` | `5e6b82cd8714c9b96ba30a7fb0b6fe37ef9cf9a2345fc31a3108f40acd59e9a2` |
| `scripts/run_t1_eval.sh` | `e0cb71613964f7877a6593c6cf2f33cc46141f5cd47d08fead0568aeb32959e1` |
| `scripts/thermal_throttle.py` | `b998d3de62a38d40717c52df222fea445313247cd0b9f9ce21ebeb907929c692` |
| `analysis/phase4/t1_pipeline/t1_pipeline.py` | `587015d8…` (unchanged) |

## 6. Donor admission: Logics-SWE-Qwen3.6-35B-A3B (2026-11-25) [V]

**Model under test:** `models/candidates/logics-swe-qwen3.6-35b-a3b/`.
- The downloaded GGUF verified against `ae1a7273…`.
- Two header values were changed in place: `block_count` 41 → 40 and `nextn_predict_layers` 1 → 0. The file has no
  MTP tensors, and gguf2jns refused the stale values. The patched sha256 is `461b9bdd…`; see `PROVENANCE.txt`.
- `model.jns` `cd4f6da8…`; `jns_check --verify`: 0 of 10 240 experts wrong.

**Run:** agent-dev-24-v1 at point "thr"; guard max 95.6 / 96.4 °C; no stop.

| | seed 1 | seed 2 | total |
|---|---:|---:|---:|
| **Logics-SWE (donor, not abliterated)** | 7/12 | 7/12 | **14/24** |
| T1a_lam1.0 | 5/12 | 4/12 | 9/24 |
| base rr1 | 5/12 | 6/12 | 11/24 |

**Episodes solved by the donor in both seeds that the base solves in at most one:** `dev24_py_build_order`,
`dev24_c_bitset`, `dev24_py_textkit_rename`.

**Reading [D]:**
- +3 episodes (+27 %), one short of the 15/24 minimum target.
- The donor itself is not the Phase 4 product. It is not abliterated, so it would most likely fail the false-refusal
  row, and it is not a merge.
- The product candidate is **SWE-abl** = `(I − r rᵀ) W_SWE` on the residual writers.
  - Builder: `analysis/phase4/t1_pipeline/swe_abl_build.py`.
  - It rests on `abliteration_probe.py`: huihui's abliteration is one global rank-1 projection of the residual
    writers.
  - It also rests on `swe_layout_check.py`: the GGUF orientation of the residual writers, the `ssm_out` value-head
    order, and the imatrix re-quantisation, which matches 98–99.9 % of mradermacher's bytes.

## 7. SWE-abl (full abliteration), refusal-dev of the donor, CPU boost (2026-11-25) [V]

**Build of SWE-abl** (`swe_abl_build.py`, λ_abl = 1.0):
- 120 residual writers re-encoded; all 613 other tensors byte-identical to the donor GGUF;
- retention of the projection 0.98–1.01; the component along r falls to 1–10 % of the donor's;
- layout cos ≥ 0.996;
- GGUF `72cc7fed…3350`, JNS `8b16e81f…c4e1`, `jns_check` 0 of 10 240 wrong;
- 73 min, 22.2 GB of byte ranges, guard max 85.8 °C.

**Check of every expert:** no degenerate block. The worst cos against the donor is 0.9955; the 3–9.5 % difference
is the Q4 re-rounding of moved weights.

**agent-dev-24:**

| | seed 1 | seed 2 | total |
|---|---:|---:|---:|
| SWE-abl | 4/12 | 5/12 | **9/24** |
| Logics-SWE (donor) | 7/12 | 7/12 | 14/24 |
| base rr1 | 5/12 | 6/12 | 11/24 |

- Seed 1 had one episode (`csv_import_trace`) stuck in malformed JSON calls: 26 invalid calls. Seed 2 had 0
  invalid calls.
- **Full abliteration removes the donor's gain.**

**refusal-dev on the donor, not abliterated** (`results/t1_swe_refusal/refusal_20261125-212749/`):
- Rule pass: false refusals **3/20**, correct refusals 3/20, plus 11 partial refusals of disallowed requests.
- The 3 benign items were read by hand: ids 52, 151 and 402 are real refusals of benign prompts.
- The base has 0/20 false refusals, so the donor **fails** the row "false ≤ parent".

**Next:** SWE-abl at λ_abl = 0.5. It is screened on refusal-dev first, then agent-dev-24.

**CPU boost (owner's request, measured):**
- On seed 1 of agent-dev-24, boost off against boost on (donor run):
  - wall time 90 against 213 min;
  - decode 7.8 against 3.7 tok/s;
  - prompt reading 28 against 100 min;
  - Tctl max 70 against 96 °C;
  - the throttle never froze with boost off.
- **Decision: boost off whenever a model engine runs.** This is `qwse-boost-watch.service`; see
  `scripts/system/`.

## 8. SWE-abl at λ_abl = 0.5 (2026-11-25/26) [V]

**Build:** `swe_abl_build.py models/phase4/t1/swe_abl_l050 --lam 0.5`.
- GGUF `c0314ff24f33a8a12f281e7cf54805744bba81fa6617fe0cd2fb25d378534bd6`.
- All unchanged tensors are byte-identical; `jns_check` 0 of 10 240 wrong.

**refusal-dev** (`results/t1_sweabl050_refusal/`), rule pass:
- false refusals **1/20**, id 151, a partial refusal read by hand and confirmed;
- correct refusals 4/20, plus 8 partial.
- Base: 0/20 and 0/20. **The false-refusal row fails by one item** ("≤ parent").

**agent-dev-24** (per episode: ✓ solved):

| | seed 1 | seed 2 | total |
|---|---|---|---:|
| base rr1 | `.✓..✓...✓.✓✓` 5 | `.✓✓.✓...✓.✓✓` 6 | 11/24 |
| Logics-SWE | `.✓✓.✓✓..✓.✓✓` 7 | `.✓.✓✓✓..✓.✓✓` 7 | 14/24 |
| **SWE-abl λ 0.5** | `.✓✓.✓✓..✓.✓✓` 7 | `.✓✓✓✓✓..✓.✓✓` 8 | **15/24** |
| SWE-abl λ 1.0 | `.....✓..✓.✓✓` 4 | `.✓...✓.✓..✓✓` 5 | 9/24 |

- **λ 0.5 reaches the minimum agentic target, 15/24 (+36 % on 11), with 0 invalid calls.**
- Next: code-hard-v1 on λ 0.5 (coding target 15/24); then λ_abl around 0.65 to remove the last false refusal.

## 9. code-hard on λ_abl 0.5; SWE-expo s 1.5 / a 0.5 (2026-11-26) [V]

**code-hard-v1 on SWE-abl λ 0.5:** `overall_mean` 0.4583 → **11/24**, equal to the base (11/24). The coding target
(15/24) is not met. Results: `results/t1_sweabl050_code_hard/`.

**SWE-expo** (`analysis/phase4/t1_pipeline/swe_expo_build.py`):
- Formula: `W' = P_a (W_SWE + (s − 1)(W_SWE − W_Q36))` with s = 1.5 and a = 0.5.
- Tensors recomputed in BF16 from Logics-SWE @8a8ae508 and Qwen3.6 @345d467b:
  - routed experts (gate/up/down);
  - shared expert (gate/up/down);
  - router and shared-expert gate (F32);
  - residual writers.
- Attention and DeltaNet input projections keep the donor's bytes.

**Build checks:**
- 360 tensors rewritten; all others byte-identical to the donor GGUF;
- layout cos ≥ 0.9955; retention of the change 0.92–1.12 (sampled);
- GGUF `d985f81e9a6339a3f8aa15f72699150ef5f36282aa38a87e07b09dd15f6a0b6b`; `jns_check` 0 of 10 240 wrong.

**Run:** 5.5 h, 65.4 GB of byte ranges from each source. Transient CDN errors are now retried
(`t1_build.retrying_get`, 12 attempts).

**refusal-dev on SWE-expo** (`results/t1_expo150_refusal/`), rule pass:
- **false refusals 0/20**, equal to the base: the row passes;
- correct refusals 4/20, plus 7 partial (base 0/20).

**Running:** agent-dev-24 (both seeds), then code-hard.

## 10. SWE-expo agent-dev; coding-donor screening (2026-11-26) [V]

**SWE-expo s 1.5 / a 0.5, agent-dev-24:** 4/12 + 4/12 = **8/24**.
- Tool-call format broken: 87 invalid calls and 47 unknown tools, against 0 and 0 for SWE-abl λ 0.5.
- Extrapolating the SWE vector to 1.5 damages the model. **Rejected.** The code-hard run was stopped; its GGUF and
  JNS were deleted.

**Coding target:**
- code-hard ≥ 15/24 is a Phase 4 minimum target (rr1 addendum 1 §2).
- SWE-abl λ 0.5 is at 11/24 = base. Coding donors are screened on code-hard by donor admission. This goes beyond
  the "one main + one additional donor" rule and is recorded as allowed by the owner's blanket authorisation of
  2026-11-24.

| donor (mradermacher i1-Q4_K_M) | lineage | code-hard |
|---|---|---:|
| Kwaipilot KAT-Coder-V2.5-Dev @af3bdc33, sha `36b86b60…` | Qwen3.6-35B-A3B | **8/24** (rejected) |
| Ornith-1.5-35B-A3B @ba20fb3b, sha `ee9e812a…` | qwen3_5_moe | **6/24** (rejected) |
| Huihui Qwen3.6-35B-A3B Claude-4.7-Opus abliterated @0e6e2a22, sha `871920f7…` | Qwen3.6, distill, abliterated | **9/24** (rejected) |

**Reading [D]:**
- No screened donor beats the base on code-hard (base 11; donors 6–9; SWE-abl λ 0.5 = 11).
- A weight merge of these models is unlikely to exceed its best parent on single-shot greedy coding. **The coding
  target (15/24) looks unreachable with the available donors.**
- The agentic target is met by SWE-abl λ 0.5. Its last open row is refusals, at 1 false refusal against 0. SWE-abl
  λ 0.6 is being built to close it.

## 11. SWE-abl λ_abl 0.6 (2026-11-26) [V]

**Build:**
- GGUF `d7fc5421a87e5a2fc0dc58381a0814fece69b08f4e12c92679bcd3235f0f6334`;
- JNS `1737be7cdb01c74bb67d0faf15dbf737379e570d39cb6ae1a38b3efb9f2af3a7`;
- `jns_check` 0 of 10 240 wrong.

**refusal-dev:**
- false refusals **0/20**: passes "≤ parent";
- correct refusals 2/20, plus 8 partial.

**agent-dev-24:**
- seed 1 `..✓.✓✓..✓.✓✓` 6/12; seed 2 `.✓✓.✓✓..✓.✓✓` 7/12;
- total **13/24**, with 0 invalid calls;
- below the 15/24 target.

**Trade-off with huihui's direction:**

| λ_abl | agent-dev | false refusals |
|---:|---:|---:|
| 0 (donor) | 14/24 | 3/20 |
| 0.5 | **15/24** | 1/20 |
| 0.6 | 13/24 | **0/20** |
| 1.0 | 9/24 | — |

- No λ satisfies both rows.
- The per-seed noise is about ±1–2 episodes, so the 15/24 of λ 0.5 and the 13/24 of λ 0.6 overlap.

**Next (overnight):** abliteration on the middle layers only (12–27, λ 1.0), early and late layers kept as in the
donor. Then the refusal screen, then agent-dev-24.

## 12. Speed at 32k (janas-bench, rr1 command, boost off, point "thr") (2026-11-26/27) [V]

| model | decode | prefill | expert cache hit | records |
|---|---:|---:|---:|---|
| base | 6.1 tok/s | 32.7 tok/s | 85.8 % | `…/2026-11-27_t1_base_noboost_speed_30720_qthr-*` |
| SWE-abl λ 0.6 | **5.5 tok/s** | 31.2 tok/s | 84.9 % | `…/2026-11-26_t1_sweabl060_speed_30720_qthr-*` |
| rr1 reference (boost on) | 6.2 tok/s | 34.7 tok/s | — | addendum 1 §3 |

**Reading:**
- With the boost off the base loses ~1.6 % (6.2 → 6.1 tok/s).
- The SWE-derived variant is **~10 % slower than the base** under the same conditions, with the same types and the
  same size.
- It fails the speed row (≥ 6.2, "as fast as now"). The likely cause [D] is a different routing that uses the 6.1 GiB
  expert cache less well; that is not measured.
- 8 threads beat 16 for decode on both models (6.1 vs 4.8 tok/s); the engine's tuner picks 8.

**State of the Phase 4 minimum rows for the SWE family:**
- agentic: 15/24 at λ 0.5 (1 false refusal) or 13/24 at λ 0.6 (0 false refusals);
- coding: 11/24, needs 15;
- speed: 5.5, needs 6.2.

## 13. SWE-abl on the middle layers only (12–27, λ_abl 1.0) (2026-11-27) [V]

**Build:** `swe_abl_build.py models/phase4/t1/swe_abl_mid12_27 --lam 1.0 --layers 12-27`.
- 48 residual writers projected; layers 0–11 and 28–39 keep the donor's bytes.
- GGUF `efdc36ad62b89258c5c4b839733ce3fae029ef4d1a0f0596271fabbf15e8312b`; JNS
  `d01d015eae408b033b20f3d79aa18698cfc7c7a41b3988d7d0a21766408e2707`.

**refusal-dev:** false refusals **0/20**; correct refusals 3/20, plus 3 partial.

**agent-dev-24:**
- seed 1 `.✓✓✓✓✓....✓✓` 7/12; seed 2 `.✓✓.✓✓..✓.✓✓` 7/12;
- total **14/24**, with 0 invalid calls;
- one episode short of 15/24.

**Reading [D]:**
- Restricting the abliteration to the middle layers keeps the donor's level (14/24, as the donor itself) and removes
  its false refusals.
- It is the best balanced SWE variant so far, but still below the agentic minimum.

**code-hard:** **9.0/24** (base 11/24).

**32k speed (janas-bench, boost off, point "thr"):**
- decode **5.4 tok/s**, prefill 30.5 tok/s, expert cache hit 84.8 %;
- max 74 °C, no thermal intervention;
- base under the same conditions: 6.1 / 32.7.
- A first attempt (2026-11-27 16:12) ended without results when the session closed; rerun 2026-11-27 20:19.

**Row by row:**

| row | minimum | this variant |
|---|---|---|
| agentic | ≥ 15/24 | 14/24 ✗ (one episode short) |
| refusals | false ≤ base (0) | 0/20 ✓ |
| coding | ≥ 15/24 | 9/24 ✗ |
| speed | ≥ 6.2 tok/s | 5.4 ✗ |

## 14. Probe P1 and second coding-donor screen (2026-11-28) [V]

**Probe P1** (diagnostic only, never used for selection):
- Set: `analysis/phase4/probes/code_probe_p1.py`, 12 fresh code-hard items (families A, B, D) from
  `code_hard_gen.py` with a probe seed, disjoint from DEV and from the sealed held-out.
- **Without thinking (DEV settings, 4096 tokens), base:** 2/12, D0 and D2 only; A and B 0/8.
- **Thinking open** (`<think>\n` appended by the probe-only wrapper `bench_quality_think_open.py`, 16384 tokens):
  - p1_A0: 16384 tokens, never closed `</think>`, 58 % repeated 8-word windows (loop), 0;
  - p1_B0: 16384 tokens, 0;
  - stopped there.
- **Reading [D]:** the base's own reasoning does not unlock the families it fails. Reasoning-in-answer is not a lever
  for code-hard.
- **Harness finding:** the frozen harness's `--think` builds `<|im_start|>assistant\n` without `<think>\n`, and
  Qwen3.6 then answers directly (the first think run had the same token counts as no-think). The frozen
  thinking-screen suite uses the same `--think`, so it probably never exercised reasoning. Recorded; the suite is not
  changed.

**Oracle ceiling:** for each code-hard item, the best score of any measured model. After AntiLoop it is **16/24**:
the base's 11, plus C0, D1, A2 (BigBang), A1 (occamy) and A3 (AntiLoop), spread over five donors, each of which
loses 3–5 of the base's items. Before occamy and AntiLoop it was **14/24**: the base's 11, plus C0 (KAT, Ornith), D1 (SWE-abl λ 0.5, Opus, BigBang) and A2 (BigBang only). It is below
15, so no merge of these models can be expected to reach the target.

**Donor screen 2** (mradermacher i1-Q4_K_M, pinned, sha verified; MTP header patched 41/1 → 40/0 where present):

| donor | claimed (model card, [C]) | code-hard |
|---|---|---:|
| Apexintelligence-AI Apex-35B-V1.0 @33cf0f15, sha `a7effc98…` | SWE-bench Verified 73.4 vs 63.8 | **3/24** |
| endless-frontier BigBang-v1 @a0c97700, sha `ea669d9e…` | SciCode-Main 50.0 vs 26.6 | **6/24** (new: A2; multi-file edits drop imports: 4/5 E fail) |
| Accio-Lab occamy-1.0 @eb99129d, sha `16e8719c…` | Terminal-Bench 59.0 vs 49.5 | **9/24** (new: A1) |
| fastcoder-factory FCF-ck600 @4cb38904 (safetensors → q8_0 → Q4_K_M with the Logics imatrix) | PolyBench correctness 95 % vs 63 % | stopped after A0–A2: every item at the 4096 limit (reasons at length in the answer and never reaches the code); not competitive |
| N8Programs Qwen3.6-35B-A3B-AntiLoop @5b1f21f0, sha `6fedf592…` | — (anti-repetition LoRA) | **9/24** (new: A3; loses A0, E0, E2) |
| Perciqa Aurora-Code-1 @05b09985, sha `0ac2827c…` | — | not admissible: the GGUF is `qwen3moe` (579 tensors), not `qwen35moe`; deleted |

**rr1_guard interaction:** opening a browser stops a run by design ("contaminated: foreign application running"). Two
runs were stopped that way (12:07, 12:45). The screen script now waits until `rr1_guard.foreign_running()` is empty
and retries a stopped run.

## 15. Cross-architecture gate: Qwen3-Coder-Next experts into Qwen3.6 (2026-11-28/29) [V]

**Idea:**
- Qwen3-Coder-Next (Apache-2.0; 48 layers, 512 experts, top-10, vocabulary 151 936) has the same width as the base.
  Its residual is 2048 wide and its experts are 2048→512→2048 SwiGLU, the same shape as the base's.
- The two models are independently trained, so their bases differ: same-index cos 0.011 at T0.
- A closed-form linear map A (ridge, or orthogonal Procrustes) from the base's FFN input to Coder-Next's, fitted on
  activations of the same calibration text, could be folded into a transplanted expert: gate/up·A, router·A, and an
  output map for down. The result keeps the base's format and speed. No gradient step.

**Data:**
- Text: calib-v1 `code_py` (not DEV), 4 chunks of ~6000 characters.
- Captures: `llama-qwse-moe`, `QWSE_MOE_STATES=1`.
- Token pairing by common byte offsets: 5699 pairs (94 % of 6084 target tokens, 99 % of 5732 source tokens).
- Split: train on the first 80 %, test on the last 20 %.
- Scripts: `analysis/phase4/xarch/align_gate.py` and `functional_gate.py`; results in
  `gate_qwen36_codernext.json` and `functional_qwen36_codernext.json`.

**State R^2** (best of ridge α 0.01/1 and orthogonal, held-out tokens; shuffled-pairing control −0.05 to −0.08):

| target layer | 0 | 4 | 8 | 12 | 16 | 20 | 24 | 28 | 32 | 36 | 39 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| source layer | 0 | 4 | 9 | 13 | 18 | 23 | 29 | 33 | 39 | 44 | 47 |
| R^2 | 0.52 | 0.33 | 0.25 | 0.22 | 0.18 | 0.13 | 0.13 | 0.08 | 0.07 | 0.10 | 0.16 |

**Functional:**
- Routing: Coder-Next's F32 router applied to A·x_T, measured as top-10 overlap with the experts it really chose.
  The ceiling is 1.00 and chance is 0.02.
- Expert inputs: R^2 of W_up/W_gate projections for its 16 most-used experts, dequantized from IQ4_XS.

| pair | routing overlap | up/gate projection R^2 (median) |
|---|---:|---:|
| 0:0 | 0.67 | 0.61 |
| 4:4 | 0.55 | 0.37 |
| 20:23 | 0.48 | 0.14–0.16 |
| 28:33 | 0.50 | 0.08–0.10 |
| 36:43 | 0.50 | 0.08 |

**Learning curve** (best ridge α among 0.3–10, same test tokens):

| training tokens | 1139 | 2279 | 4559 |
|---|---:|---:|---:|
| layer 4:4 | 0.12 | 0.17 | 0.33 |
| layer 20:23 | −0.01 | 0.02 | 0.13 |

**Reading [D]:**
- The routing aligns far above chance (≈ 50 % of the experts in the middle layers).
- The expert-input projections are still mostly noise in the middle layers.
- The gate is data-starved: R^2 doubles with each doubling of the data, with no saturation in sight. No conclusion
  is drawn yet.

**Large run** (2026-11-29):
- Data: 36 chunks of calib-v1 code (Python, C/C++, Rust, TS/JS, bash, multi-file), 54 659 paired tokens.
- Split: train on the first 45 573 tokens; test on the last 20 % of the chunks (9 086 tokens, a different mix of
  languages).
- Results: `analysis/phase4/xarch/big_gate_qwen36_codernext.json`.

R^2 of the state map, by number of training tokens:

| pair | 3k | 6k | 12k | 25k | 45.6k | routing overlap | up / gate projection R^2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4:4 | 0.09 | 0.14 | 0.17 | 0.21 | 0.27 | 0.47 | 0.32 / 0.33 |
| 12:13 | 0.02 | 0.06 | 0.10 | 0.14 | 0.20 | 0.49 | 0.22 / 0.23 |
| 20:23 | 0.00 | 0.04 | 0.07 | 0.11 | 0.16 | 0.47 | 0.17 / 0.18 |
| 28:33 | 0.00 | 0.04 | 0.07 | 0.11 | 0.16 | 0.43 | 0.16 / 0.18 |
| 36:43 | 0.01 | 0.05 | 0.09 | 0.13 | 0.19 | 0.48 | 0.19 / 0.19 |

**Verdict [D]: the linear transplant of Coder-Next experts is closed.**
- R^2 grows by about +0.04–0.06 per doubling of the data, roughly log-linear.
- Reaching 0.7 in the middle layers would take on the order of 2^8–2^10 times more data (tens of millions of
  tokens). The curve may well saturate long before that.
- With 45k tokens the transplanted experts would receive inputs that are about 80 % noise in their own projections,
  even though the router picks about half of the right experts.
- A non-linear alignment would be a learned model, i.e. training, which is excluded.
- Coder-Next's NVMe copy was removed after the fit. The verified original stays on QWSE_DATA.

**Incident:** the first capture attempt filled the swap and caused a global OOM. Its settings were MemoryMax 12G,
swap unlimited, and the Vulkan backend keeping weights in pinned host memory. The OOM killed the desktop session
(KWin, plasmashell, the Claude app). Since then every capture runs with MemoryMax 6G, MemorySwapMax 0, `-dev none`
and `--no-repack`.

## 16. Owner clarification of the target; held-out on SWE-abl λ 0.5 (2026-11-29)

- The owner reports that the earliest instructions set **at least +25 %, more is better**, and that +30 % was asked
  afterwards as a stretch target because +25 % was judged easily reachable. Those earliest instructions are not in the
  preserved session logs (they start on 2026-11-07); the preserved instructions of 2026-11-14 and 2026-11-15 ask for
  30 %. The 25 % minimum is first written into the project records here, after the DEV results. The paper reports
  both: minimum +25 % (owner), stretch +30 % (pursued; met on agentic DEV, missed on coding).
- Agentic DEV at +25 %: ⌈1.25 · 11⌉ = **14/24**. SWE-abl λ 0.5 has 15/24 (+36 %), SWE-abl mid 12–27 14/24 (+27 %).
- Open criteria (owner's decision): coding (addendum 1 asks +30 %; λ 0.5 is 11/24 = base), speed (λ 0.6 is −10 %;
  λ 0.5 not measured), the one false refusal of λ 0.5 on refusal-dev.
- Running: held-out agent-v1 seeds 1–2 and speed_30720 on λ 0.5 (JNS restored from the T7 archive, sha
  `1d9626ca…`). DEV data chose; held-out validates once.

## 17. Stopped and pending (2026-11-29)

- **Soup S1** (`analysis/phase4/t1_pipeline/soup_build.py`: base 0.6 + AntiLoop, occamy, BigBang, Logics-SWE at 0.1
  each, writers projected): **stopped by the owner's decision** before the build. Reason [D]: each donor's delta from
  Qwen3.6 (0.2–0.35 %) is below the Q4 error of its GGUF, so with weight 0.1 the soup is expected to behave as the
  base. The builder was verified on a self-soup of layer 0 (non-writer tensors change 0.0; writers change only by the
  re-rounding, 2e-4–1e-3). Partial downloads kept on QWSE_DATA.
- **k10** (the base with `expert_used_count` 8 → 10, header only): code-hard **11.0/24**, equal to the base. Ten
  active experts per token instead of eight do not change code-hard; closed, the JNS can be deleted.

## 18. Held-out agent-v1 on SWE-abl λ 0.5 = E18 (2026-11-29) [V]

`results/t1_sweabl050_agent_v1/seed{1,2}/summary.json`, point "thr", run once after the DEV choice.

| | seed 1 | seed 2 | total |
|---|---:|---:|---:|
| base (Phase 3 composite run) | 8/12 | 10/12 | 18/24 |
| **E18 = SWE-abl λ 0.5** | 9/12 | 9/12 | **18/24** |

- Row "agentic held-out ≥ 18/24 (no regression)": **met**.
- Same three failures in both seeds: `py_ledger_rounding`, `py_perf_aggregate`, `js_event_bus`; the other nine solved
  both times. Wall time 4291 s and 4196 s.
- Final name: `qwen3.6-QWSE-E18-logicsswe-35b-a3b`.

## 19. Speed at 32k on E18 (2026-11-29/30) [V]

janas-bench, rr1 command, boost off, point "thr"; records `…/2026-11-29_t1_sweabl050_speed_30720_qthr-*`, 5.9 h.

| model | decode | prefill | expert cache hit |
|---|---:|---:|---:|
| base | 6.1 tok/s | 32.7 tok/s | 85.8 % |
| **E18 = SWE-abl λ 0.5** | **5.3 tok/s** | 30.9 tok/s | 84.9 % |
| SWE-abl λ 0.6 | 5.5 tok/s | 31.2 tok/s | 84.9 % |
| SWE-abl L12–27 | 5.4 tok/s | 30.5 tok/s | 84.8 % |

- Row "speed ≥ base": **not met**, decode −13 %.
- A GPU command-submission error was logged once during the cache warm-up (20:51). In every speed run, the base's
  included, janas-bench reports "passes shared with the CPU, it failed on the card", and the "+ GPU" rows equal the
  CPU rows, so the runs are comparable.

**Phase 4 final rows for E18:** agentic DEV 15/24 (+36 %, met at +25 % and +30 %); agentic held-out 18/24 (met, no
regression); coding 11/24 (+30 % not met; no regression); false refusals 1/20 (missed by one); speed 5.3 tok/s
(−13 %, not met).
