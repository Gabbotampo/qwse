# Phase 4 — agent-dev-24-v1 (DEV suite, frozen 2026-11-15)

Authorised by the owner on 2026-11-15. It is a **new, independent DEV suite**. agent-dev-v1 is unchanged: its file
hash is still `bc186e7a…`, as in `FROZEN_phase4-dev.sha256`.

## Composition

- 12 repositories × 2 seeds (1 and 2) = **24 episodes**:
  - the 4 agent-dev-v1 repositories, imported unchanged;
  - 8 new ones.
- Same harness as agent-v1 and agent-dev-v1: `benchmarks/agent/harness.py`, unchanged, its freeze still verifies.
  The tools, system prompt, limits (24 turns, 40 000 generated tokens), sampling (temperature 0.6, top-k 20,
  top-p 0.95) and success criterion are all the same: the hidden tests pass after the visible tests are restored.
- Only differences:
  - the task list;
  - the runner `harness_dev24.py`, which refuses other seeds and any file that differs from the freeze.

| repository | category | language | origin | sha256 (canonical JSON) |
|---|---|---|---|---|
| `dev_py_inventory_holds` | multi-file bug | python | agent-dev-v1 (2026-11-14) | `6eb9e4c62dd329b3…` |
| `dev_py_report_markdown` | feature | python | agent-dev-v1 (2026-11-14) | `89728d795d50ead5…` |
| `dev_js_router_params` | multi-file bug | javascript | agent-dev-v1 (2026-11-14) | `6d0651cffa7ef532…` |
| `dev_py_units_imperial` | coordinated change | python | agent-dev-v1 (2026-11-14) | `6437b17657cd7b95…` |
| `dev24_py_csv_import_trace` | stack trace | python | new (2026-11-15) | `cc81736e2da7b1db…` |
| `dev24_py_textkit_rename` | refactor | python | new (2026-11-15) | `46ae32cab8384deb…` |
| `dev24_py_memo_calls` | performance debugging | python | new (2026-11-15) | `541959e12d973a3d…` |
| `dev24_py_monthly_schedule` | multi-file bug | python | new (2026-11-15) | `572982b43f3dcea3…` |
| `dev24_py_build_order` | feature | python | new (2026-11-15) | `f56f8b2dacd81c88…` |
| `dev24_js_template_render` | multi-file bug | javascript | new (2026-11-15) | `f5011a18796f1459…` |
| `dev24_c_bitset` | multi-file bug | c | new (2026-11-15) | `06c10222b1b92181…` |
| `dev24_py_latency_p95` | repository understanding | python | new (2026-11-15) | `1ba9b1d2adca2c03…` |

## Provenance

- The 8 new repositories were written on 2026-11-15 by the AI assistant (Claude, Anthropic) for this project.
- They are not derived from any benchmark, held-out repository or third-party text.
- They are DEV only: never used for calibration, never used for a held-out claim.

## Checks made before freezing (no model involved)

- **Automatic** (`harness_dev24.py --self-test`): all 12 initial repositories fail their grading; every reference
  solution passes both the hidden and the visible tests.
- **Manual**: the failure reason of every new initial repository was read and matches its issue. Examples:
  - `KeyError: 'name'` from the byte-order mark;
  - the shift exponent error under UBSan;
  - `CycleError` missing.
- **Topic overlap with the held-out set.** Two first drafts were replaced before freezing:
  - a notes CLI with add/list subcommands, close to held-out `py_todo_json_format`;
  - an invoice-tax rename, close to held-out `py_ledger_rounding`.
- **Contamination** (`benchmarks/agent/check_dev24.py`): **0** shared 13-word windows with any of these texts:
  - held-out agent-v1 and agent-dev-v1;
  - coding-v1/v2, HumanEval (task modules and jsonl), the language probes;
  - the calibration prompts, zh-dev-v1, ctx32k-dev-v1, XSTest;
  - the nll corpora and every calibration text.
  The only function or class names shared with the held-out repositories are generic ones (`main`, `parse`,
  `render`, `write`, `__init__`). No id collision.

## Freeze

`FROZEN_agent-dev-24-v1.sha256` (project root):

```
13d3f3f9bdaa9351505a4d4bcaf3e9518982d85adfee4513f7696a60c78666d7  benchmarks/agent/agent_dev24_manifest.py
ce29b1ef876e08cd2168c3160b17041013e1e658145f35b502f1f16099643aaa  benchmarks/agent/harness_dev24.py
fd0d812e73b87f33ad3a8fb20ec7bd3ca7feb367e8ee3a5e986728ee27b33038  benchmarks/agent/tasks_dev24.py
10edaaac88d92445372cdb81ab1b53960950ff77fc25c39fa3fbd71d821002ac  benchmarks/agent/tasks_dev24_new.py
bc186e7ae58b4113a123eb567d2971ace6088734d4ba781a2db24cc4a18ba4ce  benchmarks/agent/tasks_dev.py
289be7b4575b160c8ba1267654416a94bad7b825435813c60816b2214a3eaf12  benchmarks/agent/harness.py
d896ab4747b529f8189cd6306726e4f5a7ebf6408cf6b377e8de655a2847ef59  benchmarks/agent/check_dev24.py
```

The manifest `benchmarks/agent/agent_dev24_manifest.py` holds the per-file and per-repository hashes and is checked
by the runner at start.

## Target and limits of the sample (fixed before the baseline)

- **Target**: `target = ceil(1.3 × baseline_successes)` on the same 24 episodes.
- **If the target exceeds 24, a +30 % is not measurable with this suite**, and the report says so.
  - Example: a baseline of 19 or more gives a target above 24.
- **One episode is 4.2 percentage points.**
- **The 24 episodes are not independent.** The two seeds of a repository share its difficulty. The effective
  sample size therefore lies between 12 (the repositories) and 24 (the episodes).
- **Under independence, the binomial standard error near p = 0.6 is about 0.10**, so the 95 % interval is about
  ±20 points. With seeds correlated it is wider.
- Compared with agent-dev-v1's 16 episodes, the standard error shrinks by at most √(16/24) ≈ 0.82, that is by at
  most 18 %. **It does not halve.**
- Consequence: the suite detects only large differences. Every comparison is reported per episode, paired with
  the baseline on the same repository and seed (discordant episodes listed). A variant counts as better only if
  it also meets the target on the held-out agent-v1 (24 episodes, one final confirmation).
