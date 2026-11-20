# Phase 4 — Thermal guard tests (2026-11-20)

- File: `phase4/tests/test_thermal_guard.py`
- Run with: `cd phase4 && python -m unittest tests.test_thermal_guard -v`
- Specification: PHASE4_THERMAL_GUARD_SPEC.md.

## No real load

**Every temperature was simulated:**
- the guard ran in test mode (`--test-sensor FILE`);
- the test wrote millidegree values into that file, replaced atomically;
- test mode only accepts `qwse-tgtest-*` units, and refuses `qwse-rr1-*`.

**Processes and load:**
- Every scope ran `sleep`. The one exception, the stop-timeout test, ran a shell that ignores SIGTERM and runs
  `sleep 1` in a loop.
- No stress tool, CPU loop, compilation, benchmark, Janas or inference was used.
- The 1-minute load average was 0.55 right after the 27 tests.

**Real systemd manager:**
- The integration tests use the real user systemd manager, with real transient scopes and services.
- In every integration test a foreign `sleep 600` started outside all test units must still be alive at the end.
  It always was.

## Results: 27 of 27 passed (107 s)

| # (brief §4.1) | test | simulated condition | expected and observed |
|---|---|---|---|
| 1 | `Logic.test_01`, `Integration.test_i01` | 45–89.9 °C; 60 °C during a 4 s `sleep` | no action; scope ends, wrapper rc 0, status `scope ended`, exit 0, no intervention |
| 2 | `Logic.test_02`, `test_i02_i03_i04` | 90 °C | warning (counted, `first_warn_at` set, `warn` event) |
| 3 | `Logic.test_03`, `test_i02_i03_i04` | 94–94.9 °C, 100 samples | warning only, never a stop |
| 4 | `Logic.test_04`, `test_i02_i03_i04` | 95 °C for 8 s, then 94; again 95 for 8 s; 95 for 6 s in the integration test | no stop; the persistence clock restarts below 95 |
| 5 | `Logic.test_05`, `test_i05` | 95–95.5 °C held | stop at the 6th sample (t = 10 s); integration: wrapper rc 75 after 10–30 s, reason "≥ 95 C for 10 s", orderly, all terminated |
| 6 | `Logic.test_06`, `test_i06_i12` | 100 °C, one sample | immediate stop (< 10 s); reason "immediate"; recorded 100.0 °C; guard exit 10; wrapper rc 75 |
| 7 | `test_i07a`, `test_i07b`, `Logic.test_07_08_09` | sensor file absent at start; deleted during the run | start: preflight refused, wrapper rc 3, no guard and no scope started; run: stop, exit 11, temperature recorded as null (no invented value) |
| 8 | `test_i08`, `Logic.test_07_08_09` | value constant (stale limit 4 s in test mode; 60 s in real mode) | stop, "not updating", exit 11 |
| 9 | `test_i09`, `Logic.test_07_08_09` | "garbage", "abc", "nan", "inf", "-5000", "0", "130000", "" | each refused as a reading; during a run: stop, "not numeric", exit 11 |
| 10 | `test_i10` | the watched scope never appears (appear limit 3 s) | `scope not found`, exit 5, protection never active |
| 11 | `test_i11` | a scope with the expected name but Description `qwse run SOMEONE-ELSE` and no BindsTo | refused ("description"), no intervention; **the foreign scope stays active** |
| 12 | `test_i06_i12` | orderly stop | `orderly` true, `forced` false, `remaining_pids` [], the scope's PIDs gone |
| 13 | `test_i13` | the scope ignores SIGTERM (stop limit 3 s in test mode) | `orderly` false, cgroup check, then `systemctl kill SIGKILL` on that unit: `forced` true, all terminated, `force` event |
| 14 | `test_i14` | `systemctl` replaced by a script that works for 6 calls, then fails like an unreachable bus | after 3 failures: "systemd communication lost", exit 4, `protection_active` false; the stop request error recorded and **not** counted as forced; the guard's exit stopped the scope through BindsTo |
| 15 | `test_i15` | a separate "logger" unit stopped and restarted during the run | guard keeps `watching`; scope ends normally, rc 0 (the guard reads sysfs, never the logger) |
| 16 | `test_i16a`, `test_i16b` | guard service gets SIGTERM; guard service gets SIGKILL | SIGTERM: orderly stop, exit 7, wrapper rc 75; SIGKILL: no record possible, systemd stops the scope through BindsTo, its PIDs gone, wrapper rc ≠ 0 |

**Additional tests:**

| test | checks | result |
|---|---|---|
| `test_i01` (independence) | the guard's cgroup is its own `qwse-thermal-<id>.service`, different from the scope's; PIDs recorded | passed |
| `test_no_guard_no_scope` | a scope requested with BindsTo a guard service that is not running | not started, command not run |
| `test_wrapper_refuses_test_mode_on_rr1_unit` | test sensor with a `qwse-rr1-*` unit | wrapper rc 3, command not run |
| `Logic.test_cli_refusals` | test unit in real mode; rr1 unit in test mode; bad run id | all exit 3 |
| `Logic.test_ownership` | wrong Description, missing or other BindsTo, other Id, cgroup outside the user manager, guard inside the scope | each refused with its reason |
| `Logic.test_real_sensor_discovery` | the real machine | finds k10temp `Tctl`, reading in range (read-only) |

## Defect found by the tests and fixed

- The first run of test 14 timed out. With systemd unreachable:
  - the guard waited the full 60 s stop timeout;
  - it then recorded `forced` true although its `systemctl kill` had failed.
- Fixes:
  - a failed kill request is now recorded as an error, not as forced;
  - the wait gives up after 3 consecutive systemd failures and records "systemd unreachable", so the guard exits
    and systemd's BindsTo= takes over.
- The test now also asserts `forced` is false in that case.

## Real-sensor dry run

The wrapper ran once with the real sensor and a harmless `sleep 6` in a scope `qwse-thermaldry-*`, record in
session scratch only:
- preflight OK at 48.5 °C;
- guard armed; 4 samples, max 57.25 °C;
- status `scope ended`, exit 0.

The real preflight alone also passed: Tctl 52.9–57.8 °C, sensor `/sys/class/hwmon/hwmon4/temp1_input`.

## Full Phase 4 suite

`cd phase4 && python -m unittest discover -s tests`:
- **111 tests, OK, 2 skipped**: the 2 tests that read real tensors, which run only with `QWSE_REAL_TESTS=1` and
  were not enabled;
- before this work: 84 tests, OK, 2 skipped;
- the 27 new tests are additions. No existing test was changed.

## Not tested by execution

- `run_rr1_regression.sh` itself was not run. Running it would hash the model and start suites, which this
  authorisation does not cover.
- Its integration was checked by `bash -n` and by review only. Review found one problem, which was fixed before
  publication:
  - `rr1_guard.py` gives up if its scope does not appear within 60 s, while the wrapper's preflight may wait up to
    15 min for the CPU to cool;
  - the runner now runs the thermal preflight before it starts `rr1_guard.py`.
- The four historical runners were checked by running one of them (`run_rr1_rerun2.sh`). It printed its refusal
  and exited 2 before doing anything else.
