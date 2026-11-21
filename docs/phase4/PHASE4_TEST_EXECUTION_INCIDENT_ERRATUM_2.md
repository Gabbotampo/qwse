# Phase 4 — Test execution incident, Erratum 2 (2026-11-21)

This complements PHASE4_TEST_EXECUTION_INCIDENT_ERRATUM_1. Erratum 1 is not modified.

## 1. Historical counts: unchanged

No new evidence about the earlier runs was found. The reconstructed table of Erratum 1 stands:

| run | restricted tests executed | compliant passed |
|---|---:|---:|
| 146 | 9 | 135 |
| 169 | 9 | 158 |
| 185 | 9 | 174 |
| 209 | 10 | 197 |
| 227 | 10 | 215 |
| 247 | 13 (inferred) | 231 |
| third run | 4, plus 1 not completed | 80 completed |
| 242 | 8 | 232 |

**Three things are kept separate:**
- *technical pass*: all restricted tests that ran passed;
- *compliant execution*: only the last column;
- *valid evidence of the project's test safety*: none of these runs. They predate protocol 2 and include
  unauthorised operations.

**No retroactive validity** is given to any test executed outside its authorisation.

## 2. New verified information

1. **Environmental dependency.** `test_thermal_guard.Logic.test_real_sensor_discovery` read the real k10temp Tctl in
   every earlier full run, and in the protocol-1 safe run.
   - Reading the CPU sensor was not a prohibited operation in those briefs. It is not counted as an unauthorised
     execution.
   - It is now classified `environmental_diagnostic` and excluded by default.
   - **Correction to Erratum 1 and the protocol-1 safe suite report:** the protocol-1 "safe" suite therefore
     contained one environmental test. Its count of 247 safe tests included it.
2. **The six RunnerPath failures** of the protocol-1 safe run (2026-11-21, records
   `~/.local/state/qwse/test-runs/20261121T163232Z`) were the real sensor reading 97.25–97.75 °C, unchanging, under
   the owner's own CPU load.
   - RunnerPath used the real sensor through the runner's and the wrapper's preflight and the guard service.
   - They now use an injected synthetic sensor (PHASE4_TEST_SAFETY_V2 §6) and pass independently of the machine's
     temperature.
3. **Protocol 1 had two bypasses**, now closed except for one documented case (PHASE4_TEST_SAFETY_V2 §3, §5):
   - direct selection of a frozen restricted module (`python -m unittest test_moe_capture`, `-p` patterns, script
     execution);
   - import of an unknown package directory before classification.
4. **The protocol-1 statement "pytest hooks verified with stand-ins" is unchanged.** No real pytest exists on the
   machine, so the status stays `not_verified_with_real_pytest`.

## 3. Incident status

| item | state |
|---|---|
| unauthorised executions | documented (Erratum 1); none since protocol 1 |
| restricted tests | excluded by default on every path; frozen restricted modules carry an in-module gate (new freeze `FROZEN_test-safety-v2`) |
| direct invocation | refused before side effects (synthetic proof) |
| unknown packages | refused before execution, except flat discovery of a package sorting before `test.py` (detected, run fails) |
| real pytest | not verified |
| safe suite | PHASE4_TEST_SAFETY_V2_TESTS |

**The incident is closed for the measures under the project's control.** Two items stay open: the flat-discovery
package limit and the real-pytest verification.
