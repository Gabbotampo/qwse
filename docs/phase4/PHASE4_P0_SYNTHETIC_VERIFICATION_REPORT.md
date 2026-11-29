# Phase 4 — P0 synthetic verification report (2026-11-24). P0 is NOT authorised

**What was run:**
- Only synthetic executables (`python -c` sleepers, children, a signal-ignoring child), simulated sensors
  (millidegree files read by the **frozen** guard's own `read_celsius`), temporary private directories and a fake
  monotonic clock.
- **No janas-bench, no janas-server, no model, no network, no load.**
- Every run was at `nice -n 19 ionice -c3`, with Tctl 42–70 °C and no heavy user job.

**Two kinds of evidence, kept apart:**
- **S (synthetic):** the P0 supervisor alone, with mocks and fakes where needed. This says nothing about the real
  thermal guard.
- **I (integration, test mode):**
  - the **real, unchanged** `rr1_guarded_scope.sh` and the frozen `thermal_guard.py`, in their own built-in
    test-sensor mode;
  - `qwse-tgtest-*` transient user units only, accepted for test mode by the code;
  - harmless commands, like the guard's E2E validation of 2026-11-20.
  - This shows the frozen code's real stop path with a simulated sensor. It does **not** show the guard on the real
    sensor or under a real heavy workload.

## 1. Files

| file | sha256 (verified run) |
|---|---|
| `analysis/phase4/p0_preparation/p0_supervisor.py` | `852b9e9da07088883702ce0928238dc0024314e06ba257f5376a229a7767acd4` |
| `analysis/phase4/p0_preparation/test_p0_supervisor.py` | `b80085ef3ce67f90b1dcc55f0b0037cab2bdad038d02fc0e77a5f81156fe4fa3` |

**Run records** (private, `~/.local/state/qwse/p0_preparation_20261124/`):

| run | code | log sha256 | result |
|---|---|---|---|
| run1 (superseded) | supervisor `1ffc86f4…`, tests `d5d6a838…` | `stdout.log` `c76457b6016941691b81ac2b76b94d31e3dee2c44fc98d7962223b29e2a205fb` | 20/21 |
| **run2 (the verified run)** | the hashes of the table above (`code_sha256.txt` `849e1331…`) | `stdout.log` `214fbfd96127ccb4cb013df8f06cede0f2f656fc1b021a2bd1f5a03a3d8dfbd1` | **21/21 OK** (137.5 s) |

**History, kept:**
- **An earlier unit-only run** found test 10 failing. The cause was a defect in the test's own clock stall, not in the
  supervisor; the test was fixed.
- **run1 found test 11 failing on one assertion.** The guard part passed: wrapper exit 75, intervention at ≥ 100 °C,
  stop `orderly_completed`, the supervisor's outcome `external_signal:SIGTERM`, no process left. Only the expectation
  failed: the recorder's CSV did not contain the 101 °C reading. Both the guard and the recorder sample every 2 s, so
  the guard can stop the scope before the recorder's next sample. That is a race in the test's expectation.
  - **Fix:** the test now checks the guard's `max_c` = 101.0, and that the recorder sampled.
- **run1 measured the supervisor at 10.0 % of one core,** at the 10 % limit. The descendant scan was reduced from
  every 0.25 s to every 1 s (`SCAN_EVERY = 4`). run2 measured **4.1 %**.

## 2. Results (run2)

| # | requirement | test | kind | result |
|---|---|---|---|---|
| 1 | synthetic process starts and completes | `test_01` | S | ok |
| 2 | timeout at 20 **simulated** minutes, never beyond 1200 s | `test_02` (fake clock) | S | ok: SIGTERM at ≥ 1166 s, end ≤ 1200 s |
| 3 | orderly stop at the timeout | `test_03` (the command handles SIGTERM and exits 7) | S | ok, no SIGKILL needed |
| 3b | a command ignoring SIGTERM is killed by the limit | `test_03b` | S | ok: SIGKILL ≤ 1200 s (+ one poll) |
| 4 | child processes terminated | `test_04` (same-group child, setsid grandchild, SIGTERM-ignoring child) | S | ok; the setsid grandchild is reached through verified descent |
| 4b | a descendant outliving the command is stopped | `test_04b` | S | ok |
| 5 | a foreign process is protected | `test_05`; `tearDown` of **every** test checks a foreign process is alive | S | ok in all 21 |
| 6 | supervisor error stops the command | `test_06` (injected fault) | S | ok, exit 125, nothing left |
| 6b | supervisor killed (SIGKILL), the command dies with it | `test_06b` | S | ok (PDEATHSIG) |
| 6c | external SIGTERM forwarded | `test_06c` | S | ok, exit 143, outcome `external_signal:SIGTERM` |
| 7 | non-numeric sensor | `test_07`, `test_07b` (0, 130 °C, NaN) | S, with the frozen `read_celsius` | ok: `error` rows with empty values; the recorder stops nothing |
| 8 | stuck sensor | `test_08` | S, with the frozen `Freshness(60 s)` | ok: `stale` from ≥ 60 s |
| 9 | samples every 2 simulated seconds | `test_09` | S | ok: gaps 2.0 s (2.25 s when the 0.25-s poll falls late) |
| 10 | missing samples | `test_10` (a 7-s loop stall) | S | ok: `missed` rows, never filled in |
| 11 | threshold stop **governed by the frozen guard** | `test_11` | **I** | ok: 101 °C on the test sensor; wrapper exit 75; intervention "≥ 100 C"; stop orderly; supervisor `external_signal:SIGTERM`; no process left; scope and guard units inactive |
| 12 | reports stay out of the repository | `test_12` | S | ok: a `janas-bench-*.txt` written to the cwd lands in the private workdir; an output directory inside the repository is refused |
| 13 | no files outside the test directory | `test_13` (repository mtime scan) | S | ok |
| 14 | processes cleaned after every scenario | `tearDown` of every test: no descendant of the test process left | S | ok in all 21 |
| 15 | the limit cannot be raised above 20 min; grace + margin below the limit | `test_15` | S | ok |
| 16 | systemd `RuntimeMaxSec` on the scope as a backstop | `test_16` | **I** | ok: the scope stopped at its limit, ≥ 8 s and < 60 s (command `sleep 240`); the guard was attached and recorded **no intervention** |
| 17 | the supervisor's load | `test_17` (real 6.6-s run, `/proc` CPU ticks) | S | ok: **4.1 % of one core** |

**Side effects of the integration tests:**
- transient user units `qwse-thermal-p0syn*`, `qwse-tgtest-p0syn*`, `qwse-thermal-p0rt*`, `qwse-tgtest-p0rt*`, all
  inactive after the runs;
- the `RuntimeMaxSec` test leaves its scope in the "failed" state (timeout). Those entries of my own test units were
  cleared with `systemctl --user reset-failed <unit>` (two units, one per run).
- No system setting was changed.

## 3. What these tests do not show

- **The guard with the real k10temp sensor.** Its preflight on the real sensor was not run here. The readiness audit
  confirmed the sensor and the frozen hash.
- **The guard under a real heavy workload.** This has never been done.
- **janas-bench's real duration, memory and exit behaviour.** The command was reconstructed from source; nothing was
  run.
- **That the configuration values (P, G, C, R) fit in 20 minutes.**

## 4. Overall status

**`PARTIALLY_READY`**

**Verified synthetically:**
- the supervisor: limit, process isolation and cleanup;
- the recorder, using the frozen sensor functions;
- the private-directory separation;
- the frozen guard's stop path in its own test mode;
- the systemd backstop.

**Owner decisions still needed before an authorisation** (procedure §7):
1. the short-configuration values;
2. the run directory under `rr1-runs` (the wrapper requires it);
3. `RuntimeMaxSec=1200` as a backstop, yes or no;
4. memory protection (`MemoryMax=11G` proposed);
5. the reference hashes.

**No technical block** that would require changing a frozen component was found. The 100 °C stop is the spec's
"immediate orderly stop", and janas-bench has no SIGTERM handler (procedure §3).
