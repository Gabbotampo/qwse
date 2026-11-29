# Phase 4 — P0 readiness audit (2026-11-24; read-only preflight)

**What this is:**
- **P0 is not authorised by this audit**, and nothing was run.
- Phase 4 stays `OPEN — OUTCOME C`.
- Only files were read and hashed, plus light process, unit, disk and sensor checks.
- No benchmark, inference, test, load, weight read, download, script or system change, tmux session or watcher.
- The 21 GB `model.jns` was **not** opened or hashed.

**Status words:** `PASS`, `FAIL`, `NO_REFERENCE_HASH` (not equivalent to PASS), `INCONCLUSIVE`, `NOT_CHECKED`.

**About new hashes:** hashes computed here are observations, **not official references**. Registering any of them
needs a separate owner decision.

## 1. rr1 scripts

| file | sha256 (now) | size, permissions, mtime |
|---|---|---|
| `scripts/rr1_guarded_scope.sh` | `2515c103f8d0b4e3972aa2aeb2513746a87f865b96c3ea06c0f00e0144f98008` | 9 061 B, `-rw-r--r--` (not executable; it is invoked through bash by its callers), 2026-11-20 22:42:35 |
| `scripts/run_rr1_regression.sh` | `eab00e6b2b0e172e36f9de29b83706fdcd86d38c3a86c3bb442c7b1178672504` | 8 640 B, `-rwxr-xr-x`, 2026-11-20 22:39:27 |

## 2. Reference hashes of the rr1 scripts

**Official references:** none.
- Neither file appears in any `FROZEN_*.sha256`, in `phase4/tests/_test_registry.py`, or in any frozen document.
- The only document that names these hashes is `PHASE4_THERMAL_FEASIBILITY_AUDIT.md` §5, which recorded them as
  observations ("not pinned").
- **Status: `NO_REFERENCE_HASH` for both.**

**Secondary evidence, not an official reference:**
- The local clone of the published repository `~/Progetti/qwse-public` (HEAD `bb76eca`, clean) holds both files.
- They are **byte-identical** to the working copies, last changed in its commit `ba3d4ee` (2026-11-20 22:57, "Phase
  4: private run records for rr1 sessions").
- So the files are unchanged since that publication. That is version-control evidence, not a frozen pin.

**Content compared with the documented procedure** (`PHASE4_THERMAL_GUARD_SPEC.md`):

- **`rr1_guarded_scope.sh` matches the specified path.**
  1. a private OUT_DIR check (`qwse_private.py check --run`, under `~/.local/state/qwse/rr1-runs/`);
  2. `thermal_guard.py preflight --wait-cool 900`;
  3. a refusal if the guard or scope units are already active, or if the run id was already used;
  4. the guard started as the user service `qwse-thermal-RUN_ID`, and the scope started only after the guard reports
     `waiting_for_scope`;
  5. the scope `UNIT` with `Description "qwse run RUN_ID"` and `BindsTo=` / `After=` on the guard;
  6. post-run checks (scope, guard, cgroup) and `RUN_ID.wrapper.json`;
  7. exit codes 3 / 74 / 75 as documented.
  - **Test-sensor mode is accepted only for `qwse-tgtest-*` units.**
- **`run_rr1_regression.sh` is the runner of the five rr1 regression suites.**
  - Every suite goes through `rr1_guarded_scope.sh` (lines 92–102).
  - It checks the model and the frozen suites first (lines 37–41).
  - **It is not a P0 runner:** it would start the five DEV suites.
  - Its header (line 13) still carries the run order copied from `run_rr1_baseline.sh`. That is a comment, not
    behaviour.

## 3. Thermal guard [V]

| check | result | status |
|---|---|---|
| `scripts/thermal_guard.py` sha256 | `c1ba00a7b1d6785dad3b90d790fcd2c0f43b6e4a37d115ee1c277f39f5b7c6fc` = FROZEN_test-safety-v2 and v3; = the published copy | **PASS** |
| guard test modules | `phase4/tests/test_thermal_guard.py` `0e579c27…`, `test_thermal_guard_e2e.py` `c468dc2c…`, both = FROZEN_test-safety-v3 | **PASS** |
| `scripts/qwse_private.py` (imported by the guard) | `a727d388…`; **not in any FROZEN manifest**; equal to the value pinned in the watcher v2 code (`PIN_CODE`) | **NO_REFERENCE_HASH** (frozen) |
| thresholds in the code | `WARN_C = 90.0`, `PERSIST_C = 95.0`, `PERSIST_S = 10.0`, `IMMEDIATE_C = 100.0`, `INTERVAL_S = 2.0`, `STALE_S = 60.0` (lines 43–52) = the expected values | **PASS** |
| sensor validation | `discover_sensor`: verified CPU model, k10temp `Tctl`, refusal if `Tdie` exists. `read_celsius`: unreadable, hung (2 s alarm), non-numeric, NaN and out-of-range readings raise. `Freshness`: 60 s unchanged raises | **PASS** (code inspection) |
| stop behaviour | `Evaluator`: ≥ 100 °C → stop at the first sample; ≥ 95 °C for ≥ 10 s → stop; ≥ 90 °C → warning (events at most every 60 s). A sensor failure or interruption also stops (lines 405–422). **Both stops use the same orderly procedure** `stop()`: `systemctl stop` of its own unit, then SIGKILL to that unit only after `STOP_TIMEOUT_S = 60` s and a cgroup check (lines 450 ff.) | **PASS** (code inspection; "immediate" means the stop starts at once, not a SIGKILL) |
| user processes protected | `ownership_problem` requires the unit id, `Description "qwse run RUN_ID"`, `BindsTo` on this guard, and a cgroup under this user's manager; the guard never acts on processes by name (docstring) | **PASS** (code inspection) |
| end-to-end evidence | E2E validation of 2026-11-20 at level E with harmless commands; **never on a real heavy workload** | **INCONCLUSIVE** for real workloads |

## 4. Watcher v2 [V]

| check | result | status |
|---|---|---|
| `analysis/phase5/pre/p5_thermal_watcher.py` | `74f1023732904d7204a9105c6d6295e4702104dbf316c1b64cfae5d6615331ce` = the value registered in `PHASE5_TECHNICAL_AUDIT_AND_ROADMAP.md` (§A2, §F2) and in its run record `code_sha256.txt` | **PASS** |
| `test_p5_thermal_watcher.py` | `271568f3c4f315b8518f9cf5518a04597a6075eb91c8216af99ab9248f0d1a6a` = the same records | **PASS** |
| recorded test result | `~/.local/state/qwse/phase5-pre/watcher_v2_20261123/stdout.log` `0ee7573b9c9370915225361a5bc62e94bc1f4f74f72e82430f5d6495b111cd3d`: "Ran 21 tests in 13.001s / OK" (2026-11-23 16:18, after the last code edit at 16:17) | **PASS** (not re-run) |
| orphans, invalid or stale sensors, own-process identification, user-process protection, reboot, corrupt state, watcher loss | covered by the recorded tests 06–14 and 17–18: PDEATHSIG; stop of its own process group and verified descendants only; boot id; validated state; lock | **PASS** (recorded evidence) |
| relevance to P0 | **the watcher is not part of the P0 path.** Its phases are fixed to the three P5-PRE activities; P0 would run through `rr1_guarded_scope.sh` + `thermal_guard.py` | — |

The watcher was not started and no state was created.

## 5. P0 prerequisites (from `PHASE4_THERMAL_FEASIBILITY_AUDIT.md` §7)

| prerequisite | finding | status |
|---|---|---|
| benchmark: janas-bench | `~/janas/bin/x86_64-linux/janas-bench`, 5 879 496 B, sha256 `69b0e3b642ff9b869a78f32f18208774ab426f22beacafb2bbd6a60e6d5b3a63`; Janas tree at commit `71f65eab…` (= the rr1 records), clean | present; **NO_REFERENCE_HASH** for the binary (rr1 records hold only the `janas-server` hash, which matches: `a167001e…`) |
| short configuration | §7 gives an **example**, not a fixed command ("for example a 4 096-token prompt and 64 generated tokens, repeated in rounds"); no rounds count, cache, Janas state (seed copy, `XDG_CACHE_HOME`) or flags fixed | **INCONCLUSIVE**: the exact command line must be fixed in the P0 authorisation |
| base model, local `model.jns` | `models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns`, 21 167 374 336 B, mtime 2026-11-14; reference hash in `model.jns.sha256` and in the rr1 records: `da1fc9d1ed25d92f3fea93a44d35c76a2b6ad0d251fc72bc64c8f86f8c48d37d` | **present**. Integrity **NOT_CHECKED** (hashing it reads the whole 21 GB file; to be done at P0 start, as the rr1 runner does) |
| at most 20 minutes | the guard has **no duration limit**; the wrapper accepts systemd properties (`-p`), e.g. a run-time limit on the scope, but none is specified | **INCONCLUSIVE**: the cap mechanism must be specified |
| no network | janas-bench on a local file; nothing in §7 needs the network. Not enforced by the wrapper | as specified; enforcement **NOT_CHECKED** |
| no DEV or held-out data | janas-bench uses a synthetic prompt (`--prompt N`); no suite file involved | as specified |
| frozen thermal guard mandatory | through `rr1_guarded_scope.sh`, the only sanctioned launch path (spec §1) | **PASS** (path exists, intact) |
| stop conditions | guard thresholds (§3) and the rr1 memory guard; plus the 20-minute cap (above) | partly specified (cap open) |
| destination of logs and results | the wrapper requires a private OUT_DIR created by `qwse_private.py newrun` under `~/.local/state/qwse/rr1-runs/` (exists). **janas-bench writes its report into the working directory** (`PHASE4_T0_REPORT.md` §4 item 5), so the working directory must be set to the private run directory, not the repository | **INCONCLUSIVE**: the working directory is not specified |
| partial results kept | the guard writes `RUN_ID.thermal.json` (aggregates: samples, max, warning count, first warning, intervention) and `RUN_ID.thermal.events.jsonl` (warnings at most every 60 s, interventions), 0600, never overwritten. **The guard does not store the 2-s Tctl series** that §7's data list asks for; janas-bench reports only at the end of a configuration | **INCONCLUSIVE**: the 2-s temperature/frequency series needs a defined passive logger |

## 6. Machine state (2026-11-24 14:32 CET, light checks)

| check | result |
|---|---|
| uptime / kernel | 9 min after the owner's reboot; kernel `7.3.5-arch1-1` (a new kernel since the rr1 runs) |
| QWSE processes, watcher, guard, Janas | none (`pgrep` empty) |
| tmux | no server |
| `qwse-*` user units | none |
| heavy jobs (cargo, rustc, javac, buildslot) | none at check time |
| load average | 0.72 / 0.60 / 0.34 |
| free space for results (`/home`, including `~/.local/state/qwse/rr1-runs`) | 77 GiB |
| sensors | k10temp exposes only `Tctl` (no `Tdie`); Tctl 55.0 °C at the check |
| Tctl through the frozen mechanism | the sysfs path the guard's `discover_sensor` uses is present and readable. The guard itself was **not run** (its preflight is part of a run) |

## 7. Anomalies and discrepancies

1. **No official reference hashes** for `rr1_guarded_scope.sh`, `run_rr1_regression.sh`, `qwse_private.py` (frozen)
   and the `janas-bench` binary. The published repository is byte-identical for the two scripts, but that is not a
   pin.
2. **§7 of the feasibility audit is not yet an executable specification.** Still open:
   - the exact janas-bench command;
   - the Janas state;
   - the 20-minute cap mechanism;
   - the working directory (janas-bench writes reports to the current directory);
   - the logger for the 2-s Tctl and frequency series.
3. **The guard's "immediate stop" is an immediate orderly stop.** SIGKILL comes only after 60 s. This is consistent
   with the spec but should be read that way.
4. **Kernel changed** (7.3.5) since every historical thermal sample, and since the guard's E2E validation. Sensor
   discovery checks labels, not the kernel version, and still finds `Tctl` only.
5. The guard has **never** run against a real heavy workload; its E2E evidence is from harmless commands.
6. `rr1_guarded_scope.sh` is not executable (mode 644). Its callers invoke it through bash, so this is not a defect
   of the documented path; noted only.

## 8. Summary

| component | status |
|---|---|
| `rr1_guarded_scope.sh` integrity | **NO_REFERENCE_HASH** (byte-identical to published `ba3d4ee`) |
| `run_rr1_regression.sh` integrity | **NO_REFERENCE_HASH** (byte-identical to published `ba3d4ee`); not a P0 runner |
| `thermal_guard.py` hash | **PASS** |
| guard tests (frozen) | **PASS** |
| guard thresholds | **PASS** |
| guard sensor validation | **PASS** (code) |
| guard stop behaviour | **PASS** (code); real heavy workload **INCONCLUSIVE** |
| guard user-process protection | **PASS** (code) |
| `qwse_private.py` (frozen reference) | **NO_REFERENCE_HASH** |
| watcher v2 code and tests | **PASS** (not part of P0) |
| watcher v2 recorded tests | **PASS** (21/21, not re-run) |
| janas-bench binary | **NO_REFERENCE_HASH** |
| `model.jns` presence | **PASS** |
| `model.jns` integrity | **NOT_CHECKED** (by design) |
| P0 exact command and configuration | **INCONCLUSIVE** |
| P0 20-minute cap | **INCONCLUSIVE** |
| P0 log and working directory | **INCONCLUSIVE** |
| P0 2-s data series | **INCONCLUSIVE** |
| machine state (idle, no QWSE, sensor available) | **PASS** at 14:32 CET |

## 9. Recommendation [D]

**The core safety chain is intact:** the frozen thermal guard, its frozen tests, the sanctioned wrapper path and the
machine state.

**P0 is not yet technically ready to authorise as written.** Before an authorisation, the owner should decide:
1. **the exact P0 command line:**
   - the janas-bench arguments and rounds;
   - Janas flags and state (for example a fresh seed copy as in rr1);
   - run id and unit name (`qwse-…`);
2. **the 20-minute cap mechanism**, for example a systemd run-time limit passed through the wrapper's `-p`, to be
   checked synthetically first;
3. **the working directory**, set to the private run directory;
4. **a passive 2-s logger** for Tctl, frequency and GPU edge, outside the scope or inside it, as a read-only
   sensor reader;
5. **whether to register reference hashes** for `rr1_guarded_scope.sh`, `run_rr1_regression.sh`, `qwse_private.py`
   and `janas-bench` (separate decision; the published copies can serve as the source);
6. **verifying `model.jns` against `da1fc9d1…` at P0 start**, as the rr1 runner does.

Once these are fixed, a short synthetic check of points 2–4 with harmless commands would complete readiness. **Then
P0 itself would still need its explicit authorisation.**

## Annex — files consulted (read-only)

**Code:**
- `scripts/rr1_guarded_scope.sh`, `scripts/run_rr1_regression.sh`, `scripts/thermal_guard.py`,
  `scripts/qwse_private.py`, `scripts/export_public.py` (destination only);
- `analysis/phase5/pre/p5_thermal_watcher.py`, `analysis/phase5/pre/test_p5_thermal_watcher.py`;
- `phase4/tests/test_thermal_guard.py`, `phase4/tests/test_thermal_guard_e2e.py` (hashes only).

**Manifests:** `FROZEN_test-safety-v2.sha256`, `FROZEN_test-safety-v3.sha256`, the other `FROZEN_*.sha256` (search).

**Documents:**
- `docs/phase4/PHASE4_THERMAL_FEASIBILITY_AUDIT.md`, `PHASE4_THERMAL_GUARD_SPEC.md`,
  `PHASE4_THERMAL_GUARD_E2E_VALIDATION.md`, `PHASE4_THERMAL_GUARD_TESTS.md`;
- `PHASE4_RR1_BASELINE_ADOPTION_ADDENDUM_1.md`, `PHASE4_T0_REPORT.md` (§4);
- `docs/phase5/research/PHASE5_TECHNICAL_AUDIT_AND_ROADMAP.md`.

**Records:**
- `~/.local/state/qwse/phase5-pre/watcher_v2_20261123/{stdout.log, code_sha256.txt}`;
- `results/rr1_q36_35b/speed_30720.env.txt`, `humaneval_dev.env.txt`;
- `models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns.sha256`, and `model.jns` (stat only).

**Other:**
- `~/Progetti/qwse-public` (published clone: hashes and `git log` of two files);
- `~/janas` (binary hashes, `git rev-parse`, `git status`);
- system: `pgrep`, `systemctl --user list-units`, `df`, `uptime`, `/sys/class/hwmon`.
