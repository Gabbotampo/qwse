# Phase 4 — Task broker tests (2026-11-21)

- File: `phase4/tests/test_task_broker.py` (6 tests).
- **Harmless processes only:** `echo`, `sleep`, `cat`. Limits are checked on the program units' cgroup files; no OOM
  is provoked.
- Synthetic repository, state and workspace. The client receives the frozen argv because the test uses **a byte copy
  of the frozen `bench_quality.py`** (hash asserted) and calls its `run_sandboxed` unchanged.
- Real user systemd manager, with test-only units, a dummy guard service and a test slice. A foreign `sleep` must
  survive every test, and did.

| # (brief §2.8) | test | result |
|---|---|---|
| 1 authorised request | `test_protocol_limits_hierarchy_cleanup`: `run_sandboxed(w, "echo hello")` | rc 0, output "hello" |
| 2 unauthorised request | raw requests: unknown operation, extra request field | refused ("unknown operation", "unexpected request fields") |
| 3 wrong run id | raw request | refused ("run identity") |
| 4 wrong token | raw request | refused ("run identity") |
| 5 executable outside the snapshot | `bwrap` replaced by `/usr/bin/sh`; unit tests: `/tmp/evil` | refused ("not the frozen") |
| 6 unexpected arguments | an extra argument; one fewer; a changed option; an environment injection | refused |
| 7 custom MemoryMax | `MemoryMax=8G` (live) and `4G` (unit test) | refused |
| 8 custom TasksMax | `TasksMax=4096` (live) and `10000` (unit test) | refused |
| 9 arbitrary unit | `--unit=evil`, `--slice=-.slice`, `-p Delegate=yes` | refused |
| 10 several unauthorised processes | a second program while one runs; a duplicated request id | refused ("another program is running", "duplicate request") |
| 11 individual MemoryMax | every program unit observed while running | `memory.max = 1572864000`, `memory.swap.max = 0` |
| 12 individual TasksMax | same | `pids.max = 256` |
| 13 11 GiB overall cap | `test_slice_limit_and_broker_death` | slice `memory.max = 11811160064`; run scope and program scopes inside it |
| 14 all processes in the controlled hierarchy | program units' cgroups start with the run slice's | shown |
| 15 thermal guard stop | `ThermalThroughOrchestrator`: real orchestrator, real guard, simulated sensor → 100 °C while a broker program sleeps | exit 24; "immediate" in the guard record; program unit inactive; slice empty and removed |
| 16 broker death | SIGKILL of the test's own broker process (found by its cgroup and command line, nothing else touched) | program unit and run scope inactive within seconds |
| — guard death | `test_guard_death_stops_programs`: the dummy guard service stopped | run scope and program unit inactive |
| 17 socket missing | client with a non-existent socket | exit 125 (the harness sees a failed program) |
| 18 client interrupted | `run_sandboxed(w, "sleep 30", timeout=2)`: the harness kills the client | frozen `-9` timeout result; broker logs `client_gone` and stops the unit |
| 19 child left after the program | `(sleep 100 &); echo started` | program returns; unit stopped by the broker; no unit left |
| 20 no foreign process terminated | sentinel in every test | alive |

**Also shown:**
- a program trying to write into the synthetic repository fails: the program sandbox hides it, and the repository is
  unchanged;
- the socket is removed when the broker exits;
- no `qwse-prog-*` unit, test scope or slice is left after the tests;
- unit test `test_frozen_argv_matches_the_harness_source`: the broker's frozen argv matches the tokens in the frozen
  source.

**Found while testing:** a bug in the test driver (str sent instead of bytes), fixed. No broker defect.
