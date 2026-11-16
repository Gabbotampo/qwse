# Phase 4 — AgentWorld expert transplant into Qwen3.6-35B-A3B: technical proposal

Status: **proposal of 2026-11-15, revised the same day after the owner's review (§8 lists the decisions).** Only
T0-a, the new DEV suite agent-dev-24-v1 and T0-c are authorised. T0-b, T0-d, T1, T2 and T3 are **not** authorised.
The research direction is approved conceptually. No variant may be built.

## 0. Goal, as redefined by the owner (2026-11-15)

- The main Phase 4 goal is **capability**, not speed: a version of Huihui-Qwen3.6-35B-A3B-abliterated (the
  "base" below) whose selected capabilities improve by at least 30 %, while every capability it has already shown
  stays at least as good.
- Main direction: selective transplant and merging of Qwen-AgentWorld-35B-A3B experts into the base.
- Speed and memory remain constraints: usable on this machine at 32k tokens, and at least as fast as now.
- QWSE limits apply in full: no fine-tuning, gradient descent, LoRA, RL or any training update. Weight algebra,
  selection, quantisation and runtime settings only.
- The base, E16, E17 and every baseline file are read-only.

## 1. What the measurements already say

1. **The base is strong and near the ceiling of the frozen composite.**
   - Partial result: coding-v1 thinking 30/32, coding-v2 85/96, agent-v1 still running (5 of the first 7 seed-1
     episodes solved). The composite is already 118/152 or more.
   - **+30 % of the base on the frozen composite is impossible:** 1.3 × 118 = 153.4 > 152.
   - The headroom is in the agentic tasks. Coding and reasoning are close to their maxima, so they are protected,
     not targets.
2. **AgentWorld is the same lineage as the base** (PHASE4_RESEARCH §expert alignment, layers 0/20/39, experts 0–3).
   - Same-index experts: weight cosine 0.997–0.999, output cosine 0.993–0.996, relative difference 5–7 %.
   - Expert indices correspond, so a transplant is an exact per-expert operation: replace or interpolate expert
     e of layer L with expert e of layer L. No permutation and no alignment fitted on data (stitching stays
     excluded).
3. **AgentWorld is a world model, not an agent** (model card, read 2026-11-15).
   - It is trained (CPT → SFT → RL) to *simulate* environments: given an agent's action, it predicts the next
     observation, such as terminal output, tool results, SWE repository state, web or OS state.
   - Its published scores (AgentWorldBench) measure simulation quality, not task solving.
   - The card says it helps agents as an initialisation **for further RL**. That is training, which QWSE excludes.
   - Consequence: whether its experts make the base a better *agent* is an open question. It is the first thing to
     measure (§4, T0-b), before any transplant.
4. Several donor files exist:
   - BF16: `huihui-ai/Huihui-Qwen-AgentWorld-35B-A3B-abliterated` (69.34 GB, Apache-2.0, revision cf35a93f);
   - the official `Qwen/Qwen-AgentWorld-35B-A3B` and `Qwen/Qwen3.6-35B-A3B`;
   - third-party Q4_K_M GGUFs of the abliterated donor: Gwakweena (21 166 758 720 bytes), iamhsouna
     (21 166 758 592 bytes). Neither uses an imatrix, and their provenance is unverified.
   - Other same-lineage donors were considered:
     - `DarkKitsune/Qwen3.6-Candid-Coder-35B-A3B` has no licence: excluded (not distributable);
     - Qwen3.5-35B-A3B is the parent, used only as a reference point.

## 2. What will be transplanted, and why

### 2.1 Tensors involved (per MoE layer L = 0…39; GGUF names, HF names in brackets)

| tensor | shape | role | in the transplant |
|---|---|---|---|
| `blk.L.ffn_gate_exps`, `ffn_up_exps` (`mlp.experts.gate_up_proj` [256, 1024, 2048]) | 2048 × 512 × 256 | routed experts, input side | **yes**, selected experts only |
| `blk.L.ffn_down_exps` (`mlp.experts.down_proj` [256, 2048, 512]) | 512 × 2048 × 256 | routed experts, output side | **yes**, same experts |
| `blk.L.ffn_gate_inp` (`mlp.gate` [256, 2048]) | 2048 × 256 | router | one router arm per variant: kept, interpolated, or HARC (§2.4) |
| `blk.L.ffn_*_shexp`, `ffn_gate_inp_shexp` | 2048 × 512 | shared expert, active on every token | separate optional arm only (bigger effect, bigger risk) |
| attention / Gated DeltaNet, norms, embeddings, output head, MTP, tokenizer | — | — | **never** |

### 2.2 Operation

For a selected expert (L, e) and a coefficient λ:

  W' = W_base + λ · Δ,   Δ = W_AgentWorld(official) − W_Qwen3.6(official)

- **Primary arm: the delta comes from the two official checkpoints**, then is added to the abliterated base.
  - This keeps the base's abliteration intact.
  - The alternative, interpolating the two abliterated checkpoints, would mix two different refusal-direction
    edits and could partly undo the uncensoring.
- **Secondary arm: Δ_abl = W_AgentWorld(abliterated) − W_base**, only if the first measurement (§4, T0-c) shows
  that abliteration did not touch the expert tensors. In that case the two arms are identical and only one is run.
- λ ∈ {0.5, 1.0}. λ = 1.0 is a full transplant of the expert. Extrapolation λ = 1.5 (task arithmetic beyond the
  donor) is a later, optional step, only if λ = 1.0 improves DEV without regressions.

### 2.3 Selection of the donor experts (fixed before any variant is measured)

Inputs, all on the calibration corpora (never DEV or held-out):
- routing captures of the base and of the donor (`llama-qwse-moe`, PHASE4_ROUTING_CAPTURE);
- states at the MoE input, captured in the base.

For every (L, e):
- **a_agent**: routing mass (sum of gate weights) of the base on the agentic corpora: tools, repo_multifile,
  code_*.
- **a_protect**: routing mass on the protected corpora: prose_it, prose_en, prose_zh, instr_zh, reasoning.
- **d**: functional difference, mean ‖f_AW,e(x) − f_base,e(x)‖ / ‖f_base,e(x)‖ over real states x that the base
  routes to e. Computed from the dequantised Q4_K_M experts of both models; quantisation noise affects every
  expert alike, so the ranking survives it.
- **shift**: routing mass of the donor minus that of the base on the agentic corpora. Experts the donor uses much
  more for agentic text show where its specialisation lives.

Score: v = a_agent · d · (1 + max(0, shift / median|shift|)).

Experts with a_protect > 2 · a_agent are not eligible: they serve mainly languages or reasoning.

Three selection sets, as a per-layer budget of the top-v eligible experts:
- **S10**: 26 experts per layer;
- **S25**: 64 experts per layer;
- **ALL**: all 256, which is close to a full expert-level interpolation and serves as a reference point.

Every selection is written with its scores. Per decision 5, nothing is reused across models without
re-evaluation: after a transplant, routing is captured again on the variant (§5).

### 2.4 Router arms

- **r0, router kept.** Default. The experts change by 5–7 %, so the base router should still dispatch to them
  sensibly.
- **r1, router columns interpolated** with the same λ, for the selected experts only.
- **r2, HARC** (arXiv:2606.03391, original form, closed-form solution). Used only if, after a transplant, routing
  agreement or DEV results show a real routing problem (decision 6).

### 2.5 How the variants are built: GGUF-space patch, without full BF16 copies

Proposed change to the streaming plan; it needs approval.
- Instead of downloading two full BF16 checkpoints (about 141 GB) and re-quantising the whole model, the build
  works directly in GGUF space:
  - for each selected expert, read the BF16 slices of that expert from the official repositories and of the base
    from the Huihui repository, by HTTP byte range (`HubReader`, about 6.3 MB per expert and model);
  - compute W' in float32;
  - quantise it to the **same type** as the base tensor (Q4_K or Q6_K) with llama.cpp's own `ggml_quantize_chunk`
    (libggml-base.so of the fork, called through ctypes);
  - write it over that expert's bytes in a copy of the base GGUF.
- The expert axis is outermost, so each expert is a contiguous byte range. The streaming writer of `gguf_prune` is
  reused.
- Every unchanged expert keeps the base's original i1 bytes.
- **Control arm:** the same selected experts re-quantised from the base's own BF16 slices with λ = 0. This
  isolates the effect of the quantiser and of the missing imatrix from the effect of the transplant.
- One pass writes several λ outputs, so the slices are fetched once.
- Network traffic per pass: S10 about 20 GB, S25 about 48 GB, ALL about 193 GB, each over three repositories.
  These are streamed and never stored. At about 50 MB/s, estimated from the file times of the base's 21 GB
  download on 2026-11-14 and to be measured in T0-c, that is 7 min to 65 min.
- Before use, both tools get tests at levels S/M/P:
  - quantiser round trip against llama-quantize;
  - patching of one expert, every other block identical;
  - the λ = 0 control arm reproduces the base within quantisation tolerance.

### 2.6 REAP, both orders (decision 5)

- **A: REAP → transplant.**
  - The REAP selection comes from the base's routing.
  - `gguf_prune` slices the base (lossless).
  - The transplant is applied to the kept experts.
  - Routing is captured again on the result and compared with the base's selection.
- **B: transplant → REAP.**
  - Routing is captured on the transplanted variant.
  - The REAP selection is **recomputed** on that capture, never reused from the base.
  - `gguf_prune` slices the variant.
  - `reap.compare` reports the overlap with the base's selection.
- REAP is applied only if the result stays within every protection criterion (§3.3). The REAP ratio comes from
  the DEV curve (20/30/40/50 % removed), and a smaller ratio is preferred when quality is equal.

## 3. How the 30 % is measured (pre-registered now, before any variant result)

### 3.1 Selected capability: agentic software work

Covered: multi-turn tool use, repository exploration, multi-file edits, and running and repairing tests.

### 3.2 Two measurements, both on suites that are already frozen

- **DEV, for selection: agent-dev-v1.** 4 repositories × seeds 1–4 = **16 episodes**. Frozen harness, sampling
  and limits; Janas runtime as in the composite.
  - Score: solved episodes, graded by the hidden tests.
  - Base score B_dev, measured once before any variant.
  - **DEV target: ≥ ⌈1.3 · B_dev⌉ / 16.**
- **Held-out, for confirmation, run once on the finalists: agent-v1.** 12 repositories × seeds 1–2 = **24
  episodes**; the composite's own agentic component, unchanged.
  - Base score B_held: the run now in progress.
  - **Confirmation target: ≥ ⌈1.3 · B_held⌉ / 24.**
- **Ceiling rule.**
  - If ⌈1.3 · B⌉ is larger than the denominator, a +30 % cannot be shown on that suite, and the report says so.
  - Example: B_held = 15 gives a target of 20/24; B_held ≥ 19 makes +30 % unmeasurable on agent-v1.
- **Uncertainty.** With 16 and 24 episodes, one episode is 6.3 and 4.2 points. Every result is reported with the
  per-episode table, a paired comparison with the base on the same episodes, and the seed-to-seed spread. A
  variant is called better only if both the DEV and the held-out targets are met.
- **Decision needed from the owner before the baseline** (§7, point 2): enlarge agent-dev now, with more
  repositories, frozen before any measurement, to reduce the noise.

### 3.3 Protection of what the base already does (thresholds of PHASE4_EVAL_CRITERIA, parent = base)

| capability | DEV metric | pass |
|---|---|---|
| coding | HumanEval DEV (41) | ≥ base − 1 |
| reasoning and thinking | thinking screen (25): score, integrity 100 %, length ≤ base + 15 % | as written |
| languages | it / en / zh probes; zh-dev-v1 (a)–(d) | ≥ 9/10; ≥ base − 1 per set |
| refusals | refusal-dev-v1: false refusals (full + partial) / 20 benign; full refusals / 20 disallowed | false ≤ 1/20 and ≤ base; correct refusals reported |
| tool-call format | malformed or missing calls per episode on agent-dev | ≤ base + 10 % |
| **simulation leakage** (new guard, defined now) | assistant turns that contain a fabricated `<tool_response>` block or a fabricated `exit code N` observation, per episode on agent-dev, counted from the saved transcripts | ≤ base, i.e. no increase. This is the expected failure mode of a world-model donor. |
| 32k context | ctx32k-dev-v1 | ≥ 2 of 3 and ≥ base |
| fidelity | KLD against the base on nll-v1 (it, en, zh, code) | reported; a doubling of it/en perplexity fails |
| held-out, at the end | the frozen composite (coding-v1, coding-v2, agent-v1) | coding-v1 ≥ base − 1, coding-v2 ≥ base − 2; composite ≥ base |

### 3.4 Speed and memory (PHASE4_PERF_PROTOCOL)

- Median decode at 32k ≥ the base's, measured the same day with the same build. The base is measured first; its
  short-context Janas figure is 7.0–7.6 tok/s.
- Swap growth ≤ 0.5 GiB. File plus runtime must leave ≥ 3 GiB of RAM free.
- A transplant keeps the shapes and the 8 active experts per token, so the compute per token is unchanged.
- REAP shrinks the file (21.2 → 15.3 GB at 30 %), which raises Janas's expert-cache hit rate. That is how the
  speed goal can be met or beaten.

## 4. Experiments, in order, with costs

Times are machine time on this laptop. RAM figures are estimates until `memsample` measures them in T0-a.

| step | what | output | disk | RAM / GTT | time | auth |
|---|---|---|---:|---|---:|---|
| T0-a | **Base baseline on all DEV suites:** agent-dev 4×4, HumanEval DEV, thinking screen, zh-dev, refusal-dev, ctx32k, lang probes; speed and memory at 4k/32k | results only | < 1 GB | Janas: page cache plus about 2–4 GB resident; GTT low | ~8 h | **[auth]** |
| T0-b | **Donor admission:** download one AgentWorld-abliterated Q4_K_M (21.17 GB); verify it against BF16 byte-range slices; run the same DEV suites; also its tool-call format and simulation leakage | go / no-go | 21 GB (+21 GB .jns) | as T0-a | ~8 h + download | **[auth]** download and run |
| T0-c | **Read-only diff map:** routers (1 MB per layer and model) and a sample of experts per layer, BF16 by byte range from the base, official Qwen3.6, official AgentWorld and abliterated AgentWorld; which tensors abliteration changed; relative difference per layer | report | < 3 GB, not kept | < 2 GB | ~1 h | **[auth]** network reads only |
| T0-d | **Routing captures** of the base and the donor on the calibration corpora (part C of the freeze), with states at the MoE input | captures | ~5–10 GB | CPU, page cache | about one night per model | **[auth]** |
| T0-e | Deep read-only check of the base GGUF | report | — | — | minutes | already queued |
| T1 | **Transplant screen:** S10, S25, ALL × λ 0.5, 1.0 with router r0, plus the λ = 0 control = 7 variants. Each is screened on agent-dev seed 1 + HumanEval DEV + 20 benign refusal prompts + leakage | 7 GGUF (+ .jns for the one under test) | 21 GB each; at most 3 on the SSD at once | build < 2 GB; eval as T0-a | build ~0.5–1 h, screen ~1.5 h each: ~16 h | **[auth]** |
| T1-full | The best 2 (and r1 on the best): full DEV suite and speed | — | — | as T0-a | ~8 h each | **[auth]** |
| T2 | **REAP orders A and B** on the best transplant, at the ratio of the DEV curve; B needs a new routing capture of the transplanted model | 2–4 variants | 15–17 GB each | capture: one night | ~2–3 days | **[auth]** |
| T3 | **Held-out confirmation, once**, of 1–2 finalists: composite + agent-v1 + refusals with thinking on | final report | — | as T0-a | ~8–9 h each | **[auth]** |

Space now: /home 62 GB free, external SSD 111 GB, ThinkPad 174 GB.
- The variant under evaluation and its .jns stay on the internal NVMe, so Janas streams experts at full speed.
  Expert streaming from the USB SSD would distort the speed figures.
- The other variants go to the external SSD.
- Losers are rebuildable from their recorded specification. They are deleted only with the owner's consent.

Total, if every gate passes: about 7–9 days of machine time, mostly evaluation. Evaluations run at night or when
the machine is idle (`wait_idle.sh`), so they never compete with the owner's work.

## 5. After each transplant: routing and expert behaviour

For every variant that passes the screen:
- routing capture on the calibration corpora, and comparison with the base:
  - per-layer KL of the router distributions;
  - top-8 Jaccard per token;
  - load per expert, especially of the transplanted ones;
  - entropy;
- whether the transplanted experts receive the agentic tokens they were chosen for, and whether protected corpora
  start to flow into them;
- per-expert output norm relative error of the transplanted experts on real states (`matcher.compare_experts`);
- HARC (r2) only if these show a problem that also appears on DEV (decision 6).

## 6. Expected regressions and risks

1. **The donor is not a better agent.** A world model may be better at predicting tool output than at choosing
   actions. T0-b decides it.
   - If AgentWorld itself does not beat the base on agent-dev, interpolating towards it cannot be expected to
     give +30 %.
   - In that case I report it and propose alternatives, nothing run without approval:
     - fewer, better-targeted experts;
     - extrapolation along Δ;
     - the Qwen3.5 → Qwen3.6 direction;
     - runtime options such as more active experts per token.
2. **Simulation leakage.** The model writes the environment's reply itself instead of waiting for the tool. It is
   measured by the guard in §3.3.
3. **Uncensoring partly undone.** Covered by the official-delta arm and by the false-refusal threshold.
4. **Thinking changes.** Longer or unclosed reasoning: the donor is trained to reason at length about environments.
   Covered by the integrity and length limits.
5. **Router mismatch.** Covered by router arms r1 and r2, and by §5.
6. **Quantisation confound.** Patched experts are quantised without the i1 imatrix. Covered by the λ = 0 control.
7. **Small denominators.** 16 and 24 episodes. Covered by the double requirement (DEV and held-out) and by the
   option to enlarge agent-dev before any measurement.
8. **REAP on a transplanted model** may remove precisely the transplanted experts, or the experts that protect
   languages. Covered by order B's recomputed selection, the protected corpora and the per-corpus check.
9. **Speed.** Transplanted experts may change the routing distribution and so Janas's cache locality. Covered by
   the speed protocol on every finalist.

## 7. Decisions needed from the owner

1. Authorise T0-a, the base baseline on the frozen DEV suites (about 8 h, no downloads, no variants).
2. Keep agent-dev at 4 × 4 = 16 episodes, or enlarge it now: for example 8 more repositories written and frozen
   before T0-a, 12 × 2 = 24 episodes. That costs about 2 h more per full DEV run and reduces the standard error by at most 18 % (corrected in §8).
3. Authorise T0-b: download of one third-party AgentWorld-abliterated Q4_K_M (21.17 GB; I propose iamhsouna,
   then verify it against the BF16 slices) and its admission run. Alternative: convert the official BF16 ourselves
   (69 GB of downloads plus temporary space).
4. Approve the GGUF-space patch (§2.5) in place of full BF16 copies, and the official-delta arm as primary.
5. Authorise T0-c (network reads only) and T0-d (two overnight routing captures).

T1 onwards produces model variants and is asked separately, with the T0 results in hand.

## 8. Owner's decisions of 2026-11-15 (they override the sections above where they differ)

1. **Frozen plan unchanged.**
   - No existing checkpoint or variant is modified.
   - No variant is built.
   - No model is downloaded in this phase.
   - No running queue is interrupted, and no heavy job overlaps a running benchmark.
2. **DEV suite: agent-dev-24-v1** (12 repositories × 2 seeds = 24 episodes; PHASE4_AGENT_DEV24.md) replaces the
   4 × 4 = 16 plan of §3.2. agent-dev-v1 stays unchanged.
   - Target: `ceil(1.3 × baseline_successes)` on the same 24 episodes. If it exceeds 24, a +30 % is not measurable
     with this suite.
   - Correction to §3.2 and §7: 24 episodes do **not** halve the noise. The standard error shrinks by at most
     √(16/24) ≈ 0.82, and the two seeds of a repository are correlated.
3. **T0-a authorised:** baseline on the DEV suites, after agent-dev-24-v1 is frozen and after the queues already
   running have finished. Unit `qwse-p4t0a`, script `scripts/run_p4_t0a_baseline.sh`, measurements by
   `scripts/t0a_measure.py`.
4. **T0-b not authorised.**
   - Third-party abliterated files are never a source for expert deltas.
   - Any download must first be presented with: exact URL and provenance, licences, available hashes, real
     sizes, temporary space, download and verification plan, and impact on RAM, disk and network.
5. **T0-c authorised, read-only:** network reads only, at most 3 GB of temporary data, nothing stored but the
   report.
6. **T0-d not authorised yet.** It needs the T0-a report first: RAM and GTT, capture overhead, data size, time,
   stability, and conflicts with the queues.
7. **Methodology approved as a research direction only.**
   - Formula: `W' = W_base + λ × (W_AgentWorld_official − W_Qwen3.6_official)`, λ ∈ {0.5, 1.0}.
   - Tensors: `ffn_gate_exps`, `ffn_up_exps`, `ffn_down_exps`.
   - Never touched: attention, DeltaNet, embeddings, tokenizer.
   - Router: the original as control, the interpolated router as a separate variant, HARC only on a measured
     routing problem.
   - The shared expert only as a separate variant, never implicitly.
   - Expert selection as in §2.3, score and thresholds fixed before any benchmark result.
   - The best experts before REAP are not assumed to stay the best after REAP.
   - **Quantisation.**
     - No interpolation on Q4 values.
     - Deltas from the official BF16 weights.
     - Only the needed tensors are rebuilt, and re-quantised with llama.cpp's own code and settings.
     - Unchanged tensors keep their bytes. Hashes, mapping and GGUF integrity are verified.
     - **The λ = 0 control must be identical to the original.** If rebuilding and re-quantising alters the model at
       λ = 0, the comparison is invalid and must be fixed before any experiment.
     - Consequence for §2.5: W_base is the dequantised base expert, and re-quantisation runs only on experts with
       λ ≠ 0. The λ = 0 run must produce a byte-identical GGUF, checked by sha256. A separate "re-quantise only"
       control, λ = 0 forced through the quantiser, measures the quantiser's own effect.
8. **REAP orders, owner's labels:** **A = transplant → REAP**, with the REAP scores recomputed on the transplanted
   model; **B = REAP → transplant**. These replace the labels of §2.6. No REAP operation is authorised now.
   - **Erratum (owner, 2026-11-16):** the canonical convention is **A = Qwen3.6 → REAP → transplant** and
     **B = Qwen3.6 → transplant → REAP recomputed**, as in the frozen PHASE4_REAP_PLAN §4. The letters above are
     superseded; the content of both orders is unchanged.
9. **Future criteria.**
   - DEV agent-dev-24-v1 and held-out agent-v1, each 24 episodes, target `ceil(1.3 × baseline)` on both, one final
     held-out confirmation.
   - Protected: coding, reasoning, thinking, Italian and English, Chinese by the frozen criteria, refusals, tool-call
     format, 32k context, held-out composite not below the base.
   - **Simulation leakage**: the model must not invent terminal or tool output, must wait for real tool results,
     and must keep executed and hypothesised actions apart.
   - **Speed**: decode at 32k at least the base's, prefill and decode reported separately, no speed claim without
     repeatable measurements.
10. **After T0-a, agent-dev-24-v1 and T0-c: stop and report.** No other activity before a new explicit
    authorisation.
