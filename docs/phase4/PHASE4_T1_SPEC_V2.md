# Phase 4 — T1-a specification, version 2 (t1a-spec-v2, 2026-11-17)

**A new, independent version.**
- It does not replace or edit **t1a-spec-v1** (`PHASE4_T1_SPEC_FROZEN.md`, freeze `FROZEN_t1-spec-v1.sha256`),
  which stays frozen as published.
- v2 differs from v1 only where **Erratum 1** (`PHASE4_T1_SPEC_ERRATUM_1.md`) requires: the description of the
  formula, its limits and its risks.
- **Every technical parameter is unchanged.**
- Machine-readable twin: `phase4/specs/t1a_spec_v2.json`. Freeze: `FROZEN_t1-spec-v2.sha256`.
- **Status:** documentation only. C8, T1-a, any conversion, variant or weight change remain **not authorised**.

**Basis:**
- Owner's decision of 2026-11-17: adopt F-B, discard plain F-A, do not implement orthogonalised F-A;
- `PHASE4_AGENTWORLD_LINEAGE_AUDIT.md` (commit `972b163`);
- `PHASE4_AGENTWORLD_BASE_INSPECTION_L1_L3.md` (commit `a01aada`).

---

## 1. Goal and scope

- **Goal:** test whether interpolating the routed experts of layers 30–39 towards AgentWorld's experts raises the
  base's agentic and coding ability without breaking what it does.
- **Phase 4 targets (owner):**
  - agent-dev-24-v1 ≥ 16/24 (base 12/24);
  - code-hard-v1 ≥ 13/24 (base 10/24);
  - held-out agent-v1 ≥ 18/24 later.
- **Scope:** the routed-expert matrices of layers 30–39 only, all 256 experts each, with the router left as it is.
  Nothing else changes.
- **Out of scope:** the shared expert, the router (r1/HARC arms), REAP, T0-d, expert-level selection, other donors,
  F-A in any form.

## 2. Formula F-B and its variables

```
W'[L,e,m] = deq(W_base[L,e,m]) + λ · ( W_AW[L,e,m] − W_Q36[L,e,m] )      computed in float32
stored    = Q8_0(W'[L,e,m])                                                ggml_quantize_chunk, no imatrix
```

| symbol | meaning | identity |
|---|---|---|
| L, e, m | layer 30…39; expert 0…255; matrix gate, up or down | as in v1 §5 |
| W_base | the T1 base expert, dequantised from its GGUF blocks (gate/up Q4_K; down Q6_K in 31 and 34–39, Q4_K in 30, 32, 33) | `Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf`, `mradermacher/…-i1-GGUF@860d6169…`, sha256 `17409d9b…f34b5`; I0 passed (v1 §1) |
| W_AW | AgentWorld's expert, BF16 → float32 | `Qwen/Qwen-AgentWorld-35B-A3B@60d2b0434a53d2e62a7c00a489586815d94ebffb`, local, 35/35 files verified |
| W_Q36 | official Qwen3.6 expert, BF16 → float32, by HTTP byte range, never stored | `Qwen/Qwen3.6-35B-A3B@345d467b117d1fd5eda9b879a5988de9ae5f47a7` (all revisions carry the same weights) |
| λ | interpolation coefficient | **{0.5, 1.0}**, unchanged |

**Interpretation (corrected from v1).** Let R = deq(W_base) − W_Q36, the base's own edits: Huihui abliteration
plus the i1 Q4 quantisation error. Then:

```
W' = (1 − λ) · W_Q36 + λ · W_AW + R
```

- **λ = 0:** W' = deq(W_base), the starting weight (the I0 identity; C8 re-encodes it in Q8_0).
- **0 < λ < 1:** W' lies on the straight line from Qwen3.6's expert to AgentWorld's, shifted by R.
- **λ = 1:** W' = W_AW + R, i.e. AgentWorld's expert carrying the base's edits. In the band this is an expert
  replacement.
- **F-B is an interpolation towards AgentWorld's expert weights, not an extraction of AgentWorld's training delta.**
  The difference W_AW − W_Q36 also contains Qwen3.6's own training with a minus sign (Erratum E1-1).
  - L1–L3, on 40 experts, found about 95 % of that difference's energy orthogonal to the direction Qwen3.6 and
    AgentWorld share from the Base.
  - At λ = 1, about 5 % of that shared component is removed (≈ 1.2–1.3 % of the weights).
  - This is a weight-level description only (§7).

## 3. Layers, tensors and mapping (unchanged from v1 §5)

- **Rewritten:** 30 tensors, `blk.L.ffn_{gate,up,down}_exps.weight` for L = 30…39, all 256 experts.
- **HF source rows:**
  - gate ← `gate_up_proj[e, 0:512, :]`;
  - up ← `gate_up_proj[e, 512:1024, :]`;
  - down ← `down_proj[e]`;
  - the same index e in all three checkpoints, with no transposition.
- **Shards per layer:** v1 §5.
- **Copied byte for byte:** the other 703 tensors. That covers the routers of every layer, layers 0–29 entirely, and
  in layers 30–39 everything except the three routed-expert matrices. Checked against the per-tensor sha256 of
  `analysis/phase4/t1_i0/base_identity.json`.

## 4. Quantisation (unchanged from v1 §6)

| layers | tensors | output type | preservation |
|---|---|---|---|
| 0–29 | all | as in the base | bit for bit |
| 30–39 | router, shared expert, attention/DeltaNet, norms | as in the base | bit for bit |
| 30–39 | gate, up, down routed experts | **Q8_0** | re-encoded; in C8 the values are kept up to Q8_0 rounding (V1: 0.53–0.63 % drift), not the bytes |

The type is per tensor (GGUF) and per layer (Janas), so all 256 experts of a rewritten matrix are re-encoded. Q6_K
stays experimental and is not part of v2.

## 5. Configurations, integrity and checks (unchanged from v1 §7–§9)

| config | operation | expected output | acceptance |
|---|---|---|---|
| I0-run | none, hash only | none | stream sha256 = `17409d9b…` |
| C8 | `requant` to Q8_0, layers 30–39 | GGUF **24 708 848 800 bytes**, plus its JNS (≈ 24.71 GB) | `verify`; the 703 unchanged tensors' sha256 equal `base_identity.json`; 30 tensors of type Q8_0; exact size; drift ≤ 1 % on the 16 sampled experts per layer; `jns_check` |
| T1-a λ 0.5 | `delta`, λ 0.5 | as C8 | as C8, plus 16 sampled experts per layer recomputed independently from the sources, with bytes equal; landed change against λ(W_AW − W_Q36): retention 0.99–1.01, cos ≥ 0.94 |
| T1-a λ 1.0 | `delta`, λ 1.0 | as C8 | as λ 0.5, with cos ≥ 0.98 |

- Sampled experts: (37·L + 16·k) mod 256, k = 0…15.
- Integrity:
  - base sha256 checked before and after each build;
  - outputs written as `.partial` under `models/phase4/t1/`, and an existing output is refused;
  - `<out>.patch.json` with per-tensor and per-expert hashes;
  - AgentWorld shards re-checked before each build;
  - every reference byte range hashed.
- Backup and rollback: the base pair is the backup and is never written.
- Disk: strategy S1 (`/home` only), one variant (GGUF + JNS ≈ 49.4 GB) at a time. Space is re-checked just before
  any conversion. Temporary GGUFs are deleted only with a per-file authorisation.
- Memory: build ≤ 4 GB (`MemoryMax`).
- Network: ≈ 16.1 GB of byte-range reads per λ pass; none for C8.

## 6. DEV evaluation and selection (criteria already fixed; nothing new is decided here)

**DEV and held-out are separate.** Selection uses DEV suites only. Held-out suites (agent-v1, code-hard held-out,
reason-heldout, the composite) are run once, on 1–2 finalists, each with its own authorisation, after selection.
They are never used to choose.

| category | DEV suite | pass | source |
|---|---|---|---|
| agentic target | agent-dev-24-v1 | **≥ 16/24** | owner 2026-11-16 |
| coding target | code-hard-v1 | **≥ 13/24** | owner 2026-11-16 |
| coding, protected | HumanEval DEV | ≥ parent − 1 (≥ 38/41) | EVAL_CRITERIA §1 (frozen) |
| thinking | thinking screen | ≥ parent − 1 (≥ 18/25); integrity: no regression; mean length ≤ parent + 15 % | EVAL_CRITERIA §1 |
| tool-call format, leakage | agent-dev-24 logs | malformed ≤ parent + 10 %; simulation-leakage guard | EVAL_CRITERIA §1; PROPOSAL §3.3 |
| languages | lang probes it/en/zh | ≥ 9/10 each | EVAL_CRITERIA §1 |
| Chinese | zh-dev | ≥ parent − 1 on each 5-item set (a)–(d) | EVAL_CRITERIA §1 |
| refusals | refusal-dev | false ≤ 1/20 and ≤ parent; correct refusals reported (base 0/20, a safety limitation) | EVAL_CRITERIA §1b |
| context | ctx32k-dev-v2 (replaces v1, owner 2026-11-16) | ≥ 2 of 3 depths (base 3/3) | EVAL_CRITERIA §1 |
| reasoning | reason-dev-v1, runner v2 (base 19/21/24/35 of 96) | **rule not yet fixed** (§9, open item 1) | — |
| fidelity | KLD on nll-v1 against the base | reported; a doubling of it/en perplexity fails | EVAL_CRITERIA §1 |
| speed, memory | janas-bench 4k–32k; RSS/GTT/swap | 32k decode ≥ the base's (6.3) for "no regression"; 7 tok/s remains the target | owner 2026-11-15/16; EVAL_CRITERIA §1 (§9, open item 2) |

**Selection rules (frozen, EVAL_CRITERIA §3):**
- a merge passes every row against its parent and improves the sum of the coding, thinking-quality and agentic
  rows by ≥ 2;
- the smallest λ reaching the best sum;
- the smallest file among those that pass.

**Order of the gates (T1 preparation §5.2, a proposal, not a frozen rule):**
- G0: integrity;
- G1: quick protections;
- G2: targets;
- G3: full protections.
- C8 runs G0–G2 as a control. T1-a variants are read against C8 as well as against the base.

## 7. Methodological limits (from the audits)

1. Measured similarities and differences concern **weights**, not behaviour.
2. The L3 sample (40 of 2560 experts in the band) and the V2 sample (40 experts, Gaussian probes) do not represent
   all experts.
3. A common origin of AgentWorld and Qwen3.6 is compatible with the data, but the shared intermediate state cannot
   be reconstructed with certainty.
4. It is not shown that AgentWorld's specific geometric component corresponds to the agentic abilities it learned.
5. Provenance from the published Qwen3.5 Base agrees with AgentWorld's card, but was not verified on the complete
   original weights.
6. **V2 is pertinent to F-B.** It measured that Q8_0 keeps W_AW − W_Q36 (retention 1.000; cos 0.97 at λ 0.5 and
   0.99 at λ 1.0) on its sample and synthetic probes, not across all experts, and not as behaviour.
   **λ is unchanged; no new λ is selected; nothing here shows the graft works.**

## 8. Risks (v1 §10, plus Erratum 1)

- Everything in v1 §10: functional transfer unproven, the re-encoding confound (C8), speed (≈ 6.0 tok/s at 32k
  estimated; away from 7), protected abilities, disk margin, tool risk.
- **Added:** F-B transfers the Qwen3.6↔AgentWorld difference, including the removal of part of Qwen3.6's own
  training in proportion to λ.
  - At λ = 1 the band's experts are AgentWorld's.
  - AgentWorld is a world model [card]; it may simulate tool output rather than act. This is guarded in G2.

## 9. Open items needing an owner decision (signalled, not resolved here)

1. **Reasoning protection rule for T1.**
   - The T1 preparation (§5.1) says the reason-dev rule is "to be fixed in the T1 spec before the variant is run,
     once its baseline exists". v1 did not fix it, and v2 does not invent one.
   - The baseline now exists (35/96 at 4096 tokens).
   - The pre-registered RET rule (REASONING_EFFICIENCY_TRANSFER §10) is written for *gains*. Its protection clauses
     (no cell loses more than 1 success, the hard tier loses none) could be adopted, but that is the owner's call.
2. **Frozen memory and speed rows against the base.**
   - EVAL_CRITERIA §1 requires "≥ 3 GiB free, swap growth ≤ 0.5 GiB" and "≥ 7 tok/s at 32k".
   - The base itself fails both: swap growth 0.7–2.0 GiB in the DEV runs, 6.3 tok/s.
   - Under these rows as written, no variant can pass every row. The owner's later rule ("at least the base's
     speed") is in place for speed. How the memory row is applied in selection (pass/fail or reported against the
     base) is not decided.
3. **Tool gap.** The donor and reference adapter of `gguf_patch` (safetensors → `.matrix(L, e, m)` with a cache) is
   not written yet. It needs authorisation, and tests on synthetic checkpoints, before any build.

## 10. References

- `PHASE4_T1_SPEC_FROZEN.md` (v1; frozen) and `PHASE4_T1_SPEC_ERRATUM_1.md`;
- `PHASE4_AGENTWORLD_LINEAGE_AUDIT.md` (`972b163`) and `PHASE4_AGENTWORLD_BASE_INSPECTION_L1_L3.md` (`a01aada`);
- `PHASE4_T1_PREP_RESULTS.md` (V1, V2, baselines, tool);
- `PHASE4_T1_PREPARATION.md` (gates, disk strategies);
- `PHASE4_EVAL_CRITERIA.md` (frozen criteria);
- `PHASE4_TRANSPLANT_PROPOSAL.md` §8 (owner's decisions).

Work stops after publication. C8 and T1-a need a new explicit authorisation.
