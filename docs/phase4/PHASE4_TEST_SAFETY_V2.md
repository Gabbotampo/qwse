# Phase 4 — Test safety v2 (protocol 2) (2026-11-21)

This supersedes PHASE4_TEST_SAFETY_POLICY (protocol 1) for everything below. That document is not modified. Protocol
2 closes three gaps of protocol 1:
- direct selection of a restricted module;
- import of unknown packages, closed except for one documented case;
- dependence of the safe suite on the physical CPU temperature.

## 1. Categories and authorisations

| category | default | can be authorised later |
|---|---|---|
| `safe_synthetic` | included | — |
| `external_tool_execution` | excluded | yes, alone, with a written authorisation |
| `real_model_metadata` | excluded | yes, alone |
| `real_weight_access` | excluded | yes, alone |
| `inference` | excluded | yes, alone |
| `network_access` | excluded | yes, alone |
| `environmental_diagnostic` (**new**) | excluded | yes, alone. Reads the physical machine, e.g. the real k10temp sensor |
| `heldout_access` | excluded | **never** through the test infrastructure |

Definitions as in protocol 1. `environmental_diagnostic` is a test whose result depends on the physical environment;
it is not needed to verify any synthetic logic.

- **No category was enabled in this session.**
- Inherited variables (`QWSE_REAL_TESTS`, `QWSE_PRIVATE_SUITE_TEST_REASON_DEV`, any `QWSE_*`) are removed and are
  **never an authorisation**.
- A future opt-in exists only through `_qwse_test_policy.py run --allow <category> --authorisation "…" --confirm
  <hash>`, one flag per category. `heldout_access` is refused there too.

## 2. Registry v2 (`phase4/tests/_test_registry.py`)

`REGISTRY = {"meta": {"registry_version": 2, "protocol": 2, "manifest": "../../FROZEN_test-safety-v2.sha256"},
"modules": {...}}`. Each module entry holds:
- `sha256`;
- `import` (`safe` | `never`);
- `notes`;
- `gate`;
- an explicit category list for every test.

**Refused:**
- a missing or unknown meta;
- an unknown category;
- `safe_synthetic` combined with another category;
- `gate` not equal to "has a restricted test";
- `import: never` together with safe tests;
- an unregistered, changed, mismatching, ungated or unfrozen module;
- a missing manifest, or a registry or policy file whose hash differs from the manifest.

**A new version of a module never becomes safe by itself.** Its sha256 changes, so it is refused until a new
static review updates the registry and the manifest.

## 3. In-module gate (protected modules)

The seven modules with a restricted test are `test_moe_capture`, `test_reason_dev`, `test_dev_sets`, `test_stream`,
`test_private_harness`, `test_reason_dev_private` and `test_thermal_guard`. Each begins, right after its docstring and
`__future__` imports, with exactly:

```python
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))
import _qwse_test_policy as _qwse_policy  # noqa: E402
_qwse_policy.module_gate(__file__, __name__)  # refuses before any other import (PHASE4_TEST_SAFETY_V2)
```

`classify()` checks **statically** that these are the first statements. If the gate is moved or removed, the module
is refused.

**What `module_gate` checks:**
1. The module identity, from its own file.
2. Its registration.
3. Its sha256.
4. Its categories.
5. Its presence in the frozen manifest.
6. That it is being executed by the policy guard's loader. That loader replaces every unauthorised test with a skip
   stub before anything runs.
7. For an `import: never` module, an authorisation covering all of its categories. None exists.

**Any failure raises `RestrictedModuleRefused` before the module imports anything else.** It applies to:
- `python -m unittest <module>` and `<module>.<Class>.<test>`;
- discovery patterns (`-p "test_moe*"`);
- `import <module>`, also from another test;
- `python <file>.py`, `python -m <module>` and runpy through the package;
- foreign runners, and pytest `--import-mode=importlib`, which bypasses import hooks.

## 4. Invocation paths

| path | behaviour |
|---|---|
| `scripts/run_safe_tests.sh` (**official**) | static plan; prints selected and excluded; refuses on any problem (exit 3); runs only selected ids; private records |
| `cd phase4 && python -m unittest discover -s tests` (flat; frozen README) | `test.py` installs the guard first; restricted modules skipped unimported or stubbed; unknown modules and packages refused unexecuted; the limit in §5 |
| `cd phase4 && python -m unittest` / `discover -s tests -t .` (package) | `__init__.py`: **whole discovery refused before any test import** on any classification problem, then guarded discovery |
| `python -m unittest tests.<module>` (package selection) | safe module: runs; mixed module: safe part runs, restricted tests skipped; `import: never` module: refused (SkipTest at import, exit ≠ 0) |
| direct selection without the package | gated modules: refused by the in-module gate; safe modules: run (no restricted content) |
| pytest | `pytest.ini` + root and directory `conftest.py`: never collects outside `phase4/tests`, never imports restricted or unknown modules, collects **nothing** when an unknown directory exists, stops on classification problems, deselects restricted tests. **Not verified with a real pytest** (§7) |

## 5. Packages and early imports

The rule: **an unregistered package or module in `phase4/tests` is never part of the suite.**

**Where it is enforced:**
- **Guard** (`sys.meta_path`): refuses, without executing, every import whose origin is in the tests tree, unless it
  is a registered flat module or an infra file. This covers packages, nested packages and namespace packages.
- **Package discovery:** refuses the whole run before importing anything.
- **pytest:** ignores everything.
- **Official runner:** refuses before importing.

**Measured order (synthetic fixtures).**

| case | result |
|---|---|
| package discovery with `aa_pkg/` | refused before any import; no marker |
| flat discovery with `zz_pkg/` (sorts after `test.py`) | refused by the guard; no marker |
| namespace package `zz_ns/` | refused on import; the plan refuses the tree |

**Remaining limit, shown by a test, not hidden.**
- Flat discovery (`discover -s tests`) imports a package directory whose name sorts **before** `test.py`, for example
  `aa_pkg/`, before any project code runs.
- Python offers no project-local hook earlier than the first import. Changing interpreter-wide startup
  (sitecustomize, `.pth`) is a global change and is not authorised.
- The package's `__init__` code therefore runs. `test.py` detects it, and the run fails ("package code from the tests
  tree ran before the guard").
- Restricted tests still never run.
- The official command, package discovery and pytest are not affected.

## 6. Thermal guard sensor

**Production.** The CLI (`scripts/thermal_guard.py preflight|watch`) reads only the verified k10temp Tctl, found by
driver and label (on this machine `/sys/class/hwmon/hwmon4/temp1_input`). The existing `--test-sensor` stays limited
to `qwse-tgtest-*` units.

**Injection, test-only.** New keyword argument `main(argv, *, sensor=…)`:
- reachable only from Python code; there is no CLI option or environment variable for it;
- cannot be combined with `--test-sensor`;
- the records carry `sensor_injected: true` and the injected sensor's description.

**Unchanged:** thresholds (90 / 95 for 10 s / 100 °C), 2 s sampling, staleness (60 s), timeouts, and the stop and
fail-closed logic.

**RunnerPath** runs the real `run_rr1_regression.sh` `suite()`, the real wrapper, the real `rr1_guard.py` and the
real guard module. Only the temperature source is replaced, by a synthetic sensor defined in the test's stand-in. The
stand-in also replaces `discover_sensor()` with a function that records any attempt and fails, so the real sensor
**cannot** be used without the test failing.

## 7. pytest

**Search done (no download, no installation):**
- system and user site-packages;
- every directory under `/home`, `/opt`, `/usr/local` and `/usr/lib` (`_pytest`, `pytest-*.dist-info`, wheels);
- the pip HTTP cache (wheel contents scanned for `_pytest/__init__.py`);
- the uv cache;
- pacman packages.

**No pytest distribution exists on the machine.** A verifiable install without download is therefore impossible.

Status: **`not_verified_with_real_pytest`**. The hooks are exercised with stand-in objects only.

## 8. Frozen manifest `FROZEN_test-safety-v2.sha256`

- Lives at the repository root. It is not exported, so its full content is reproduced in §9.
- Lists full sha256 values, paths, the category of each module, protocol 2 and registry version 2.
- **Earlier manifests are unchanged.** For four test files they are now superseded:
  - `FROZEN_phase4-plan`: `test_moe_capture`, `test_stream`, `test_dev_sets`;
  - `FROZEN_reason-dev-v1`: `test_reason_dev`.

  `sha256sum -c` reports exactly those four entries as changed.
- **Public tree.** It has no root manifest, so the protected modules and the safe runner refuse there (fail-closed).
  To enable them, place the manifest below at the root.

## 9. Manifest content

```
# FROZEN test-safety-v2 — QWSE Phase 4 test safety, protocol 2, registry version 2
# created 2026-11-21; docs/phase4/PHASE4_TEST_SAFETY_V2.md. Earlier manifests unchanged:
# FROZEN_phase4-plan (test_moe_capture, test_stream, test_dev_sets v1) and FROZEN_reason-dev-v1 (test_reason_dev v1)
# are superseded for those test files by this manifest. Check: grep -v '^#' FROZEN_test-safety-v2.sha256 | sha256sum -c
# phase4/tests/test_dev_sets.py: category=protected test module (in-module gate); restricted: external_tool_execution, heldout_access; import safe; protocol=2; registry=2
# phase4/tests/test_moe_capture.py: category=protected test module (in-module gate); restricted: external_tool_execution, inference, real_model_metadata; import never; protocol=2; registry=2
# phase4/tests/test_private_harness.py: category=protected test module (in-module gate); restricted: heldout_access; import safe; protocol=2; registry=2
# phase4/tests/test_reason_dev.py: category=protected test module (in-module gate); restricted: external_tool_execution, real_model_metadata; import safe; protocol=2; registry=2
# phase4/tests/test_reason_dev_private.py: category=protected test module (in-module gate); restricted: external_tool_execution, heldout_access; import safe; protocol=2; registry=2
# phase4/tests/test_stream.py: category=protected test module (in-module gate); restricted: network_access, real_weight_access; import safe; protocol=2; registry=2
# phase4/tests/test_thermal_guard.py: category=protected test module (in-module gate); restricted: environmental_diagnostic; import safe; protocol=2; registry=2
# phase4/tests/_test_registry.py: category=registry; protocol=2; registry=2
# phase4/tests/_qwse_test_policy.py: category=policy and guard; protocol=2; registry=2
# phase4/tests/test.py: category=entry point: flat unittest discovery; protocol=2; registry=2
# phase4/tests/__init__.py: category=entry point: package unittest discovery; protocol=2; registry=2
# phase4/tests/conftest.py: category=entry point: pytest (directory); protocol=2; registry=2
# conftest.py: category=entry point: pytest (root); protocol=2; registry=2
# pytest.ini: category=entry point: pytest rootdir; protocol=2; registry=2
# scripts/run_safe_tests.sh: category=entry point: official command; protocol=2; registry=2
# phase4/tests/test_test_policy.py: category=selector, package and integrity tests (safe_synthetic); protocol=2; registry=2
# phase4/tests/test_thermal_guard_e2e.py: category=RunnerPath with injected synthetic sensor (safe_synthetic); protocol=2; registry=2
# scripts/thermal_guard.py: category=thermal guard with the API-only injectable sensor (thresholds unchanged); protocol=2; registry=2
7a0f4d826ce298ce8f413d1a9114a6318f689b1dfae65b8eaeb7cfb947f12386  phase4/tests/test_dev_sets.py
437412babeb8d323b47b0fa48d8bdda79399455830a6d9a0892ea4df5ed3a6aa  phase4/tests/test_moe_capture.py
7f1c748c2e034b23bead161453105e7714a76162d04a4145cc4fde30df4cfa93  phase4/tests/test_private_harness.py
d07a6f629cbf52ee9b11b2294623be217113a60712b7b05bfaf69ab04639902d  phase4/tests/test_reason_dev.py
1f0f2212f623bfc79f4796a3f57ff83aacc5fc7fd4e6e23d368effeb55983d51  phase4/tests/test_reason_dev_private.py
1e0226981764c93c3bf9b09f45aba6f58911a1f580995c2b9745f7ace0299ee2  phase4/tests/test_stream.py
0e579c2744c1bb7da8af45b945f32003430d94c5036ef70e4798559bdf77d88f  phase4/tests/test_thermal_guard.py
ca121182d90b21bb400bcffb112a49628da8f83659f880e9f1ee6e8ed45ff1dd  phase4/tests/_test_registry.py
2fddb055a5e3162b550a8204977f743e870ec1e99168f899e4df7d216bb858b0  phase4/tests/_qwse_test_policy.py
b12502731eabe2b0a60ff917358b90bd6feeb2258a5fb8724d1909ec2639604c  phase4/tests/test.py
30742772ab24bb00a9af3482a51962a4cb2b426df81e43d909089f2c0b91524a  phase4/tests/__init__.py
1298c121d147b4aba55f1c7daf3ac33bc628ff718b9c0c678e58a19519cf0eff  phase4/tests/conftest.py
2c32d6f7c1418b8cf4d3e9c5986e8e77d773d908f7eb9241af92fd9d390d9c86  conftest.py
8014b1c5c4f1b06a74d0b312adb70ab9220879ac821eb44f41fd9189cfc4ea3c  pytest.ini
81ea8f1d130cbf92d93adca19a132d3f8d4ab2de89d9f58c5cf5fdd2f48c2760  scripts/run_safe_tests.sh
642d40b431852eae8169dd1ccc811fe6fb7393712f32d2f599a94a5a1e979d50  phase4/tests/test_test_policy.py
c468dc2c77de19d036ca830a6bfc4a814a80a201b3974c82cb1e800eb633b2ba  phase4/tests/test_thermal_guard_e2e.py
c1ba00a7b1d6785dad3b90d790fcd2c0f43b6e4a37d115ee1c277f39f5b7c6fc  scripts/thermal_guard.py
```
