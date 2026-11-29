# Phase 4 — Test safety v3: the residual early-import case (2026-11-21)

This is a new version: PHASE4_TEST_SAFETY_V2 and FROZEN_test-safety-v2.sha256 are kept unchanged. Protocol 2 still
applies. The registry goes to version 3, with manifest `FROZEN_test-safety-v3.sha256`. Infrastructure validation
only: **nothing here validates the model.**

## 1. Initial state (checked, not assumed)

- **Public repository** `Gabbotampo/qwse`, branch `main`, HEAD `bb76eca`, clean.
  - Commits `b8ee590`, `8e75dc8`, `5ca0631` and `bb76eca` are present.
- **Private tree:**
  - `FROZEN_test-safety-v2.sha256` verifies, 18 files;
  - `export_public.py` is unchanged (`24f1cb02…`);
  - `phase4/tests` holds only `.py` files and `__pycache__`.

## 2. Analysis

**The official path (`scripts/run_safe_tests.sh`, v2):**
1. It ran `cd phase4/tests; python3 _qwse_test_policy.py run`.
2. The runner plans **statically**: it reads the registry with ast, scans the modules with ast and refuses every
   classification problem, including unknown directories, before importing any test module.
3. It then imports only the selected module names, with the guard installed.
4. It never uses unittest discovery.

**Therefore:**
- **The package case of v2 did not affect the official path.** An unknown package was refused statically. It was
  never imported there.
- **But the official path had an earlier gap of the same kind, found in this analysis.**
  - Running the policy as a script puts `phase4/tests` first on `sys.path`.
  - The policy's own imports of not-yet-loaded standard modules (argparse, ast, hashlib, json, re, unittest, …) would
    therefore execute a stray `json.py`, `hashlib.py`, … in that directory, before any check.
  - The policy also ignored non-test files.
- **`python -m unittest discover -s tests` (flat; not the official path; the frozen README command):**
  1. unittest puts `phase4/tests` first on `sys.path`;
  2. it imports entries in sorted order;
  3. **package directories are imported regardless of the pattern**;
  4. no project file runs before the first entry.

  A package sorting before `test.py`, or a stray module shadowing a standard module not yet imported, executes
  before the guard. Python offers no project-local hook earlier than that first import. sitecustomize, `.pth` and
  interpreter flags are global or user-side changes, and are excluded by the brief.
- **Package discovery** (`python -m unittest` from `phase4/`): `__init__.py` put the directory on `sys.path` before
  importing the policy, so the same shadowing applied.

## 3. Solution adopted (bounded; nothing global changed)

| change | effect |
|---|---|
| `scripts/run_safe_tests.sh` runs `python3 -I "$ROOT/phase4/tests/_qwse_test_policy.py"` | isolated mode: neither the script directory nor the current directory is on `sys.path`; no PYTHON* variables; no user site. Every needed package is in the system site |
| `_qwse_test_policy.py`, run as a script, refuses at once unless `sys.flags.safe_path` is set | the check uses only the builtin `sys`, before any other import; the `__future__` import was removed for this |
| `classify()` refuses **any file** in `phase4/tests` that is not a registered test module or the policy's own file (`json.py`, `.pyc`, extension modules, …) | a stray shadowing file stops the official run before any test import |
| `__init__.py` and both `conftest.py` import the policy's standard modules **before** putting the directory on `sys.path` | package discovery and pytest no longer execute a shadowing file; the policy then refuses it before importing tests |
| `test.py` also flags a module from this directory that ran before it | the flat path detects a shadowing module that already executed |
| registry v3, manifest `FROZEN_test-safety-v3.sha256` (18 files) | the five changed v2 files are superseded; the seven gated modules are unchanged (same hashes as v2) |

## 4. Synthetic validation

Synthetic fixture trees only. No real restricted module was imported. Runs used `nice -n 19` and `ionice -c3`, at load
about 1–3 and Tctl 52–75 °C.

| case | official runner (`python3 -I`) | package discovery | flat discovery |
|---|---|---|---|
| package `aa_pkg/` with a marker in `__init__.py` (sorts before `test.py`) | **refused before import**, exit 3, no marker (`plan` and `run`) | refused before import, no marker (v2) | **marker created**, run fails (detected only) |
| stray `json.py`, `hashlib.py`, `argparse.py`, `unittest.py` with markers | **refused before import**, exit 3, no marker | `json.py`: refused before import, no marker | `hashlib.py`, `json.py`: **executed**, run fails; `argparse.py`: not executed (already loaded by unittest) |
| runner started without a safe path, with stray `json.py` and `argparse.py` | **refused before any import**, exit 3, no marker | — | — |
| `QWSE_REAL_TESTS`, `QWSE_PRIVATE_SUITE_TEST_REASON_DEV`, other `QWSE_*` set | ignored; only safe tests run | ignored | ignored |
| manifest missing / test file changed | refused, exit 3 | refused | changed module refused |
| alternative modes (`discover`, `--discover`, `-p`, `--pattern`) | argparse refuses (exit 2); the runner contains no discovery | — | — |

**Selector tests** (`test` + `test_test_policy`): **44 OK**. That is 35 from v2, plus 9 new:
- 7 official-path tests;
- package-discovery shadowing;
- flat-discovery shadowing detected.

## 5. Safe tests run

`scripts/run_safe_tests.sh`, the isolated runner, at the intermediate v3 state, with `QWSE_REAL_TESTS=1` and
`QWSE_PRIVATE_SUITE_TEST_REASON_DEV=1` set:
- **284/284 passed**, 16 excluded;
- selection `05d6b770…`;
- records `~/.local/state/qwse/test-runs/20261121T195424Z`.

This shows no safe test depends on the user site or on the old `sys.path`.

The final state adds two selector tests (286 selected, selection `a042e621…`) and changes `__init__.py` and both
`conftest.py`. **None of these is used by the official runner.** The two tests ran in the 44 above; the full suite was
not repeated.

## 6. What remains open

- **Flat discovery (`python -m unittest discover -s tests`) is detected, not prevented.**
  - A package sorting before `test.py`, or a stray module shadowing a standard module not yet imported, runs its code
    before the guard. The run then fails.
  - Closing it needs a hook before unittest's first import, which only global or user-side changes provide. Out of
    scope.
  - The official command does not use this path.
- **Current-directory hygiene for non-official commands.** `python -m unittest …` puts the current directory on
  `sys.path`. A stray module there is outside the tests directory and outside the policy's reach.
- **Real pytest:** `not_verified_with_real_pytest`. Nothing was installed; the hooks are exercised with stand-ins
  only.
- **Explicit selection of a safe module** without the guard (`python -m unittest test_core`) runs that module. It
  holds no restricted test.

**Verdict.**
- The official path is fail-closed for the residual case: prevented, not just detected.
- The test infrastructure is **not** declared completely safe, because the non-official flat path only detects.

## 7. Files and hashes

| file | sha256 |
|---|---|
| `FROZEN_test-safety-v3.sha256` (new; private, not exported) | `489aa54bf49cc3d51d95a349fb8fdad7891abb28d1ea146bd21cb3f36daf5c0a` |
| `FROZEN_test-safety-v2.sha256` (unchanged) | `a47af00b2bde3f36dfde7790ca6bb9b62a473ae63117a9537b4783459f8d15fb` |
| `phase4/tests/_qwse_test_policy.py` | `3dbcf772363c583554e7591a3600cc9a865a56133466f1d21c11a14109b0f6ce` |
| `phase4/tests/_test_registry.py` | `2b6073ad9b88f3a6678cdecb2e8def444c2de2e6251a0beb316b126774a5b984` |
| `phase4/tests/__init__.py` | `631e916ed52e53dfdf6fddb5065c00910e689a117f46638a157caaed079580cf` |
| `phase4/tests/conftest.py` | `0b4b1f0a37f499e09abfb3b170d905361b32cf3d10ae169b930c3524580a1742` |
| `conftest.py` | `1e818622bcfced37ba56357a872daf69d2f5dcaee6cce3e3495fcefea836d7b1` |
| `phase4/tests/test.py` | `4f6521f0aae15ab781abd3b58a8f5642f05debec1c3f565b2f5e80f056b490fb` |
| `phase4/tests/test_test_policy.py` | `6b5d95727822e8e3a092bd0a53566a0e76a4130f72d4cde8a2acf46e8fe0af07` |
| `scripts/run_safe_tests.sh` | `7212d4c77e00aacb36710fd3943769706d0cc5e7915784e2bf65ffaa2e2e2232` |

Superseded v2 entries: `_test_registry.py`, `_qwse_test_policy.py`, `test.py`, `run_safe_tests.sh` and
`test_test_policy.py`, plus the entry points `__init__.py` and both `conftest.py`.

**Commits:** none. This session commits and pushes nothing, as instructed. The changes are in the private working
tree only.
