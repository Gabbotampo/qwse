# Phase 4 — Test safety status v2 (2026-11-21)

**Evidence levels, kept apart:**
- **S**: static analysis;
- **T**: synthetic tests (artificial files, harmless processes);
- **E**: environmental diagnostic (physical machine; not run);
- **R**: real models, tools or held-out (never run).

| component | state | evidence |
|---|---|---|
| synthetic tests | verified | T: safe suite (PHASE4_TEST_SAFETY_V2_TESTS §4) |
| RunnerPath thermal | **verified synthetically**: independent of the physical sensor (17 tests) | T; the real sensor is replaced and any use fails the test |
| guard in operational runs | uses only the verified k10temp Tctl (CLI unchanged); `--test-sensor` still only for `qwse-tgtest-*`; injection is Python-API only | S + T (no CLI option, refusal of combined use) |
| thermal thresholds | unchanged: 90 / 95 for 10 s / 100 °C, 2 s, fail-closed | S + T |
| restricted modules | **protected internally**: 7 modules carry the in-module gate as their first code (checked statically), frozen in FROZEN_test-safety-v2 | S + T |
| direct invocation | **refused** before side effects: module or test selection, patterns, import, import from another module, script, runpy | T (synthetic copies of the structure) |
| unknown packages | **refused before execution** on the official command, package discovery, pytest and guarded imports; **limit**: flat discovery runs a package that sorts before `test.py` (detected, run fails) | T |
| registry | **verified**: hash, test list, categories, gate, manifest; missing or changed registry or manifest refused | T |
| inherited variables | ignored (`QWSE_*` removed); never an authorisation | T |
| real pytest | **not verified** (`not_verified_with_real_pytest`): no distribution on the machine, nothing downloaded | S (search) |
| standard safe suite | **passed**: run B 277/277 (run A: 1 failure caused by this session's own write into the repository during the run; that test re-run OK) | T |
| restricted tests (16) | **always excluded**; none run in this session | S + T |
| environmental diagnostic (1) | excluded by default; not run | — |
| historical counts | unchanged (Erratum 1); no retroactive validity | S (logs) |
| C8, T1-a | not authorised | — |

**The suite is not declared completely safe.** Two items stay open:
1. the flat-discovery package limit;
2. real-pytest verification.
