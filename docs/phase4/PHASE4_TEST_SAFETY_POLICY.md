# Phase 4 — Test safety policy (2026-11-21)

**Rule:** a plain test command on this repository runs only tests that touch no restricted resource. Everything
else is excluded by default and needs a new, explicit, category-specific authorisation. Held-out access can never be
enabled by the test infrastructure.

## 1. Categories

| category | meaning | default |
|---|---|---|
| `safe_synthetic` | none of the resources below. Artificial fixtures, the project's own source, frozen manifests and DEV metadata. May start harness infrastructure programs on synthetic data only: python3 running project scripts, bash and coreutils, bwrap, `systemd-run`/`systemctl --user` on test-only units | **included** |
| `external_tool_execution` | runs a binary from `tools/`, a model runtime, converter, quantiser or tokenizer, a compiler or language runtime on benchmark or reference code (gcc, node, python through the frozen scorer, …), or binary inspection (readelf, ldconfig) of real toolchain artefacts. Applies **even with synthetic inputs** | excluded |
| `real_model_metadata` | opens a real model file for its header, tokenizer, metadata, index or configuration | excluded |
| `real_weight_access` | reads tensors, weights, shards or checkpoints of a real model | excluded |
| `inference` | loads a model (even a tiny random one) and computes or generates output | excluded |
| `network_access` | HTTP, downloads, external services | excluded |
| `heldout_access` | reads, hashes, imports or lists held-out data: `benchmarks/sealed/`, `code_hard_heldout.py`, `humaneval_heldout.py`, the agent-v1 task modules `tasks_py_a.py`, `tasks_py_b.py`, `tasks_js_c.py` | excluded, **never enableable** |

A test that combines several categories carries all of them. It is excluded unless every one is enabled, so the most
restrictive category wins. Synthetic inputs never make a test `safe_synthetic` if it does anything restricted.

## 2. Mandatory classification (`phase4/tests/_test_registry.py`)

Each entry records:
- every test module of `phase4/tests`;
- the **sha256 of the file as reviewed**;
- `import: safe | never`. `never`: the module is not even imported; used for `test_moe_capture.py`;
- what the module touches;
- an explicit category list for **every** test (`Class.method`).

**Refused, never executed, and the run fails:**
- a module that is not registered;
- a module whose sha256 changed since its review;
- a module whose tests differ from the registered ones (added, missing or dynamically loaded tests);
- a test method found at runtime but not registered (replaced by a failing stub);
- an unexpected subdirectory in `phase4/tests`.

**How it is read.** The registry is a pure literal, read with `ast.literal_eval`. Test modules are scanned with
`ast`. **Deciding never imports a test.**

## 3. Enforcement on every collection path

| command | how the guard is installed |
|---|---|
| `scripts/run_safe_tests.sh` (**official**) | `_qwse_test_policy.py run`: plan first, refuses on any problem, builds the suite only from selected test ids |
| `cd phase4 && python -m unittest discover -s tests [-v]` (the frozen README command) | `phase4/tests/test.py`. unittest imports modules in sorted order, and `test.py` sorts before every other valid module name matching `test*.py` |
| `cd phase4 && python -m unittest`, `discover -s tests -t .` | `phase4/tests/__init__.py` (`load_tests`) |
| `pytest`, `python -m pytest` (repository root or below) | `pytest.ini` pins the rootdir. Root `conftest.py` and `phase4/tests/conftest.py`: `pytest_ignore_collect` (restricted, unclassified and out-of-scope files are never imported; `tools/`, `results/`, `models/`, `benchmarks/` are never collected), `pytest_sessionstart` (stops on any classification problem) and `pytest_collection_modifyitems` (deselects restricted tests of mixed modules; refuses unregistered ids) |

**What the guard does.** It is a `sys.meta_path` finder.
- An excluded module raises `SkipTest` instead of executing, so its file never runs.
- A refused module raises `ImportError` instead of executing.
- An allowed module executes. Its restricted tests are then replaced by skip stubs, and its unregistered tests by
  failing stubs.

## 4. Inherited environment

Installing the guard removes **every inherited `QWSE_*` variable** from the test process, and so from every
subprocess the tests start. This includes `QWSE_REAL_TESTS` and `QWSE_PRIVATE_SUITE_TEST_REASON_DEV`. Tests that
need such a variable set it themselves, in their own child environments. The official wrapper also drops
`LD_LIBRARY_PATH` and `PYTHONPATH`. The user's session is not modified.

## 5. Future opt-in (not used in this session)

Only through the official runner:
`python3 phase4/tests/_qwse_test_policy.py run --allow <category> [--allow <category>] --authorisation "<owner's
written authorisation>" --confirm <selection sha256>`.
- **One flag per category.** `external_tool_execution`, `real_model_metadata`, `real_weight_access`, `inference` and
  `network_access` are separate. There is no global switch and no environment variable.
- `--allow heldout_access` is refused.
- Without `--confirm`, the command prints the selection and its hash and stops (exit 4). The confirmation must match
  the hash of the selection actually produced.
- Modules registered `import: never` stay excluded even with every category enabled. Using them requires a new,
  reviewed registry entry.
- The authorisation text and the selection are recorded in `~/.local/state/qwse/test-runs/<UTC time>/`.

## 6. Official command and CI

`scripts/run_safe_tests.sh` runs the safe suite. `--plan` prints the selection only. The command:
- refuses (exit 3) on unclassified, changed or mismatching modules;
- prints the ignored variables;
- keeps `selection.json`, `output.log` and `result.json` (exit code, counts) in a private 0700 directory under
  `~/.local/state/qwse/test-runs/`;
- never runs an unfiltered suite.

**CI and automation.** The repository has no CI workflow, Makefile, editor task or hook that runs tests.
`scripts/phase4_freeze.py` only hashes `phase4/tests/*.py`. Any future CI must call `scripts/run_safe_tests.sh`.

## 7. Limits

- **pytest is not installed**, and installing it was not authorised. The pytest hooks were exercised directly with
  stand-in objects, never under real pytest. Today `pytest` fails with "command not found", which runs nothing.
- **Explicit selection of a frozen restricted module bypasses the guard.** Examples:
  - `python -m unittest test_moe_capture` from inside `phase4/tests`;
  - `python phase4/tests/test_moe_capture.py`;
  - `discover -p "*moe*"`.

  The frozen files cannot carry a guard of their own. Closing this needs an owner decision to re-freeze them with
  an in-file check.
- A package directory added inside `phase4/tests` would be imported by flat discovery before `test.py`. The policy
  refuses any such directory, but only after that import.
- The repository's other test files are third-party (`tools/llama.cpp*`, 98 files) or model-generated workspaces
  (`results/*/work/*/tests`). They are outside the Phase 4 suite and never collected, but not classified one by one.
