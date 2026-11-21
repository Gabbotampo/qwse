# Phase 4 — Test safety v2: tests and results (2026-11-21)

Every test here uses artificial files and harmless processes (sleep, echo, python stand-ins, test-only user systemd
units). No real GGUF, model, toolchain binary, held-out file or network is involved. No restricted category was
enabled. Runs were started at the lowest CPU and I/O priority (`nice -n 19`, `ionice -c3`).

## 1. Thermal guard (synthetic sensor)

### RunnerPath (`test_thermal_guard_e2e.RunnerPath`)

**Setup.** The production `suite()` of `run_rr1_regression.sh`, the production wrapper, the production
`rr1_guard.py` and the real guard module run as usual. Only the temperature source is replaced. Every test also
checks three things:
- the real sensor was never touched (`discover_sensor()` replaced by a failing recorder);
- no unit is left behind;
- a foreign `sleep` process survives.

| # | test | synthetic input | checked | result |
|---|---|---|---|---|
| r1 | normal start | 50 °C | rc 0, records 0600 in a 0700 directory, sensor `SYNTHETIC`, `sensor_injected`, not test mode, production thresholds/interval/staleness, sampling every 2 s | OK |
| r2 | runner preflight refused | — | rc 3, nothing started | OK |
| r3 | cooling wait (75 s) before rr1_guard | 50 °C | memory guard still watches | OK |
| r4 | wrapper cooling wait after rr1_guard started | 50 °C | memory guard still watches | OK |
| r5 | command exit code | 50 °C | `end rc=7`, runner continues | OK |
| r6 | wrapper refused after rr1_guard started | — | rc 3 in < 50 s | OK |
| r7 | thermal stop ends runner | — | rc 75 | OK |
| r8 | warning at 90 °C | 90 °C | warn samples, no intervention | OK |
| r9 | 94 °C | 94 °C | warns, never stops | OK |
| r10 | 95 °C for < 10 s | 95 °C for 6 s, then 60 °C | no intervention, max ≥ 95 | OK |
| r11 | 95 °C persistent | 95 °C | orderly stop, reason ">= 95 C for", outcome orderly/forced completed, rc 75 | OK |
| r12 | 100 °C for one sample | 100 °C for 2.5 s | immediate stop, rc 75 | OK |
| r13 | sensor stops updating | constant 55 °C | stop after the production 60 s, "sensor not updating", rc 75 | OK |
| r14 | sensor value invalid | "not-a-number" | stop, "not numeric", rc 75 | OK |
| r15 | sensor missing | file removed | stop, "unreadable", rc 75 | OK |
| r16 | guard service terminated | `systemctl stop` of the guard | scope ends (BindsTo), wrapper closes the record (E2E validation D2), rc 74/75 ends the runner | OK |
| r17 | scope stopped | `systemctl stop` of the scope | guard "scope ended", no intervention | OK |
| all | foreign process | `sleep 900` started by the test | alive after every test | OK |

r1–r7 are the earlier tests. Only their sensor source changed; their assertions are unchanged, and r1 gained the
synthetic-source checks.

**One expectation corrected before it ever passed.** r16 first expected rc 75. The production wrapper returned 74
("records incomplete") because the guard ended without a final record. That is the documented behaviour (E2E
validation D2, scenario 8), so the expectation was set to it. No production code was changed for it.

### Logic (`test_thermal_guard.Logic.test_injected_sensor_api_only_and_production_logic`)

- **Accepted:** an updating 50 °C source.
- **Refused:** a constant source (not updating), 92 °C (too hot), and a source raising SensorError.
- **Refused:** combination with `--test-sensor`.
- **No CLI option can inject a sensor** (argparse rejects `--sensor`).
- **Thresholds unchanged** (90 / 95 / 10 s / 100 / 2 s).
- The real sensor is replaced by a failing function during the test.

**Result: OK.** The real-sensor test `test_real_sensor_discovery` is now `environmental_diagnostic`. It was excluded
and not run.

## 2. Selector, direct invocation, integrity, packages (`test_test_policy`, 32 tests; `test.py`, 3 tests)

| group | tests | result |
|---|---|---|
| Discovery | flat fail-closed (unclassified and stale refused, restricted never run, env ignored); package (whole discovery refused before any import, then a clean run); a safe module importing an excluded one | OK |
| DirectInvocation | `python -m unittest <mod>` for 4 restricted modules; single-test selection; `discover -p`; plain import; import from another module; script; `python -m <mod>`; runpy through the package; package selection (safe part runs, restricted skipped, `import never` refused); changed module refused through the guard; manifest missing; registry missing | OK |
| Integrity | clean; test added or removed with a re-pinned sha; module replaced; category or registry changed after the freeze; gate removed or moved; gated module missing from the manifest | OK |
| Packages | unknown package with package discovery (refused before import); flat, sorting after `test.py` (refused by the guard); flat, sorting before `test.py` (**limit**: its code runs, the run fails); namespace package; pytest hook with an unknown package | OK |
| Runner | plan refuses then runs safe only (records, counts, 0700); opt-in refusals and pre-check, with no opt-in run; plan hash and held-out never selected | OK |
| Registry | real directory fully classified; real default selection equals the expected 16 restricted tests; registry is a pure literal (bad categories, mixed safe, ungated restricted, wrong version); env sanitiser | OK |
| PytestHooks (stand-ins) | ignore-collect (root and directory conftest); modifyitems deselects and refuses; pytest.ini paths | OK, **stand-ins only** |
| test.py | guard installed, restricted not imported; tree classified, nothing pre-imported; inherited variables removed | OK |

**Result: 35 tests OK.**

## 3. Real pytest

**Not available on the machine.** The search covered site-packages, `/home`, `/opt`, `/usr/local`, `/usr/lib`, the
pip HTTP cache, the uv cache and pacman. Nothing was installed or downloaded.

Status: `not_verified_with_real_pytest`.

## 4. Safe suite (`scripts/run_safe_tests.sh`)

**Common to both runs:**
- started with `QWSE_REAL_TESTS=1` and `QWSE_PRIVATE_SUITE_TEST_REASON_DEV=1` set on purpose: `scripts/run_safe_tests.sh` removed both
  (`env -u`) before the runner started, so `selection.json` shows `removed_env: []` and the runner saw no `QWSE_*`;
- selection: **277 selected, 16 excluded**;
- selection sha256 `9efb66cc840709419be10e1bfc4b2b58f2cc70625478d98ba71340a4e669a6b6`;
- dry collection before the runs: flat and package modes both gave 289 cases (277 safe + 11 stubs + 1 skipped
  `test_moe_capture`), with no errors, `test_moe_capture` not imported and no `QWSE_*` left.

| run | records | result |
|---|---|---|
| A | `test-runs/20261121T173052Z` | 277 run, 276 passed, **1 failure**: `test_private_harness.Pipeline.test_guard_unchanged` (exit 29, isolation check failed). Cause: during this run, this session's documentation generator wrote a file into the repository (`docs/PHASE4_TEST_INVENTORY_V2.md`, 18:32:06–18:32:17, then moved out). The orchestrator's repository-write check correctly detected it. Re-run of that test alone: OK |
| B | `test-runs/20261121T175106Z` | **277 run, 277 passed, 0 failures, 0 errors, 0 skipped. Exit 0** (1164 s). No repository file was touched during this run |

**Verdict: the standard safe suite passes (run B).** Run A is kept as recorded, with its cause.
