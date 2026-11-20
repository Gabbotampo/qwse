# Phase 4 — Thermal guard specification (2026-11-20)

The guard is mandatory for every heavy rr1 session from 2026-11-20. It is independent of the thermal logger
(`scripts/rr1_thermal_log.sh`, unchanged) and of the memory and contamination guard (`scripts/rr1_guard.py`,
unchanged).

Code:
- `scripts/thermal_guard.py`: the guard;
- `scripts/rr1_guarded_scope.sh`: the only sanctioned launch path.

Tests: `phase4/tests/test_thermal_guard.py` (PHASE4_THERMAL_GUARD_TESTS.md). Sensor analysis:
PHASE4_THERMAL_SAFETY_AUDIT.md.

## 1. Sensor

- k10temp `Tctl`, found by driver name and label under `/sys/class/hwmon`, never by hwmon number. Unit:
  millidegrees Celsius.
- The guard accepts it only on a verified CPU model (`EXPECTED_CPU = ("AMD Ryzen 7 4800H",)`). The audit
  established that k10temp applies no offset to this model.
- On any other CPU the guard refuses: the meaning of its Tctl has not been verified. It also refuses if k10temp
  exposes `Tdie`, which would mean Tctl carries an offset.
- There is **no fallback to any other sensor**: not the GPU `edge`, not the SSD, not "the highest value".

## 2. Thresholds and sampling

| verified CPU temperature (Tctl) | action |
|---|---|
| ≥ 90 °C | warning: counted, first time recorded, an event at most every 60 s |
| ≥ 95 °C held for ≥ 10 s (every sample ≥ 95 from the first one) | orderly stop of the session |
| ≥ 100 °C (a single sample) | immediate orderly stop |

- Sampling every **2 s**.
- The thresholds and the 10 s persistence are constants in the code. They have no command-line or environment
  override, not even in test mode.
- The 100 °C ceiling keeps a 5 °C margin below AMD's 105 °C Tjmax.
- Hardware and firmware thermal protection are never touched.
- **Consequence [I], from the audit:** at the thermal levels logged during the rr1 sessions of 2026-11-18/20
  (plateau 97–100 °C), every heavy suite would be stopped within minutes. Under those conditions the guard
  prevents heavy sessions, which is the protective intent. Changing that is the owner's decision, through cooling
  or the thresholds.

## 3. Fail-safe behaviour

| condition | when | result |
|---|---|---|
| no verified sensor (wrong CPU, no k10temp Tctl, Tdie present) | preflight / guard start | session not started (exit 3) |
| reading not numeric, NaN, infinite, ≤ 1 °C or ≥ 125 °C | any time | before start: refused; during a run: orderly stop (exit 11) |
| sensor file missing or unreadable, or a read hanging > 2 s | any time | same as above |
| value unchanged for ≥ 60 s (sensor not updating; Tctl normally changes every ~0.1 s) | any time | same as above |
| preflight: value did not change in 3 s | preflight | refused |
| CPU ≥ 90 °C at preflight | preflight | waits up to 15 min to cool, then refused |
| scope does not appear within 180 s | guard | `scope not found` (exit 5); protection never declared active |
| scope name, description or BindsTo do not match the run | guard | refused, the scope is **not touched** (exit 5) |
| 3 consecutive failures talking to systemd | guard | protection declared lost, a stop is attempted, the guard exits (exit 4) |
| guard receives SIGTERM, SIGINT or SIGHUP | guard | orderly stop of the scope, then exit 7 |
| guard killed (SIGKILL, crash) or its service stopped | systemd | systemd stops the scope through `BindsTo=` |
| guard service not running when the scope is requested | systemd | the scope does not start |

Missing values are never replaced by zero or by the last value. An error inside the guard can only end the
session; it is never read as a safe temperature.

## 4. Independence and scope handling

**The wrapper:**
- `scripts/rr1_guarded_scope.sh RUN_ID UNIT OUT_DIR [-p PROP ...] -- command...`
- It starts the guard as its own transient user service `qwse-thermal-RUN_ID.service`. That is a separate cgroup,
  outside the scope, the runner and the measured command.
- It starts the scope only after the guard's record shows `waiting_for_scope`.
- The scope is started as `systemd-run --user --scope --unit=UNIT --description="qwse run RUN_ID" -p
  BindsTo=qwse-thermal-RUN_ID.service -p After=qwse-thermal-RUN_ID.service`.

**The guard accepts a scope only if all of these hold:**
- its Id is exactly `UNIT.scope`;
- it is loaded and active;
- its Description is exactly `qwse run RUN_ID`;
- its `BindsTo` contains the guard's own service name, read from the guard's own `/proc/self/cgroup`;
- its control group lies under this user's manager (`/user.slice/user-UID.slice/user@UID.service/`);
- the guard itself is not inside that control group.

**During the watch:**
- The guard records the scope's `InvocationID`, control group and PIDs.
- If the InvocationID changes, the scope was replaced. Protection is declared lost; the new unit is not adopted.
- The guard ends when the scope ends. The scope can therefore finish normally without ending the guard early,
  and the guard's own exit then stops nothing.

**Unit names:**
- Real runs use `qwse-*` unit names.
- Test mode accepts only `qwse-tgtest-*` units and refuses `qwse-rr1-*`.
- Real mode refuses `qwse-tgtest-*` units.

## 5. Stop protocol

1. Record the intervention: time, reason, temperature (none if the sensor failed) and sensor path.
2. Note the scope's PIDs and their start times.
3. `systemctl --user stop --no-block UNIT.scope`: systemd sends SIGTERM to the scope's processes only.
4. Wait up to 60 s for the unit to become inactive with an empty control group. That is shorter than systemd's
   own 90 s stop timeout.
5. If the wait times out, and only after checking through `/proc/PID/cgroup` that every listed process is inside
   that scope's control group: `systemctl --user kill --signal=SIGKILL UNIT.scope`. systemd delivers this only to
   that unit's control group. Then wait up to 15 s.
6. Verify that no noted PID with the same start time is still alive and that the control group is empty. Record
   `orderly`, `forced`, `remaining_pids`, `all_terminated` and any error.

The guard never uses `pkill`, `killall`, kill-by-name or PIDs from outside the scope. It never shuts down,
suspends or reboots the machine.

## 6. Records and session identity

**Per run, in `OUT_DIR`:**
- `RUN_ID.thermal.json`:
  - the state, replaced atomically;
  - a run id is used once, and the guard refuses if the file exists.
- `RUN_ID.thermal.events.jsonl`:
  - events (`start`, `waiting_for_scope`, `watching`, `warn`, `systemd_error`, `intervention`, `force`, `end`);
  - appended and fsynced at once;
  - they survive a killed guard.

| field | content |
|---|---|
| `run_id`, `unit`, `guard_unit`, `guard_pid`, `guard_cgroup` | identity of the run and of the guard |
| `scope` | control group, InvocationID, attach time, PIDs at attach |
| `sensor` | driver, label, sysfs path, hwmon, device, CPU model, unit, meaning |
| `thresholds_c`, `interval_s`, `stale_s`, `stop_timeout_s`, `test_mode` | parameters applied |
| `started`, `status`, `protection_active` | start time, current status, whether protection is active now |
| `samples`, `warn_samples`, `max_c`, `max_at`, `first_warn_at` | the watch |
| `intervention` | time, reason, temperature, sensor of an intervention (null if none) |
| `stop` | outcome of the stop protocol |
| `ended`, `exit_code` | end of the guard |

Guard exit codes:

| code | meaning |
|---|---|
| 0 | scope ended without intervention |
| 3 | refused |
| 4 | systemd communication lost |
| 5 | scope missing, foreign or replaced |
| 7 | guard interrupted |
| 10 | thermal stop |
| 11 | sensor failure stop |

Wrapper exit codes:

| code | meaning |
|---|---|
| the command's own code | the guard ended normally |
| 75 | the guard intervened; or it did not end normally and the command returned 0 (a non-zero command code is kept) |
| 3 | refused before the start |

## 7. Integration with rr1

- `scripts/run_rr1_regression.sh`, the template for future rr1 runners:
  - every suite now starts through `rr1_guarded_scope.sh` with run id = suite name, record
    `results/rr1_q36_35b/<suite>.thermal.json`;
  - the thermal preflight, which waits up to 15 min to cool, runs before `rr1_guard.py` is started, because that
    guard waits only 60 s for its scope; the wrapper's own preflight then passes at once;
  - a refusal (3) or a thermal stop (75) ends the whole runner;
  - a thermally stopped suite is not re-run automatically;
  - the two new scripts are added to the inputs it hashes.
- The four historical one-shot runners (`run_rr1_baseline.sh`, `run_rr1_rerun2.sh`, `run_rr1_rerun3.sh`,
  `run_rr1_s2_rerun.sh`) now refuse to run (exit 2), since they start scopes without the guard. Their logic is
  otherwise unchanged.
- The frozen runners, benchmarks and payload scripts (`rr1_ctx32k_v2.sh`, `t0a_measure.py`) are unchanged. The
  thermal logger and `rr1_guard.py` are unchanged and keep running alongside.
- No result or published measurement is changed. No suite was run to test the integration: only synthetic scopes
  running `sleep`, plus one 6-s real-sensor dry run of the wrapper.
