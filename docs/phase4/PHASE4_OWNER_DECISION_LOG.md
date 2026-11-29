# Phase 4 — owner decision log (append-only)

**Rules for this file:**
- Entries are only appended. Existing entries are never edited or removed. A change of position is a new entry that
  refers to the earlier one.
- This file does not replace `PHASE4_DECISION_LOG.md` (the historical index), which is not edited, nor any frozen
  document.
- An entry records a decision taken explicitly by the owner. It authorises nothing beyond its stated scope.

---

## P4-OD-1 — Phase 4 stays open (2026-11-23)

| field | value |
|---|---|
| date | 2026-11-23 |
| identifier | `P4-OD-1` |
| status | `ACCEPTED` |
| source | the owner's explicit decision in the conversation of 2026-11-23, after `PHASE4_COMPLETION_AUDIT.md` (sha256 `9dd8aa37ea04599417c3c8c7930c9ca7f25a699527ee6ed8cf06fa143765fe75`) |

**Decision:**
- Phase 4 state is **`OPEN — OUTCOME C`**.
- The original Phase 4 scope is kept; its objectives are **not** transferred to Phase 5.
- The planned path remains **`C8 → T1-a → T1-full → REAP → T3`**.

**Rationale:**
- The main objective has not been executed: build and evaluate a variant with agentic and coding gains while the
  other capabilities stay protected.
- F1 and F2 are completed supporting investigations. They do not complete Phase 4.

**Scope:** Phase 4 as defined by the frozen plan and the recorded amendments (`PHASE4_COMPLETION_AUDIT.md` §2).

**Limitations:**
- The path above is the planned design route, **not an authorisation** to run any of its steps.
- Each step needs its own explicit authorisation.

**Operational consequences:**
- Phase 4 is not declared closed.
- C8, T1-a, T1-full, REAP and T3 stay not authorised.

---

## P4-OD-2 — formal acceptance of the lineage limitations (2026-11-23)

| field | value |
|---|---|
| date | 2026-11-23 |
| identifier | `P4-OD-2` |
| status | `ACCEPTED_AS_LIMITATIONS` |
| source | the owner's explicit decision in the conversation of 2026-11-23 |

**Limitations accepted.** They are recorded as limitations and not strengthened into conclusions.
1. The exact parent revision of AgentWorld (`Qwen/Qwen-AgentWorld-35B-A3B`) is **not identifiable** from the
   available public sources.
2. **F-B**, `W′ = W_base + λ(W_AW − W_Q36)`, remains an **interpolation between published checkpoints**, not
   AgentWorld's own delta.
3. The F1 and F2 conclusions hold **only** for the 361 small tensors and for the 108 matrix comparisons on the 9
   sampled layers.
4. The **0/20** result on refusal-dev (correct refusals of disallowed requests) is a documented safety limitation.
   Accepting it as a historical datum **does not waive future safety requirements**.

**Also recorded:** H3 and H4-early **remain indistinguishable** on the current evidence.

**Rationale:**
- the completion audit, §6–§7;
- F1 `PHASE4_F1_COMPLETION_REPORT.md` §D;
- F2 `PHASE4_F2_CUMULATIVE_9_LAYER_REPORT.md` §6, §7 and §9.

**Scope:** the lineage sub-investigation of Phase 4 and the interpretation of F-B.

**Limitations of this decision:** it **does not authorise** new weight reads, nor further attempts to identify the
parent.

**Operational consequences:**
- No further lineage measurement is planned.
- T1 specifications stay as frozen (F-B as interpolation).

---

## P4-OD-3 — suspension of the overlapping Phase 5 activities (2026-11-23)

| field | value |
|---|---|
| date | 2026-11-23 |
| identifier | `P4-OD-3` |
| status | `ACCEPTED` (in force until a new explicit decision) |
| source | the owner's explicit decision in the conversation of 2026-11-23 |

**Decision.** Until a new explicit decision:
- no **M1** for D1/D2;
- no **E8**, nor any other experiment that re-proposes the T1-a objective;
- no **E0–E9** variants;
- no real merges;
- no benchmarks or inference for those variants.

**Rationale:**
- Phase 5 must not pursue Phase 4's capability objective in parallel.
- The overlap was found in the completion audit, §9.

**Scope:** Phase 5 activities that overlap the T1-a / capability objective.

**Limitations:**
- The research and preparation already completed in P5-PRE **stay valid and are not undone**: headers, census,
  gate/up check, synthetic merger, watcher v2, designs, and decision D3 in `docs/phase5/research/PHASE5_OWNER_DECISION_LOG.md`.
- This decision does not change D3.

**Operational consequences:**
- D1, D2 and D4–D9 of `PHASE5_TECHNICAL_AUDIT_AND_ROADMAP.md` §E5 are suspended as far as they serve the variants
  above.
- No Phase 5 technical activity on variants may start.

---

## P0-D1 to P0-D5 — P0 parameters (2026-11-24)

| field | value |
|---|---|
| date | 2026-11-24 |
| source | the owner's explicit decisions in the conversation of 2026-11-24, after `PHASE4_P0_EXECUTION_PROCEDURE.md` (sha256 `ba65408824c05c0bfc7569df5b42085fa653795c1380d50520643cb3b80da814`) |
| scope | the parameters of a **future** P0 run only |
| limitation | **P0 stays NOT AUTHORISED.** These decisions fix parameters; they do not authorise running janas-bench, loading the model or any benchmark. Phase 4 stays `OPEN — OUTCOME C` |

| id | status | decision | operational consequence |
|---|---|---|---|
| **P0-D1** | `ACCEPTED` | janas configuration: **P = 4096, G = 64, C = 8192, R = 1**. Command: `janas-bench <absolute path>/model.jns --prompt 4096 --gen 64 --ctx 8192 --rounds 1 --no-npu --cache 6.1` | no flag or value may change without a new owner decision |
| **P0-D2** | `ACCEPTED` | private directory `~/.local/state/qwse/rr1-runs/<date>_p0-<id>/`, unique per run, `0700`, with `sup/`, `work/`, `janas_state/`, `tmp/`, the manifest and the final results | no report in the repository or in the user's Janas cache |
| **P0-D3** | `ACCEPTED` | systemd **`RuntimeMaxSec=1200`** on the scope, kept **together with** the supervisor's 1200-s monotonic limit | a second safety net; it replaces neither the supervisor nor the thermal guard |
| **P0-D4** | `ACCEPTED` | **`MemoryMax=11G`** on the scope; if reached, the session stops and the event is recorded | the limit is never raised automatically; no user process is touched to free memory |
| **P0-D5** | `ACCEPTED` | the current hashes of the components without a frozen reference are registered in a **separate snapshot** (path, size, full sha256, date, provenance, commit, reference status): at least `rr1_guarded_scope.sh`, `run_rr1_regression.sh`, `qwse_private.py`, `janas-bench`; for `janas-server` and `thermal_guard.py` the existing references are kept | an identification fingerprint approved by the owner, **not** a change to `FROZEN_phase4-plan`, `FROZEN_phase4-dev` or the test-safety manifests. `model.jns` is not read now; its sha256 is checked against `da1fc9d1…` at the start of an authorised P0, before the model is loaded |

---

## P0-D6 and P0-D7 — swap policy and the scope of the 1200-s limit (2026-11-24)

| field | value |
|---|---|
| date | 2026-11-24 |
| source | the owner's explicit decisions in the conversation of 2026-11-24, after `PHASE4_P0_FINAL_READINESS_REVIEW.md` (notes 1 and 2 of its §6) |
| limitation | **P0 stays NOT AUTHORISED.** Phase 4 stays `OPEN — OUTCOME C` |

| id | status | decision | operational consequence |
|---|---|---|---|
| **P0-D6** | `ACCEPTED` | the swap policy of the rr1 suites is kept: **`MemoryMax=11G`, no `MemorySwapMax`**, swap behaviour unchanged from rr1. During P0 the following are recorded where available: RAM current and peak, swap current and peak, any `MemoryMax` event, any memory-caused interruption | the existing memory limits are not changed. `MemoryMax=11G` is **a RAM limit, not a RAM+swap limit**. The report keeps the RAM limit and the swap use apart. High swap use is a diagnostic datum and never changes parameters automatically |
| **P0-D7** | `ACCEPTED` | the 1200-s limit covers **only the guarded P0 session**. **Inside:** model loading, warm-up, the Janas measurements, thermal recording, and finalising the session's results. **Outside:** preflight, hash checks, the full sha256 check of `model.jns`, preparing the private directory, and the cooling wait (up to 900 s) | the limit is enforced by **both** the supervisor (1200-s monotonic) and systemd (`RuntimeMaxSec=1200`). They protect the same session, and neither can extend the other. The cooling wait stays outside the session and never allows unsafe thermal conditions to be ignored |

---

## P0-D8 — P0 run identifier format (2026-11-24)

| field | value |
|---|---|
| date | 2026-11-24 |
| identifier | `P0-D8` |
| status | `ACCEPTED` |
| source | the owner's explicit choice of **option B** in the conversation of 2026-11-24, after the P0 preflight that showed the two formats could not both hold (`qwse_private.py newrun` names directories `<YYYY-MM-DD>_<run id>`) |
| limitation | **P0 stays NOT AUTHORISED.** Phase 4 stays `OPEN — OUTCOME C`. No other decision P0-D1 to P0-D7 changes |

**Decision:**

| item | format | example (from the preflight proposal) |
|---|---|---|
| run id | `p0-YYYYMMDD_HHMMSS` | `p0-20261124_153717` |
| directory | `~/.local/state/qwse/rr1-runs/YYYY-MM-DD_p0-YYYYMMDD_HHMMSS/` | `~/.local/state/qwse/rr1-runs/2026-11-24_p0-20261124_153717/` |
| systemd unit | `qwse-p0-YYYYMMDD_HHMMSS` | `qwse-p0-20261124_153717` |

**Rules:**
- The actual identifier is **generated at execution time** from the real local date and time.
- **A run id or directory already assigned, or already existing, is never reused.** `qwse_private.py newrun` refuses
  an existing directory.

**Rationale:** consistency with P0-D2 (`~/.local/state/qwse/rr1-runs/<date>_p0-<id>/`), which the procedure already
uses (`p0-<id>`, `qwse-p0-<id>`).
