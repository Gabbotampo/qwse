# Phase 4 — ctx32k-dev-v2 preflight final specification (2026-11-21)

**Status: implemented and synthetically tested for the original base model only. The full ctx32k-dev-v2 runner stays
blocked**: not authorised, exit 30.
- Spec: `phase4/specs/ctx32k_preflight_v1.json`, sha256 `b8f11b229e8f53401316aa12d51e4c216dc8e52e7518548c1380f68ff774c3d9`.
- Freeze: `FROZEN_ctx32k-preflight-v1.sha256`.
- Code: `scripts/ctx32k_token_preflight.py::preflight_base`.
- No model file is opened, no tokenizer runs, no held-out prompt is involved.

## 1. Admitted model

Only `models/candidates/huihui-qwen3.6-35b-a3b-abliterated/Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf` with
full sha256 **`17409d9bf3128e9d6b67404da70079d97b158047379dcb6560657759e04f34b5`**.
- The value comes from `FROZEN_t1-spec-v1.sha256`, where it is recorded. It also appears in the rr1 runners'
  integrity checks.
- The preflight compares the hash it is **given** by the caller. In a future authorised run, the caller computes it
  from the file. This session never hashed or opened the model.

## 2. Frozen inputs

| item | value |
|---|---|
| official counts | `results/ctx32k_v2_token_counts_official.json`, sha256 `712c1a44182d324cad834d0d622896bdbbfa9b57fa688c4026ec6fbbf37edce4` (FROZEN_ctx32k-dev-v2) |
| task files | `ctx32k_dev_v2.py` `47245af8…`, `ctx32k_dev.py` `4a5acf24…` (FROZEN_ctx32k-dev-v2) |
| benchmark, limits | `ctx32k-dev-v2`, context 32 768, output budget 2 048 |
| items | `ctx32k2_d10`: 99 396 chars, needle 0.104, seed 3201, **29 743** tokens; `ctx32k2_d50`: 99 896, 0.49, 3202, **29 816**; `ctx32k2_d90`: 99 264, 0.902, 3203, **29 607** |
| reference records | `results/t0a_q36_35b_ctx32k_v2/ctx32k_v2_tokens.json` and `results/rr1_q36_35b_ctx32k_v2/ctx32k_v2_tokens.json`. Two runs of the frozen runner with the real GGUF tokenizer (2026-11-16, 2026-11-20); **byte-identical** (sha256 `36e7a187…`); frozen too. |

The counts in all three sources agree item by item: official tokenizer, GGUF run of 2026-11-16, GGUF run of
2026-11-20.

## 3. Validity: all must hold

- The spec's hash equals its frozen hash.
- The model sha256 equals the admitted value exactly (full 64 hex digits).
- The benchmark is `ctx32k-dev-v2`, the context 32 768 and the budget 2 048.
- The items are exactly the three ids, with no missing, extra or duplicate item.
- Each item's chars, needle position and seed equal the reference. The prompt's length equals the reference chars.
- The counts file matches its frozen hash and gives exactly the spec's counts.
- Each count + 2 048 ≤ 32 768. The frozen rule, first failure refusing, is that of `preflight()`.

## 4. Refusals (tested)

The preflight refuses:
- a wrong, truncated or unknown model hash;
- an unknown benchmark version;
- another context or budget;
- a missing, extra or duplicated item;
- a changed chars, prompt length, seed or needle;
- counts disagreeing with the spec;
- a changed spec (hash).

**Limit of the prompt check.** The freeze-time items hash (`a8f3a36c…`, PHASE4_T0C2_T0B) was recorded without its
exact encoding, so it cannot be recomputed reliably. The check therefore uses the per-item attributes recorded by the
two runner records, together with the frozen task files. A per-item prompt hash should be recorded at the first
authorised run.

## 5. Future F-B variants

The frozen counts may be reused for a variant **only if** a future build authorisation guarantees, and the variant's
build manifest records:
- the tokenizer unchanged: vocabulary, merges and special tokens;
- tokenizer configuration and metadata identical;
- prompts and benchmark identical.

**This authorisation reads no variant's metadata or weights.** A different model or tokenizer needs a new check with
its real tokenizer. `preflight_base` refuses any other hash.

## 6. Tests

`phase4/tests/test_ctx32k_preflight.py`, `FinalSpec` (4 tests):
- the base hash with the frozen counts is accepted;
- every refusal of §4;
- the spec's hash check;
- the **real** spec and real counts file: base hash accepted (29 743 / 29 816 / 29 607), any other hash refused, the
  spec's model hash present in `FROZEN_t1-spec-v1`.

Full file: 15 tests.
