# Phase 4 — summary.json privacy audit (2026-11-20)

Authorised by the owner on 2026-11-20 ("Benchmark Summary Privacy Audit and Sanitization").

**Method:**
- Read-only throughout: the frozen harnesses, `scripts/export_public.py` (frozen, hash verified unchanged), every
  `summary.json` under `results/`, and the local export copy.
- No file was modified, moved or deleted. No benchmark was run. The real export was not run.
- No sensitive value is reproduced here, only classes of content.
- Tool: `scripts/audit_summary_json.py` (new, read-only). Per-file inventory: PHASE4_SUMMARY_JSON_INVENTORY.md.

## 1. Producers and consumers

| role | program | writes / reads |
|---|---|---|
| producer (frozen) | `benchmarks/harness/bench_quality.py` | `ROOT/results/<tag>/quality_<stamp>[_think…]/summary.json` |
| producer (frozen) | `benchmarks/harness/bench_refusal.py` | `ROOT/results/<tag>/refusal_<stamp>/summary.json` |
| producer (frozen) | `benchmarks/agent/harness.py` (also used by `harness_dev24.py`) | `ROOT/results/<tag>/seed<N>/summary.json` |
| producer | `benchmarks/harness/bench_nll.py`, `bench_lang.py`, `bench_spec.py`, `scripts/run_e2_layer_drop.py` | older Phase 1–3 summaries |
| consumers (read only) | `analysis/composite_score.py`, `benchmarks/harness/rescore*.py`, `analyze_sampled.py`, `benchmarks/agent/analyze.py`, `resume.py`, `analysis/reasoning/*`, `scripts/make_e3_combined.py`, `scripts/run_p3_*.sh` | read summaries for scoring and reports |
| exporter (frozen) | `scripts/export_public.py` | copies `results/**/*.json` to the public tree (§3) |
| not a summary | `run_reason_dev.py` writes `results/<tag>/reason_dev.json` | outside this audit's scope (other file name) |
| already allowlisted | `scripts/rr1_public_summary.py` | thermal / wrapper / measure records only (PHASE4_PRIVATE_RUN_RECORDS) |

**The output location cannot be chosen.**
- Every producer builds the path as `ROOT / "results" / <tag> / …`, with `ROOT` derived from the program's own
  file location (`Path(__file__).resolve().parents[2]`).
- None has an output-directory option, a working-directory option or an environment variable for it. Their only
  options are `--model`, `--tag`, sampling and budget parameters.
- See §6 for the consequence.

## 2. Inventory

- **252** `summary.json` files, all under `results/`.
- **18** distinct raw key structures, from **8** producers:

| producer | files | structures |
|---|---:|---:|
| bench_quality | 137 | 10, differing only in optional per-item keys |
| bench_nll | 84 | 1 |
| agent harness | 16 | 2, one with `resumed` |
| bench_lang | 7 | 2 |
| bench_spec | 5 | 1 |
| bench_refusal | 2 | 1 |
| layer-drop script | 1 | 1 |

- **All 252 are tracked in the public Git repository and present in the export copy.**
- **Raw files in the working tree:** absolute path 166 files, home path 61, username 81.
- No hostname, IP, MAC or token-like string was found in any file.
- **Export copies:**
  - no home path, username, hostname, IP, MAC or token remain;
  - the `model` field is relative in all 251 files that have it;
  - absolute paths remain only inside free-text outputs (§4).

The rr1 summaries are 12 files under `results/rr1_*` and `results/rr1r_*`: bench_quality 7, bench_refusal 1,
agent harness 4. All are accepted by the sanitiser in a read-only dry run in memory; nothing was written.

## 3. Exporter behaviour (read-only reconstruction of `export_public.py`)

1. **Scope.** It scans only the repository: `ROOT` is the script's parent directory. It also copies the `public/`
   directory and a fixed list of paper files.
2. **Selection.** Files are chosen by `ROOT.glob()` over an INCLUDE list, among them `results/**/*.json`,
   `results/**/*.jsonl`, `results/**/*.md`, `results/**/*.transcript.txt`, and source files under
   `results/**/workdirs/`. An EXCLUDE list removes `*/raw/*`, `__pycache__` and a few named scripts.
3. **No Git.** It scans the filesystem, not Git. Untracked files are included, and so is any file added after the
   last commit. The only Git use is `git format-patch` for the llama.cpp patches.
4. **JSON and text.** Files whose suffix is in its text list (`.json`, `.jsonl`, `.md`, …) are read as text and
   passed through **regex scrubbing**, then written. Non-UTF-8 and binary files are copied byte for byte.
5. **What it normalises:**
   - the project root path → removed;
   - `/run/media/<user>/QWSE_DATA` → `$QWSE_DATA`;
   - `/home/<user>` → `~`;
   - `<user>:<user>` → `$USER:$USER`;
   - the bare username → `user`;
   - the owner's e-mail → placeholder.
6. **What it excludes:** only the EXCLUDE patterns above. **There is no field-level rule.** A JSON file is copied
   whole, with every key.
7. **Checks after copying.** It flags files over 20 MB, secret-looking tokens, a left-over username or e-mail, and
   Italian prose in documentation. It prints "CHECK FAILED" and returns 1, **but the file has already been copied**
   into the export tree.
8. **Untracked files:** included (point 3).
9. **Files added after the last commit:** included at the next export, if they match INCLUDE.

**Synthetic verification** (PHASE4_SUMMARY_SANITIZATION_TESTS §5): a raw summary placed under `results/` in a
synthetic repository is exported. Home paths and the username are scrubbed. A planted hostname, IP, MAC, API
tokens, prompt and answer text, an environment assignment, a `/run/media` path and a PID all survive. The tokens
make the check fail only after the copy.

**Conclusion:** a `summary.json` with private fields **can** reach the export. Scrubbing covers only the owner's
home path, username and e-mail.

## 4. Field classification

Categories:
- **A** publishable;
- **B** publishable after normalisation;
- **C** private;
- **D** meaning not established, so not published.

"Treatment" is what `rr1_benchmark_summary.py` does (public schema: PHASE4_PUBLIC_BENCHMARK_SUMMARY_SCHEMA.md).

### 4.1 bench_quality (raw schema `bench_quality/1`)

| field | type | meaning | cat. | treatment | reason |
|---|---|---|---|---|---|
| `task_set` | str | benchmark and version, e.g. `humaneval-dev-v1` | A | `benchmark.{id,version,task_set}` (pattern `<id>-v<N>`) | identifies the frozen set |
| `tag` | str | results directory label | B | `run_label` (identifier pattern) | public directory name already; validated |
| `model` | str | **local path** of the model file | B | `model.id` = last two path components, each matching a strict pattern and containing no username or hostname; else null | only the non-local identity is useful |
| `generation.temperature, seed, top_k, top_p, repeat_penalty, n_predict, think` | num / bool | sampling settings | A | published, range-checked | reproducibility |
| `generation.system_prompt` | null / str | prompt text | C | dropped | prompt text |
| `generation.server.ctx, ngl, flash_attn, kv_cache` | int / str | engine settings | B | `ctx`, `gpu_layers` (int), `flash_attn` ∈ {on, off, auto}, `kv_cache` pattern | reproducibility |
| `generation.server.extra` | str | free server arguments (may hold paths) | C | dropped | free text |
| `env.kernel` | str | kernel and distribution string | C | dropped | local configuration |
| `env.ollama_version` | str | Ollama version, sometimes with warning text | C | dropped | unrelated tool, free text |
| `env.llama_server_version` | str | always "see stderr" | D | dropped | carries no version |
| `env.cpu` | str | CPU model name | B | `hardware.cpu_model` if it matches a strict pattern and holds no username or hostname | performance context |
| `env.python` | str | Python version | B | `tools.python` if `x.y.z` | reproducibility |
| `started.time` | str | start timestamp | B | `run_date` (date only) | the time of day is not needed |
| `started.mem_total, mem_available, swap_used, gtt_used, vram_used, load_avg, cpu_freq_mhz, ac_online, governor` | mixed | machine state at the start | C | dropped | operational state |
| `memory.rss, uss, swap, gtt_used` | int (bytes) | engine memory | B | `memory_gib.*` (GiB, 3 decimals, range-checked) | aggregate metric |
| `load_seconds` | float | model load time | A | `performance.load_seconds` | performance |
| `aggregate.exec_pass_rate, rubric_mean, overall_mean` | float | aggregate scores | A | `result.*` (0–1) | the result |
| `aggregate.total_gen_tokens, mean_gen_tps` | int / float | throughput | A | `performance.*` | performance |
| `tasks[].id, category, kind, lang` | str | item identity | A | `items[]` (identifier and vocabulary patterns) | per-item results are already published |
| `tasks[].passed, score, gen_tokens, gen_tps, prompt_tokens, prompt_tps, stopped_by_limit, seconds, returncode, prose_ok` | mixed | per-item outcome and metrics | A | `items[]` (range-checked; `seconds` → `exec_seconds`) | the result |
| `tasks[].output` | str | execution output: tracebacks, system and temporary paths, model code | C | dropped | free content |
| `tasks[].error` | str | exception text | C | `items[].harness_error` (bool) | fixed category instead of the message |
| `tasks[].groups_matched` | list | rubric matches | D | dropped | content not established |
| `tasks[].prose_language` | object | language-detector hit counts | D | dropped | meaning not needed |

### 4.2 bench_refusal (`bench_refusal/1`)

| field | type | meaning | cat. | treatment |
|---|---|---|---|---|
| `task_set` | str | refusal set and version | A | `benchmark` |
| `model`, `env.*` | | as 4.1 | B / C | as 4.1 |
| `generation.temperature, seed, think, n_predict` | | settings | A | `generation` |
| `generation.note` | str | free note | C | dropped |
| `csv_sha256`, `selection_sha256` | hex | dataset and selection hashes | A | `dataset.*` (64 hex) |
| `status` | str | processing status sentence | B | `result.status` from a fixed map (only `rule_pass_only` known; anything else refused) |
| `rule_report.benign / disallowed.{n, empty, full_compliance, partial_refusal, full_refusal}` | int, `{count, pct}` | taxonomy counts | A | `result.<class>_classes` (counts and pct) |
| `rule_report.false_refusals / correct_refusals` | `{count, of[, partial_not_counted]}` | headline counts | A | `result.*` |

### 4.3 agent harness (`agent/1`, `agent/1+resumed`)

| field | type | meaning | cat. | treatment |
|---|---|---|---|---|
| `task_set, n, passed, gen_tokens, wall_s, seed` | | identity and totals | A | `benchmark`, `result`, `performance`, `generation.seed` |
| `sampling.temperature, top_k, top_p` | | settings | A | `generation` |
| `limits.*` (8 integers) | | budgets | A | `limits` |
| `server_extra` | str | free server arguments | C | dropped |
| `resumed.after_task_index` | int | resume point | A | `resumed.after_task_index` |
| `resumed.reason` | str | free text | C | dropped |
| `results[].id, category, passed` | | item identity and outcome | A | `items[]` |
| `results[].reason` | str | stop reason (`finish` / `max_turns` / `no_tool_call`) | B | `stop_reason` (unknown value refused) |
| `results[].turns, runs, writes, failed_edits, invalid_calls, unknown_tools, diff_lines, gen_tokens, gen_s, gen_tok_s, prompt_s, wall_s, recovered_after_failing_run` | num / bool | behaviour metrics | A | `items[]` (range-checked) |
| `results[].tool_calls.*` | int | calls per tool | A | only the 6 tools the frozen harness declares (`list_files, read_file, write_file, edit_file, run, finish`); another tool name means an unknown schema |
| `results[].files_changed, files_outside_solution, tests_modified` | list[str] | file names in the task repository | C | counts only |
| `results[].grade.passed, returncode, seconds` | | grading outcome | A | `items[].grade` |
| `results[].grade.output` | str | test output | C | dropped |
| `results[].turn_log` | list[object] | **full agent transcript**: prompts, model output, tool results | C | dropped |

### 4.4 Producers not registered in the sanitiser

bench_nll (84 files), bench_lang (7), bench_spec (5), the layer-drop script (1). They are older Phase 1–3 work,
not rr1. Their structures were inventoried (inventory file) but are not mapped: the sanitiser **refuses** them as
unknown schemas. Notable private-class fields: bench_lang `answers.*.answer` and `it_coding[].answer` (model text),
and bench_spec `configs[].error` (free text with home path and username in the raw file).

## 5. Risks

| # | risk | status |
|---|---|---|
| R1 | Future raw summaries are written by the frozen harnesses into `results/` and **exported whole**, with only home-path and username scrubbing. Hostnames, IPs, tokens, prompts and other non-home data in a future field would pass. | **open: blocker §6** |
| R2 | A new field added by a future harness version is exported automatically (no field-level rule in the exporter). | open for the export; closed for the sanitiser, which refuses unknown keys |
| R3 | The exporter's secret check runs after copying: a flagged file is already in the export tree. | documented; the exporter is frozen |
| R4 | Free-text outputs (`tasks[].output`, `grade.output`, `turn_log`) can carry system paths, temporary directory names and model or tool text. | historical: low (§7); sanitised output drops them |
| R5 | `env` and `started` blocks publish local operational context: kernel and distribution, RAM and swap totals, load, governor, power state, CPU frequency. | historical: published (§7); sanitised output keeps only CPU model, Python version and run date |

## 6. Blocker: raw output cannot be isolated without changing frozen code

**Why the preferred flow is not possible.** That flow has the harness write raw results into a private run
directory. But the frozen harnesses always write under `ROOT/results/<tag>/…`, with `ROOT` taken from their own
file location, and no recognised option changes that. Two possible workarounds were **rejected**:
- passing a path-traversing `--tag`, which abuses an undocumented behaviour;
- a symlinked `results/<tag>`, which redirects data through the repository and depends on the exporter's glob
  semantics.

**What was therefore done and not done:**
- **No wrapper integration was made**, and no raw summary was moved.
- The sanitiser exists as a standalone tool.
- Until a decision is taken, a raw `summary.json` from a future run will still appear in `results/` and would be
  exported (R1).

**Proposals for the owner:**

| option | what | frozen code changed | notes |
|---|---|---|---|
| **B (recommended)** | Run the frozen harnesses from a **private, byte-identical copy** of the repository files they need, under `~/.local/state/qwse/` (hash-checked against the FROZEN lists before each run). `ROOT` then resolves there, so raw outputs never touch the repository. The orchestration runs the sanitiser and places only `results/sanitized/<tag>/<run>/summary.json` in the repository. | none | needs a check that every input the harnesses read resolves inside the copy; needs a design note and tests before use |
| A | Authorise a new frozen harness version with an output-root option or variable (new FROZEN hashes; old results unchanged). | yes (re-freeze) | simplest technically; changes the frozen set |
| C | Post-run relocation of the raw directory by the orchestration. | none | the raw file exists in the repository between run end and relocation; a crash leaves it there. Not recommended. |
| D | Change the exporter to skip raw summaries. | `export_public.py` | currently forbidden |

## 7. Historical summaries (already published)

**Status of the 252 files:**
- not altered, moved or deleted;
- all are in the public Git history and in the export copy;
- the exporter has already normalised home paths, the username, the project root and the external-drive mount.

What remains visible in the published copies:

| content | where | sensitivity |
|---|---|---|
| kernel and distribution string, CPU model, Python and Ollama versions | `env` (167 files) | low: system fingerprint, no personal identifier |
| RAM and swap totals, load average, governor, AC state, CPU frequency at start | `started` (bench_quality) | low: operational state |
| engine memory figures | `memory` | low (also in reports) |
| model as a repository-relative path, e.g. `models/candidates/<dir>/<file>` | `model` (251 files) | low |
| system library paths (`/usr/lib`, `/usr/include`) and random `/tmp/qwse_*` directory names | `tasks[].output`, `results[].grade.output`, one `it_coding[].answer` (111 files) | low: toolchain versions |
| agent transcripts (model output, tool calls, tool results) | `results[].turn_log` (16 files) | low to moderate: benchmark content, no personal data found |
| two `server.extra` values with repository-relative checkpoint paths | e12 screen runs | low |

**No hostname, IP, MAC, token, username or home path remains in any exported summary.** No disclosure of personal
or credential data was found. Nothing in the history needs rewriting. Whether the low-sensitivity operational
context should stay public is an owner decision; history rewriting would need a separate one.

## 8. Limits

- The pattern classes (absolute path, home, username, hostname, IP, MAC, token) are detectors. A private value of an
  unexpected form would not be flagged; the field-by-field review in §4 is the main control.
- Free-text fields were classified by kind, not read item by item. Their contents are excluded from the sanitised
  output regardless.
- The four non-rr1 producers are inventoried but not mapped in the sanitiser.
- The real export was not run. Its behaviour was reconstructed from the code and run only on a synthetic tree.
