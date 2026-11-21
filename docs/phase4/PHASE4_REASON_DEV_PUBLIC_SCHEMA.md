# Phase 4 — reason-dev public schema (2026-11-21)

- Source schema `reason_dev/2`, added to `scripts/rr1_benchmark_summary.py`.
- JSON Schema: `phase4/specs/reason_dev_public_schema.json`, local; its structure is reproduced below.
- The public document is `qwse-public-benchmark-summary/1`, like the other four schemas.
- Derived **only from the code** that writes `reason_dev.json` (`benchmarks/harness/run_reason_dev.py`, runner v2,
  frozen). No real run was made to get an example.

## 1. Raw structure (from the code)

**Top level:** `task_set` ("reason-dev-v1 (DEV)"), `runner` ("v2"), `items_sha256`, `model` (local path), `trace`
(`temperature`, `top_k`, `top_p`), `seeds`, `budgets`, `env`, `started`, `records`, then `summary` and
`load_seconds` once the run has progressed.

**`records[]`:** `id`, `area`, `tier`, `seed`, `closed`, `think_tokens`, `answer_tokens`, `natural_correct`,
`repetition_8`, `trace` (**reasoning + answer text**), `finish_reason`, `trace_timings`, `budgets{b: {source,
correct, premature, [answer (text), timings]}}`, `wall_s`.
- **`think_tokens` counts the reasoning only**: `token_ids(think)`, where `think` is the reasoning content alone.
- `answer_tokens` counts the natural answer only.
- The two are never summed or swapped.

**`summary`:** `attempts`, `problems`, `unclosed`, `acc@<b>{successes, of, per_problem, cells, premature}`,
`median_think_tokens_natural_correct`, `median_think_tokens_all`, `mean_decode_tps`.

## 2. Published (allowlist)

| key | content |
|---|---|
| `benchmark` | `{"id": "reason-dev", "version": "v1", "task_set": "reason-dev-v1"}` |
| `dataset` | `items_sha256` (the frozen DEV items hash), `split: "dev"` |
| `model` | `id` (last two path components, validated), `sha256` only if given by the caller |
| `result` | `complete: true`, `problems`, `attempts`, `unclosed`, `budgets{"512","1024",…: {successes, of, premature, cells{<area>_<tier>: {correct, of}}}}`, `median_reasoning_tokens_natural_correct`, `median_reasoning_tokens_all` |
| `generation` | `temperature`, `top_k`, `top_p`, `seeds`, `budgets` |
| `performance` | `mean_decode_tps`, `load_seconds` |
| `items[]` | `id`, `area`, `tier`, `seed`, `closed`, `reasoning_tokens` (= `think_tokens`), `answer_tokens`, `natural_correct`, `repetition_8`, `finish_reason`, `wall_s`, `budgets{b: {source, correct, premature}}` |
| `tools`, `hardware`, `sanitization` | as for every schema |

## 3. Never published

- `records[].trace` (chain of thought and answer);
- `budgets.*.answer` (cut answers);
- per-call timings;
- prompts (not even present in the raw file);
- `env`, `started`, the model path;
- free text of any kind;
- held-out data (the runner never produces any).

## 4. Rules

**Allowlist only.** Unknown keys at any level read are an unknown schema (exit 3, nothing published). So are unknown
values of:
- `area` (maths / logic / deduction / planning / code / debug);
- `tier` (easy / hard);
- `finish_reason` (stop / length / null);
- `budgets.*.source` (natural / cut);
- `runner`;
- `task_set`.

A held-out task set is refused.

**Only complete runs are published.** All of the following must hold, otherwise the file is refused:
- `summary` present;
- every problem × every seed present exactly once, with `attempts` = records;
- `per_problem`, `successes`, `of`, `premature`, `cells` and `unclosed` **recomputed from the records and equal**;
- budget keys equal to the run's budgets;
- a cut budget carries its answer;
- `natural_correct` implies `closed`;
- record ids match their area and tier.

**Types and ranges are checked**, as for the other schemas. NaN, Infinity, duplicate keys, truncated or empty
input are all refused.

## 5. Tests (`phase4/tests/test_reason_dev_private.py::ReasonSchema`, synthetic)

- **Valid input:** only the allowlisted keys; the reasoning, answer and cut-answer markers, the home path and the
  timings are absent; `reasoning_tokens` equals `think_tokens`; the budget totals are right; the output's properties
  equal the JSON Schema's.
- **19 refusal cases:**
  - unknown fields (top level, record);
  - unknown values (finish reason, area, source, runner, held-out task set);
  - incomplete runs (no summary, missing record);
  - missing, text or negative token counts;
  - inconsistent `per_problem`, `successes` or `unclosed`;
  - duplicate record; budget keys differing; correct-but-unclosed; id not matching its area;
  - plus truncated and empty input, NaN and Infinity.
