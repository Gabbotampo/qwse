# Phase 4 — Summary sanitisation tests (2026-11-20)

- File: `phase4/tests/test_benchmark_summary.py` (16 tests).
- Run with: `cd phase4 && python -m unittest tests.test_benchmark_summary -v`
- Specification: PHASE4_PUBLIC_BENCHMARK_SUMMARY_SCHEMA.md. Audit: PHASE4_SUMMARY_JSON_PRIVACY_AUDIT.md.

**Fixtures.** Only artificial fixtures were used, built in code with the structures found in the audit:
- `bench_quality/1`, `bench_refusal/1`, `agent/1`, `agent/1+resumed`;
- no real benchmark data;
- the username and hostname are read at run time and planted, never written into the test source.

**What was not done:** no benchmark, model, Janas or real export. `export_public.py` was only loaded read-only;
its hash was asserted equal to `FROZEN_phase4-plan.sha256`.

## 1. Planted sensitive data (§6.1 of the brief): all blocked

Planted in raw fixtures:
- the home path with the real username, the username, the hostname;
- IP `10.1.2.3`, MAC `aa:bb:cc:dd:ee:ff`, a hardware serial;
- artificial HF, GitHub, OpenAI-style and AWS-style tokens;
- `/run/media` and `/user.slice` paths, a PID marker;
- an environment variable name and an `X=1` assignment, a `--model /…` command fragment, a `~/.cache` path;
- prompt and answer text markers, a seed-directory name, a scope name, an invocation id;
- an unknown `hostname` key in `env`;
- nested unknown objects.

| test | family | result |
|---|---|---|
| `test_quality_sensitive_excluded` | bench_quality | none of the 22 planted values in the output. Model reduced to `fam-model-a3b/model.jns`; 4/6 passed counted from items; date only; `harness_error` set for the item with an exception text; the exclusion report lists key paths (e.g. `tasks[].output (free content)`) and contains no planted value |
| `test_refusal_sensitive_excluded` | bench_refusal | clean; note dropped; counts and status category correct |
| `test_agent_sensitive_excluded` | agent, both versions | clean; transcript, grade output and file names dropped (counts kept) |
| `test_model_path_with_username_component_is_nulled` | | a model path whose last directory is the username gives `model.id = null` |
| `test_model_hash_option` | | `--model-sha256` accepted only as 64 hex |

## 2. Unknown fields (§6.2)

`test_unknown_fields_refused`, 10 cases, each refused as an unknown schema with nothing produced:
- an unknown top-level key;
- an unknown key in `aggregate`;
- an unknown key in a `tasks[]` item;
- `env.hostname`;
- an unknown server argument;
- `memory.pid`;
- an extra key inside a refusal class entry;
- an unknown agent tool name;
- an unknown agent item field;
- an unknown limit.

`test_unknown_values_of_categorical_fields_refused`: an unknown refusal `status` and an unknown agent `reason` are
refused. `test_unrecognised_schema`: bench_nll-like, bench_spec-like and empty objects are refused.

## 3. Integrity and robustness (§6.3)

| condition | test | result |
|---|---|---|
| malformed JSON, truncated input, empty file, whitespace only, non-object, binary / non-UTF-8 | `test_malformed_inputs` | refused (Malformed) |
| `NaN`, `Infinity` | `test_malformed_inputs` | refused at parse time |
| duplicate keys | `test_malformed_inputs` | refused |
| wrong types (string score, integer passed), out of range (score 2, negative tokens, temperature 1e9, memory 2^60 bytes) | `test_wrong_types_and_ranges` | refused |
| bad task-set pattern, empty item list, duplicate item ids, unknown `flash_attn` value, path-like id, category with `/` | `test_wrong_types_and_ranges` | refused |
| output already exists | `Cli.test_writes_once_with_hashes_and_never_touches_source` | exit 5, "not overwritten", existing file unchanged |
| interruption during the write (KeyboardInterrupt at fsync) | `Cli.test_interrupted_no_space_and_denied_writes` | no final file, no temporary file |
| no space (ENOSPC) | same | `RecordError` ENOSPC, nothing left |
| permission denied (read-only output directory) | same | exit 5 with EACCES, nothing left |
| unknown schema or malformed input through the CLI | `Cli.test_refusals_write_nothing` | exits 3 and 4, nothing written, no planted value in the error message |
| output outside `results/sanitized/` (a temporary directory; `results/rr1_q36_35b`) | `Cli.test_out_must_be_under_results_sanitized` | exit 5 |
| hashes and source integrity | `Cli.test_writes_once_with_hashes_and_never_touches_source` | input hash in the output and in the report equals the raw file's; output hash equals the written file's; source hash unchanged; output mode 0644 |
| private report | `Cli.test_private_report_goes_through_private_records` | `<public_run_id>.sanitization.json` written 0600 in a private run directory (artificial HOME), listing excluded key paths |

No error path produced an output file.

## 4. Real summaries: read-only dry run (not a test, no output)

The sanitiser ran in memory over the 252 repository summaries; nothing was written.

| outcome | files |
|---|---:|
| accepted as `bench_quality/1` | 137 |
| accepted as `agent/1` | 15 |
| accepted as `agent/1+resumed` | 1 |
| accepted as `bench_refusal/1` | 2 |
| refused (the four unregistered older producers) | 97 |

All 12 rr1 summaries were accepted. Their counts match the published reports, e.g. HumanEval DEV 39/41,
code-hard 11/24, thinking screen 19/25.

The dry run found three gaps in the first draft of the declarations, fixed before the tests:
- path separators in version strings;
- categories with spaces or hyphens;
- refusal class entries `{count, pct}`.

It also found a tool name, `write_file`, that the frozen harness declares. It was added from the harness's own
`TOOLS` list.

## 5. Export verification on a synthetic repository (§7)

`SyntheticExport.test_export_of_synthetic_tree` ran the real `export_public.main()`, unchanged, against a synthetic
tree. Patched in memory only:
- its `ROOT` (the synthetic tree);
- the `git format-patch` step (needs the real llama.cpp checkout);
- `sys.argv` (`--out`, a temporary directory).

The synthetic tree contained:
- **a raw summary and run records** (thermal, wrapper, environment, measure, carrying hostname, home path, PID and
  cgroup), in a **private run directory** under an artificial HOME (the preferred flow);
- **a sanitised summary** in `results/sanitized/…/summary.json`;
- a harmless file;
- separately, **a raw summary under `results/<tag>/…`**, where the frozen harnesses write today.

| check | result |
|---|---|
| the sanitised summary is exported | yes |
| the harmless file is exported | yes |
| private run records or the private raw summary exported (checked by **file names and paths**, and by content) | **no** (no `thermal`, `wrapper`, `env.txt`, `measure.json`, `rr1-runs`, `.local` in any exported name) |
| planted values in the exported sanitised summary | none |
| raw summary under `results/` | **exported**. Home path and username scrubbed; **hostname, IP, MAC, tokens, prompt and answer text, an environment assignment, a `/run/media` path and a PID survive**. The tokens trip the exporter's check, but only after the copy. This is audit risk R1, the reason raw summaries must not live under `results/`. |

## 6. Regression

**Full Phase 4 suite** (`cd phase4 && python -m unittest discover -s tests`): **185 tests, OK, 2 skipped**. The two
skipped are the real-tensor tests, not enabled. All earlier test files are unchanged:
- thermal guard, end-to-end, private records;
- `rr1_public_summary` (in `test_private_records.py`);
- `qwse_private`;
- the rest of the suite.

The 16 new tests are additions.
