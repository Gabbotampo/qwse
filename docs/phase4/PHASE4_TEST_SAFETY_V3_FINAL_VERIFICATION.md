# Phase 4 — Test safety v3: final verification (2026-11-21)

This verifies the v3 working tree as it stands: infrastructure only, **no model validation**. It complements
PHASE4_TEST_SAFETY_V3, which is not modified.

**Labels:**
- **V**: verified;
- **D**: declared by a source;
- **N**: not verified;
- **B**: blocked.

## 1. Starting state [V]

- **Public repository:** branch `main`, HEAD `bb76eca`, clean. v3 is not published.
- **Private tree:** no git history; every change is uncommitted.
- **Changed after run B** (284/284, records `test-runs/20261121T195424Z`, started 20:54:24 local):

  | file | reason |
  |---|---|
  | `conftest.py`, `phase4/tests/conftest.py`, `phase4/tests/__init__.py` | standard modules imported before the directory goes on sys.path |
  | `phase4/tests/test_test_policy.py` | two new tests |
  | `phase4/tests/_test_registry.py`, `FROZEN_test-safety-v3.sha256` | re-pinned after those edits |

  Also changed, but not code: documents (`PHASE4_TEST_SAFETY_V3.md`, `PHASE4_AGENTWORLD_LINEAGE_AUDIT_V2.md`, the
  decision log, `claude.md`) and the lineage metadata files.
- **No repository file changed during run B** (checked by mtime over the run window).

**Before testing:**
- manifest v3 verifies (18 files);
- the seven protected modules equal their v2 manifest entries;
- the historical manifests are unchanged, with the same file hashes as recorded earlier;
- `export_public.py` is `24f1cb02…`, unchanged.

**Private data in a future export: none new.**
- The exporter would publish `phase4/tests/*.py` (byte-identical, nothing scrubbed), `scripts/*.sh`,
  `docs/phase4/*.md` and `analysis/**/*.json`.
- The JSON includes the public Hub and GitHub metadata saved for the lineage audit. It is third-party public
  metadata; the discussion listings contain public user names.
- `/home/` appears only as the existing `f"/home/{USER}"` test strings, already public.
- No FROZEN manifest and no `docs/phase4/lineage_requests/` draft is exported: the exporter's globs do not cover
  them.

## 2. Conditions [V]

| check | value |
|---|---|
| load average | 1.1 |
| Tctl | 61 °C |
| heavy processes | none |
| priority | `nice -n 19`, `ionice -c3` |

## 3. Tests run

| test | result |
|---|---|
| selector: `test` + `test_test_policy`, incl. the 9 v3 cases | **44/44 OK** |
| `QWSE_REAL_TESTS=1 QWSE_PRIVATE_SUITE_TEST_REASON_DEV=1 scripts/run_safe_tests.sh` | **286 selected, 16 excluded, 286 passed, 0 failed, 0 errors, 0 skipped**, exit 0 (1161 s); selection `a042e6215dc906e130fa2dcab1230684f024c1378895cc1c94f57d5fcf9fd22b`; records `~/.local/state/qwse/test-runs/20261121T202242Z` |

The expected 286 / 16 matched.

The wrapper removed both variables (`env -u`) before the runner started, so `removed_env: []` in `selection.json`.

**Integrity cases (synthetic trees, inside the 44):**
- unregistered files;
- modified files;
- tests added or removed without a registry update;
- missing manifest;
- restricted modules not selectable through the runner;
- environment variables ignored;
- alternative modes (`discover`, `--discover`, `-p`, `--pattern`) refused.

All refused as required.

**Not run:**
- restricted, protected and environmental-diagnostic tests;
- unfiltered discovery on the real repository;
- real pytest: not installed, nothing installed; stays `not_verified_with_real_pytest`.

## 4. Final hashes [V]

- **No change from the tests.** A full path/size/mtime listing of the repository, excluding models, tools, .git,
  .venv and `__pycache__`, is identical before and after the suite (0 differences).
- **Manifest v3** verifies against the final tree. sha256 `489aa54bf49cc3d51d95a349fb8fdad7891abb28d1ea146bd21cb3f36daf5c0a`.
- **Previous manifests unchanged:**

  | manifest | sha256 (first 16) |
  |---|---|
  | `FROZEN_test-safety-v2` | `a47af00b2bde3f36` |
  | `FROZEN_phase4-plan` | `e4f9d2f35c50a733` |
  | `FROZEN_reason-dev-v1` | `bfcdf5996ed6dd05` |
  | `FROZEN_t1-spec-v1` | `e95e09e419c2799d` |
  | `FROZEN_phase4-dev` | `15af8ef80a0d890f` |

  The others verify too.
- **Registry:** meta `{registry_version: 3, protocol: 2, manifest: ../../FROZEN_test-safety-v3.sha256}`.
  - Categories used: exactly the eight defined ones, none unknown.
  - Only `safe_synthetic` is selectable by default.
  - Plan problems: none.
- **The official path exports nothing.** `run_safe_tests.sh` only writes private records under
  `~/.local/state/qwse/test-runs/` (0700).

The v3 file hashes are listed in PHASE4_TEST_SAFETY_V3 §7. They are unchanged by this verification.

## 5. Differences from v2 and residual limits

**Differences from v2:**
- isolated runner (`python3 -I`), refusing to run without a safe path, checked before any import;
- refusal of every unregistered file in `phase4/tests`;
- standard-library pre-import in `__init__.py` and both `conftest.py`;
- pre-import detection of shadowing modules in `test.py`;
- registry v3 and manifest v3.

**Limits that remain:**
- **Flat `python -m unittest discover -s tests`** (not the official path; the frozen README command) is detected,
  not prevented. A package sorting before `test.py`, or a stray module shadowing a not-yet-imported standard module
  (shown: `hashlib.py`, `json.py`), runs before the guard; the run then fails.
- **Current directory of non-official `python -m unittest` commands:** outside the policy's reach.
- **Real pytest:** `not_verified_with_real_pytest`.

**Verdict.**
- All checks pass, so v3 is **ready as a publication candidate**.
- It is **not** declared completely safe, because of the non-official flat path.
- No export, commit or push was made.
