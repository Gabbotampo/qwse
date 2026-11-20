# Phase 4 — Thermal guard end-to-end validation (2026-11-20)

Authorised by the owner on 2026-11-20 ("End-to-End Thermal Guard Validation"). The guard was published in `d688bbf`
(audit and specification), `a485027` (implementation) and `000b0b1` (tests and integration).

This session:
- validated the whole path, wrapper → guard service → scope, and the rr1 runner's `suite()` path;
- used only harmless commands and simulated temperatures;
- **ran no model, Janas, benchmark, inference or artificial load.**

The thresholds are unchanged and still have no override: 90 °C warning, 95 °C for 10 s orderly stop, 100 °C
immediate stop, 2 s sampling, sensor k10temp `Tctl`.

**Levels of evidence, kept apart below:**
- **U**: unit tests with a mocked systemd and cgroup;
- **S**: integrated synthetic tests;
- **E**: end-to-end runs of the real wrapper with real transient units and harmless commands;
- **O**: real passive observation of the sensor at idle.

## 1. Architecture verified (path of a future rr1 suite)

Every step was traced in the code and exercised by at least one test.

| # | step | where | evidence |
|---|---|---|---|
| 1 | runner invoked | `run_rr1_regression.sh` → `suite()` | runner path R1–R7: the production `suite()`, extracted verbatim |
| 2 | thermal preflight (cooling wait up to 900 s) **before** `rr1_guard.py` starts | `suite()` → `thermal_guard.py preflight --wait-cool 900` | R2, R3 |
| 3 | sensor availability: CPU model, k10temp `Tctl`, no `Tdie`, value valid and updating | `discover_sensor`, `preflight` | U (`test_real_sensor_discovery`), E (wrapper preflight on the real sensor in R1–R6) |
| 4 | guard started as its own user service `qwse-thermal-<run>` | wrapper | E (`s01`, `i01`) |
| 5 | scope created only after the guard reports `waiting_for_scope` | wrapper | E |
| 6 | scope identity: Id, Description `qwse run <run>`, BindsTo, user manager, guard outside the scope | `ownership_problem` | U, E (identity tests) |
| 7 | `BindsTo=` / `After=` the guard service | wrapper | E (`s08`, `i16b`, `test_no_guard_no_scope`) |
| 8 | command runs in the scope | wrapper | E (`s01`: the python command's message file written) |
| 9 | monitoring every 2 s against the fixed thresholds | `Guard.run` | E (scenarios 2–7, at the production interval) |
| 10 | orderly stop, then forced only after the 60 s timeout and a cgroup check | `Guard.stop` | E (`s05`, `s06`, `s10`), U (`Outcome`) |
| 11 | termination verified from the kernel's view: cgroup listing, `/proc` PID + start time | `Guard.stop`, wrapper post-check | U, E (`assert_no_orphans` in every E test) |
| 12 | outcome recorded: `<run>.thermal.json`, `<run>.thermal.events.jsonl`, and **new** `<run>.wrapper.json` | guard, wrapper | E |

## 2. Defects found, demonstrated by a failing test first, and fixed

All were reproduced on the published code (`000b0b1`) before any change. 5 failures and 7 errors came from the new
tests; one failure needed a harness fix first (below).

| # | defect (published code) | demonstrating test | fix |
|---|---|---|---|
| D1 | **A command that ends at once** (`true`) ended before the guard attached. The guard kept waiting until its sensor-stale or scope-appear limit, the wrapper returned **75 after 64 s** for a successful command, and the record said "refused: sensor failed before the scope started". | E `test_s01b_immediate_command` (and a manual reproduction: rc 75 after 64 s) | The wrapper writes `<run>.scope_exit` (the command's rc) as soon as its scope ends. A guard still waiting records `scope ended before the guard attached` (exit 0, `attached: false`, `command_rc`). The waiting poll went from 1 s to 0.25 s. |
| D2 | **A killed guard (SIGKILL) left its record claiming `protection_active: true`, status `watching`.** | E `test_s08_guard_sigkill` | After every run the wrapper closes a record without a final exit code: status `guard ended without a final record`, `protection_active: false`, `closed_by_wrapper`. |
| D3 | **Stop results were not classified.** A stop request refused (permission) while the command ended by itself was recorded as an orderly stop (`orderly: true`, "stopped: …"). | U `test_stop_denied_but_processes_ended_is_not_an_orderly_stop` and 6 more `Outcome` tests (all errored: no `outcome`) | `stop.outcome` is one of `orderly_completed`, `forced_completed`, `terminated_request_failed`, `scope_still_active`, `communication_error`, `requested_unverified`. Only the first two produce "stopped: …". Also recorded: `stop_request_ok`, `kill_request_ok`, `comm_error`, `all_terminated` (true / false / **null = unknown**). |
| D4 | **Unknown was reported as terminated.** An unreadable cgroup listing was treated as "no processes", and a live PID whose start time could not be read was dropped. Both gave `all_terminated: true`. | U `test_unreadable_cgroup_is_unknown_not_terminated`, `test_live_pid_with_unreadable_start_is_unknown` | `cgroup_pids` returns `None` when the listing cannot be read. `pid_alive_state` returns `None` when it cannot decide. Either gives `requested_unverified`, never success. No SIGKILL is sent when membership cannot be verified. |
| D5 | **The memory guard could miss a whole suite.** `rr1_guard.py`, started just before the wrapper, gave up after **60 s** without a scope. The wrapper's own preflight may wait up to 900 s to cool, so the suite then ran with no memory or contamination guard. | runner path `test_r4_wrapper_cooling_wait_after_rr1_guard_started` ("rr1_guard.py gave up before the scope started") | `rr1_guard.py` waits up to 960 s for the scope (900 s preflight + 30 s arming + margin). It stops waiting as soon as the wrapper's `<run>.scope_exit` exists. |
| D6 | **A refusal left the runner waiting.** When the wrapper refused after `rr1_guard.py` had started, the runner waited out `rr1_guard.py`'s window (63.7 s measured) before ending. A suite command that itself exits 3 was also indistinguishable from a refusal. | runner path `test_r6_wrapper_refused_after_rr1_guard_started` | The runner tells a refusal by the **absence** of `<run>.scope_exit`, not by rc 3. On a refusal it ends its own background `rr1_guard.py` (its `$!` PID, never by name) and exits 3. rc 75 still ends the runner. |
| D7 | **Introduced by the first fix of D5, caught before publication.** With the longer window, a scope that never started left `rr1_guard.py` waiting up to 960 s. | runner path `test_r7_thermal_stop_ends_runner` (timed out at 400 s) | Fixed together with D5, by the `scope_exit` check. |

**Also changed:**
- **Found, not fixed: publication of future guard records.** The public export includes `results/**/*.json` and
  `*.jsonl`. It would therefore publish the per-run records (`*.thermal.json`, `*.thermal.events.jsonl`,
  `*.wrapper.json`) that future rr1 runs write to `results/rr1_q36_35b/`. The fix belongs in
  `scripts/export_public.py`, but that file is listed in `FROZEN_phase4-plan.sha256`.
  - During this session an exclusion was added to it by mistake.
  - It was reverted before any commit; the frozen hash was re-verified OK.
  - **Owner decision needed:** authorise the exclusion in the frozen export script, or rename or relocate the
    records. Until then, these files must be kept out of any export by hand. No such file exists in `results/`
    today.
- One existing test (`test_thermal_guard.py::test_i16b`) asserted the old D2 behaviour (status `watching` after
  SIGKILL). It now asserts the closed record.

**Test-harness corrections, not defects of the guard:**
- The harness's stand-in guard read its paths from the environment, which a systemd service does not inherit.
  The paths are now written into the stand-in.
- The background-child test first used a constant simulated sensor. The guard correctly declared it stale after
  60 s. The test now uses a varying value.
- The first varying value alternated every 1 s, which is in phase with the 2 s sampling: the guard always read the
  same value and again declared it stale. It now cycles 3 values every 0.7 s.

## 3. End-to-end results (real wrapper, real units, harmless commands)

`phase4/tests/test_thermal_guard_e2e.py`, 35 tests:
- `Outcome`: 8, level U;
- `E2E`: 20, level E/S;
- `RunnerPath`: 7, level E/S.

Unless stated otherwise:
- production interval (2 s), stop timeout (60 s), stale limit (60 s) and appear limit (180 s);
- temperatures written into a test sensor file;
- in every E and RunnerPath test, a foreign `sleep 900` outside all units must survive, and did.

### 3.1 Normal start and completion

| test | command | checked | result |
|---|---|---|---|
| `s01` | python: writes "hello" to a file, sleeps 4 s | preflight OK, guard armed, `watching` with `protection_active`, production thresholds and 2 s interval in the record, message written, wrapper rc 0, `scope ended` exit 0, no intervention, no orphans | passed |
| `s01b` | `true` | rc 0 in < 20 s, `scope ended before the guard attached`, no orphans | passed (failed before fix D1) |
| `s01c` | `sleep 3; exit 7` | wrapper rc **7** (propagated), `command_rc` 7 | passed |
| `s01d` | leaves a background `sleep 300` in the scope | the wrapper stops the guard after its 90 s wait; the guard stops the scope; rc 75; nothing left | passed |

"No orphans" (`assert_no_orphans`) means all of these:
- the scope is not active;
- the guard service is not active;
- the scope's cgroup directory is gone;
- no attached PID is alive in it;
- `wrapper.json` shows `scope_active_after` false, `guard_active_after` false, cgroup `absent` / `empty` / `not attached`.

### 3.2 Scope identity

| test | condition | result |
|---|---|---|
| `test_id_wrong_unit_name` | unit `not-qwse-x` | guard refuses (unit pattern), wrapper rc 3, command not run |
| `test_id_description_and_run_id_mismatch_untouched` | foreign scope, Description `qwse run SOMEONE-ELSE` | refused; **foreign scope still active** afterwards |
| `test_id_right_description_but_other_session_untouched` | foreign scope with the right Description but bound to no guard | refused ("not bound"), no intervention, **still active** |
| `test_id_scope_missing` | scope never created | `scope not found`, `protection_active` false |
| `test_i11` (earlier file) | as above | still passes |

No identity failure ever led to a stop. A stop is only issued after attaching to a verified scope.

### 3.3 Guard service unavailable, systemd errors

All of these used test-only units and a stand-in `systemctl` given to the guard only. No pre-existing service was
touched.

| test | condition | result |
|---|---|---|
| `test_no_guard_no_scope` (earlier file) | scope requested with BindsTo a guard that is not running | scope not started, command not run |
| `test_svc_guard_name_taken_refuses` | a unit named `qwse-thermal-<run>` already active | wrapper rc 3, command not run |
| `test_svc_guard_cannot_reach_systemd` | every `systemctl` call fails | guard `refused: systemd communication failed`, no intervention, nothing recorded as stopped, wrapper rc ≠ 0, no orphans (BindsTo stopped the scope) |
| `test_svc_stop_and_kill_denied` | `stop` and `kill` answer "Access denied" (stop timeout 3 s) | outcome `scope_still_active`, status not "stopped", error recorded; rc 75; then BindsTo stopped the scope, no orphans |
| `test_svc_stop_command_timeout` | `stop` hangs 15 s (> the 10 s command limit) | error "timed out"; outcome `forced_completed` after the verified kill; rc 75; no orphans |

### 3.4 Simulated thermal scenarios (production thresholds and interval)

| scenario | test | simulation | expected | result |
|---|---|---|---|---|
| 1 normal | `s01` | 50 °C | starts and ends normally | passed |
| 2 warning | `s02` | 90 °C held | warning recorded (`warn_samples` > 0, `warn` event), no stop | passed |
| 3 below | `s03` | 94 °C held | no intervention; `max_c` 94.0 | passed |
| 4 short | `s04` | 95 °C for 7 s, then 50 | no stop | passed |
| 5 persistent | `s05` | 95 °C held | stop ≥ 10 s after onset, reason "≥ 95 C for …", outcome `orderly_completed`, rc 75, no orphans | passed |
| 6 immediate | `s06` | 100 °C for 2.5 s (one sample window), then 50 | immediate stop, outcome `orderly_completed`, rc 75 | passed |
| 7 sensor lost | `s07` | sensor file removed | stop, exit 11, temperature recorded as null | passed |
| 8 guard killed | `s08` | `systemctl kill --signal=SIGKILL` on **this run's guard service only** | BindsTo stopped the scope; record closed (D2); wrapper rc ≠ 0; foreign process alive | passed (failed before fix D2) |
| 9 cooling wait | runner path `r3` | the runner's preflight waits 75 s (longer than rr1_guard's old 60 s window); production timeouts kept | `rr1_guard.py` starts after the wait (timestamps), sees the scope (`min_mem_available_gib` set), suite rc 0 | passed |
| 9b wrapper cooling wait | runner path `r4` | the wrapper's own preflight waits 70 s after `rr1_guard.py` started | `rr1_guard.py` still sees the scope | passed (failed before fix D5) |
| 10 forced | `s10` | command ignores SIGTERM; 100 °C | 60 s production timeout elapsed, cgroup membership checked, exactly one `force` event naming **this scope**, `systemctl kill` on it, outcome `forced_completed`, `orderly` false, no orphans | passed |

Earlier unit-level coverage of the same thresholds (27 tests, `test_thermal_guard.py`) still passes.

### 3.5 rr1 runner path

The production `suite()` function is extracted with `sed` from `scripts/run_rr1_regression.sh` at test time,
unmodified. It runs in a scratch tree:
- the production wrapper, byte-identical (hash asserted);
- the production `rr1_guard.py`, with its foreign-application list set to a non-existent name. The open browser
  would otherwise, correctly, mark the run contaminated.
- the real guard on the real sensor, in real mode, for a `qwse-rr1-h…` unit;
- harmless stand-ins only for:
  - `t0a_measure.py` (sleep or exit N);
  - `wait_idle.sh`;
  - the preflight's timing (sleep or refuse, then the real preflight);
- a scratch seed.

Not executed: the runner's top level, which hashes the model and starts the real suites.

| test | condition | result |
|---|---|---|
| `r1` | normal | suite rc 0, `scope ended`, `rr1_guard.py` saw the scope, command ran, no orphans |
| `r2` | runner preflight refused | runner exits 3; `rr1_guard.py`, guard and command never started; no orphans |
| `r3` | scenario 9 | see §3.4 |
| `r4` | scenario 9b | see §3.4 |
| `r5` | command exits 7 | logged `end rc=7`; the runner continues (a failing suite does not end it) |
| `r6` | wrapper refuses after `rr1_guard.py` started | runner exits 3 in < 50 s (was 63.7 s), command never ran, no orphans |
| `r7` | wrapper returns 75 (thermal stop, shown in E2E) | runner exits 75 in < 60 s |

**What this shows for the wrapper (owner's §6):**
- it does not start a session without a guard (`test_no_guard_no_scope`, guard-name-taken);
- it does not start one without a valid sensor (`i07a`, preflight refusals);
- it does not continue if the preflight fails (`r2`);
- it propagates the scope's exit code (`s01c`, `r5`);
- it leaves no orphans (every E test, `s01d`);
- it does not ignore a thermal stop (`s05`, `s06`, `s10`, `r7`).

## 4. Exit codes (after this validation)

Guard:

| code | meaning |
|---|---|
| 0 | `scope ended`, or `scope ended before the guard attached` |
| 3 | refused |
| 4 | systemd communication lost |
| 5 | scope missing, foreign or replaced |
| 7 | guard interrupted |
| 10 | thermal stop |
| 11 | sensor-failure stop |

Wrapper:

| code | meaning |
|---|---|
| the command's rc | the guard ended normally (exit 0) and nothing outlived the run |
| 75 | an intervention; or a guard that did not end normally while the command returned 0 (a non-zero command rc is kept); or **anything still active or unknown afterwards** (scope, guard, cgroup) |
| 3 | refused before the scope started |

Runner:

| event | effect |
|---|---|
| refusal, detected by a missing `<run>.scope_exit` | exit 3 |
| wrapper rc 75 | exit 75 |
| any other rc | logged; the runner continues |

## 5. Security and maintenance review

| item | finding |
|---|---|
| recycled PIDs | each PID is compared together with its start time (`/proc/PID/stat` field 22); a PID whose start cannot be read is unknown (D4) |
| identification | by cgroup path from systemd, with the cgroup listing and `/proc/PID/cgroup` as a check; SIGKILL only via `systemctl kill` on the verified unit, and not when membership cannot be verified |
| run id | validated by the guard (`^[A-Za-z0-9][A-Za-z0-9_.-]{0,80}$`) and the unit pattern; an id with `/` or spaces fails at `systemd-run --unit` or at the guard, and nothing starts. The wrapper does not validate it separately, but no unsafe path was found. |
| service permissions | user manager only (`--user`); no root, no system units, no global settings |
| `.thermal.json` | written to `.tmp` and renamed (atomic); one run id is used once (refused if the file exists); events appended and fsynced. A guard killed mid-write can leave `<run>.thermal.tmp` (harmless; not matched by the export's `*.json` pattern). |
| logs | per-run files in the run's output directory; **the frozen export script would publish them** (open point in §2) |
| zombies | the guard waits for every `systemctl` call (`subprocess.run`); the wrapper's guard is a systemd service, which systemd reaps |
| orphan scopes, guard left active | wrapper post-check: it stops the guard after 90 s if needed, stops its own scope if still active, records the cgroup state, exits 75 if anything is left |
| start race | the scope is started only after the guard is armed; without the guard it cannot start (BindsTo); an immediate command is handled (D1) |
| stop race | the scope ending during a stop gives `orderly_completed` (request accepted) or `terminated_request_failed` (request refused), both verified by the kernel's view |
| sudden interruption | SIGTERM/SIGINT/SIGHUP: orderly stop, exit 7; SIGKILL or crash: BindsTo stops the scope, and the wrapper closes the record (D2) |
| dependencies | none added; stdlib Python and systemd only |

## 6. Full Phase 4 suite

`cd phase4 && python -m unittest discover -s tests`: **146 tests, OK, 2 skipped** (806 s, 2026-11-20 evening). The 2 skipped are the real-tensor tests, which run only
with `QWSE_REAL_TESTS=1` and were not enabled.

| tests | count |
|---|---:|
| existing tests | 84 |
| earlier thermal tests (`test_thermal_guard.py`, i16b updated for D2) | 27 |
| new end-to-end tests (`test_thermal_guard_e2e.py`) | 35 |

After the run, no `qwse-tgtest-*`, `qwse-thermal-*` or `qwse-rr1-*` unit was left, and no scratch tree.

## 7. Passive idle observation (level O)

**Observation 1.** 2026-11-20 20:42:34–20:47:34: 5 minutes, a sample every 2.001 s, read directly from
`/sys/class/hwmon/hwmon4/temp1_input` (k10temp `Tctl`, re-identified by name and label):

| samples | invalid | mean | min | max | std dev | distinct values | ≥ 90 °C | CPU use | power |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 150 | 0 | 48.96 °C | 41.75 °C | 65.63 °C | 5.9 °C | 86 | 0 | 2.8 % | mains |

The maximum fell while the one-minute manual reproduction of D1 was running (systemd units, a sleeping command).

**Observation 2.** The real preflight read Tctl at 50.9 °C during the runner-path tests.

No load was generated. The idle state is normal and far below the warning threshold.

## 8. Limits

- **No heavy session was run under the guard**, by design. Its stop path is proven with harmless processes; its
  thresholds are proven with simulated readings. Against the logged rr1 thermal levels (plateau 97–100 °C), the
  guard is expected to stop heavy suites within minutes (PHASE4_THERMAL_SAFETY_AUDIT §5). That expectation was not
  re-measured.
- The runner's top level (model hash, the five suites) was not executed. Its `suite()` function was, verbatim.
- The real sensor's behaviour under load (noise, update rate) was measured only at idle.
- The cgroup check after a run reads the scope's top-level `cgroup.procs` only. Scopes here are flat; nested
  sub-cgroups would be reported by the guard's recursive listing, not by the wrapper's.
- Test-mode overrides that remain: the stale, stop-timeout, appear-timeout and interval limits. They are honoured
  only with `--test-sensor`, never for `qwse-rr1-*` units. **No threshold has an override.**
- `PHASE4_THERMAL_GUARD_SPEC.md` (`d688bbf`) is not edited. Where this report differs (outcome classes,
  `scope_exit` marker, `wrapper.json`, `rr1_guard.py`'s 960 s window, runner refusal by marker), this report
  describes the current code.
