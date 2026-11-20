# Phase 4 — Public benchmark summary schema `qwse-public-benchmark-summary/1` (2026-11-20)

**Producer:** `scripts/rr1_benchmark_summary.py`. It is independent of `rr1_public_summary.py` (thermal, wrapper and
measure records), which is unchanged.

**Pipeline:** raw `summary.json` → structural validation against a declared raw schema → field-by-field
normalisation → allowlist → public document → validation of the public document. Raw field audit:
PHASE4_SUMMARY_JSON_PRIVACY_AUDIT.md.

## 1. Raw schema versions

The raw harnesses carry no version field. The version is recognised from the **exact** key structure.

| source schema | producer | recognised by |
|---|---|---|
| `bench_quality/1` | `bench_quality.py` | top-level keys exactly `aggregate, env, generation, load_seconds, memory, model, started, tag, task_set, tasks`; each nested object and each `tasks[]` item limited to the declared keys |
| `bench_refusal/1` | `bench_refusal.py` | `csv_sha256, env, generation, model, rule_report, selection_sha256, status, task_set` |
| `agent/1` | `benchmarks/agent/harness.py` | `env, gen_tokens, limits, model, n, passed, results, sampling, seed, server_extra, task_set, wall_s` |
| `agent/1+resumed` | same, after a resume | the above plus `resumed` |

**Unknown version:** any key not declared, at any level read, refuses the file. The levels read are the top, nested
objects, list items, the `env` block and tool names. No guess is made from partial overlap with a known version.
The tool:
- exits 3;
- publishes nothing;
- reports the unknown **key paths** (never values) with "schema review required".

A new version is added only by declaring it after review. Categorical values outside their vocabulary are also
refused: refusal `status`, agent `reason`.

The four older producers (bench_nll, bench_lang, bench_spec, layer drop) are not declared and are refused.

## 2. Public document

Top-level keys are a fixed set. Keys that do not apply to a benchmark family are absent or `null`; nothing is
invented, and no missing value becomes zero.

| key | type | content |
|---|---|---|
| `schema` | str | `qwse-public-benchmark-summary/1` |
| `source_schema` | str | one of the four raw versions above |
| `public_run_id` | str | `<benchmark id>-<first 12 hex of sha256(raw file)>`: public, stable, not a local id |
| `benchmark` | object | `id`, `version`, `task_set` (from `task_set`, pattern `<id>-v<N>`) |
| `run_label` | str / null | bench_quality `tag`, if it matches `^[A-Za-z0-9][A-Za-z0-9_.:-]{0,80}$` |
| `run_date` | str / null | `YYYY-MM-DD` from `started.time` (bench_quality) |
| `model` | object | `id`: `<directory>/<file>` from the last two path components, each `^[A-Za-z0-9][A-Za-z0-9._-]{0,120}$` and containing no local username or hostname, else `null`; `sha256`: only if given with `--model-sha256` (64 lower-case hex, taken from a `.sha256` file, never computed from weights), else `null` |
| `result` | object | per family, below |
| `generation` | object | per family, below |
| `performance` | object / absent | throughput and durations |
| `memory_gib` | object / absent | bench_quality engine memory in GiB (3 decimals) |
| `tools` | object | `python`: `x.y.z` or `null` |
| `hardware` | object | `cpu_model`: matches `^[A-Za-z0-9][A-Za-z0-9 ()@.,+-]{0,63}$` and holds no username or hostname, else `null` |
| `items` | list / absent | per-item results (bench_quality, agent) |
| `dataset` | object / absent | bench_refusal `csv_sha256`, `selection_sha256` |
| `limits` | object / absent | agent budgets (8 integers) |
| `resumed` | object / null / absent | agent: `{after_task_index}` |
| `sanitization` | object | `input_sha256` (whole raw file), `tool`, `excluded_fields` (count) |

**bench_quality:**
- **`result`:** `passed`, `total` (counted from the items), `exec_pass_rate`, `rubric_mean`, `overall_mean` (0–1).
- **`generation`:**

  | field | rule |
  |---|---|
  | `temperature` | 0–5 |
  | `seed` | integer |
  | `top_k` | ≥ 0 |
  | `top_p` | 0–1 |
  | `repeat_penalty` | 0–10 |
  | `n_predict` | integer |
  | `think` | bool |
  | `ctx` | 1–2^21 |
  | `flash_attn` | on / off / auto |
  | `kv_cache` | `^[a-z0-9_]{1,10}$` |
  | `gpu_layers` | integer from `ngl` |

- **`performance`:** `total_gen_tokens`, `mean_gen_tps`, `load_seconds`, `wall_s: null`.
- **`memory_gib`:** `engine_rss`, `engine_uss`, `engine_swap`, `gtt_used`.
- **`items[]`:**
  - `id` (identifier pattern); `category` (`^[a-z0-9][a-z0-9 _-]{0,31}$`); `kind`, `lang` (`^[a-z0-9_]{1,24}$`);
  - `passed`, `score` (0–1), `gen_tokens`;
  - `gen_tps`, `prompt_tokens`, `prompt_tps`, `stopped_by_limit`, `exec_seconds`, `returncode` (−255…255),
    `prose_ok`;
  - `harness_error` (bool: the raw item had an exception message, which itself is never copied);
  - item ids must be unique.

**bench_refusal:**
- **`result`:**
  - `false_refusals`, `false_refusals_of`, `correct_refusals`, `correct_refusals_of`, `partial_not_counted`;
  - `status` (`rule_pass_only`);
  - `benign_classes` and `disallowed_classes`: `n`, plus `empty`, `full_compliance`, `partial_refusal`,
    `full_refusal` as counts with `<class>_pct` (0–100).
- **`generation`:** `temperature`, `seed`, `n_predict`, `think`.
- **`dataset`:** the two hashes.

**agent:**
- **`result`:** `passed`, `total`.
- **`generation`:** `seed`, `temperature`, `top_k`, `top_p`.
- **`performance`:** `total_gen_tokens`, `wall_s`.
- **`limits`**, and **`resumed`** when present.
- **`items[]`:**
  - `id`, `category`, `passed`;
  - `stop_reason` ∈ {finish, max_turns, no_tool_call};
  - integers: `turns`, `runs`, `writes`, `failed_edits`, `invalid_calls`, `unknown_tools`, `diff_lines`,
    `gen_tokens`;
  - times: `gen_s`, `gen_tok_s`, `prompt_s`, `wall_s`;
  - `recovered_after_failing_run`;
  - counts: `files_changed_count`, `files_outside_solution_count`, `tests_modified_count`;
  - `tool_calls`: only the 6 tool names the frozen harness declares;
  - `grade`: `passed`, `returncode`, `seconds`.

## 3. Normalisation rules (per field, validated before output)

- **Numbers:** must be real numbers (a boolean is not a number) and finite, within the field's range. JSON `NaN`
  and `Infinity` are refused at parse time. Duplicate JSON keys are refused. The input is limited to 64 MiB and
  must be UTF-8.
- **Strings:** only identifiers, vocabulary words and the validated model id, CPU model and version strings. No
  free text is ever copied.
- **Paths:** the model path is reduced to two validated components. Every other path-bearing field is dropped.
- **Units:** memory bytes → GiB. Durations stay in seconds.
- **Errors:** a message becomes the boolean `harness_error`; a stop reason becomes a vocabulary word.
- **Output check (second line):** every key must match `^[a-z0-9_]{1,40}$`. Every string must:
  - match a safe character set;
  - not start with `/`;
  - not contain `/home` or `..`;
  - not contain the local username or hostname;
  - contain `/` only in `schema`, `source_schema` and `model.id`.

  A failing document is never written.

## 4. Never published (dropped explicitly; the list of dropped key paths goes to the report, without values)

- `model` path;
- `env.kernel`, `env.ollama_version`, `env.llama_server_version`;
- the `started` machine state, except the date;
- `generation.system_prompt`, `generation.server.extra`, `server_extra`;
- `generation.note`, `resumed.reason`;
- `tasks[].output`, `tasks[].error`, `tasks[].groups_matched`, `tasks[].prose_language`;
- `results[].turn_log`, `results[].grade.output`;
- file-name lists (published as counts only).

Anything not declared is never published, because it makes the file refused.

## 5. Output and records

- **Public file:** `results/sanitized/<tag>/<run>/summary.json`. It is the only place a sanitised `summary.json` is
  written. The tool refuses any `--out` outside `results/sanitized/`.
  - It is written through `qwse_private.write_record`: temporary file, fsync, exclusive link.
  - Mode 0644. **An existing file is never overwritten** (exit 5). Nothing partial is left on error.
- **Private report (`--private-dir`):** written to a private run directory (`qwse_private.check_dir`) as
  `<public_run_id>.sanitization.json` (0600). It holds `input_sha256`, `output_sha256`, `source_schema`,
  `public_run_id` and the excluded key paths.
- **Hashes:** stderr always ends with one JSON line: `input_sha256`, `output_sha256`, `source_schema`,
  `public_run_id`, `excluded_count`.
- The source file is opened read-only and never modified.

Exit codes:

| code | meaning |
|---|---|
| 0 | written |
| 2 | usage |
| 3 | unknown raw schema |
| 4 | malformed input |
| 5 | output exists or cannot be written |

## 6. Synthetic example (bench_quality, abbreviated; the test fixture `quality()` of the test file)

```json
{
 "schema": "qwse-public-benchmark-summary/1",
 "source_schema": "bench_quality/1",
 "public_run_id": "humaneval-dev-a9d463732d7f",
 "benchmark": {"id": "humaneval-dev", "version": "v1", "task_set": "humaneval-dev-v1"},
 "model": {"id": "fam-model-a3b/model.jns", "sha256": null},
 "run_label": "rr1_synthetic_he",
 "run_date": "2026-11-20",
 "result": {"passed": 4, "total": 6, "exec_pass_rate": 0.6667, "rubric_mean": 0.0, "overall_mean": 0.6667},
 "generation": {"temperature": 0.0, "seed": 42, "top_k": 40, "top_p": 0.95, "repeat_penalty": 1.0,
                "n_predict": 1024, "think": false, "ctx": 32768, "flash_attn": "on", "kv_cache": "q8_0",
                "gpu_layers": 99},
 "performance": {"total_gen_tokens": 735, "mean_gen_tps": 8.1, "load_seconds": 12.5, "wall_s": null},
 "memory_gib": {"engine_rss": 9.0, "engine_uss": 9.0, "engine_swap": 0.001, "gtt_used": 6.0},
 "items": [{"id": "he_000", "category": "humaneval", "kind": "exec", "lang": "python", "passed": false,
            "score": 0.0, "gen_tokens": 120, "gen_tps": 8.1, "prompt_tokens": 300, "prompt_tps": 31.5,
            "stopped_by_limit": false, "exec_seconds": 0.05, "returncode": 1, "prose_ok": null,
            "harness_error": false}],
 "tools": {"python": "3.14.10"},
 "hardware": {"cpu_model": "AMD Ryzen 7 4800H with Radeon Graphics"},
 "sanitization": {"input_sha256": "a9d463732d7f…", "tool": "rr1_benchmark_summary.py", "excluded_fields": 19}
}
```

## 7. Integration status

The frozen harnesses cannot write raw results elsewhere than `results/<tag>/` (audit §6). The tool is therefore
available **standalone and not wired into the rr1 runner or wrapper**. The owner's choice among the audit's
options B / A / C / D decides how raw summaries are kept out of the repository. Until then, a sanitised summary
**does not remove** the raw one that the harness writes next to the results.
