# Phase 4 — P0 execution procedure (2026-11-24; design, updated with P0-D1 to P0-D5. **P0 is NOT authorised**)

**Update 2 of 2026-11-24 (owner decisions P0-D6 and P0-D7):**
- The previous version of this file was sha256 `8fa4814eab96da847f1f73ec6f086233e0b8f3e22508729f39da029a5a85989e`.
- **P0-D6:** swap policy as in rr1 (`MemoryMax=11G`, no `MemorySwapMax`); RAM and swap use recorded (§4, §7).
- **P0-D7:** the 1200 s cover the guarded session only (§2, §8).

**Update of 2026-11-24 (owner decisions P0-D1 to P0-D5, `PHASE4_OWNER_DECISION_LOG.md`):**
- The previous version of this file was sha256 `ba65408824c05c0bfc7569df5b42085fa653795c1380d50520643cb3b80da814`.
- The `[OWNER]` items below are now **resolved**: §1 P0-D1, §5 P0-D2, §2 P0-D3, §8 P0-D4, §6 P0-D5.
- The approval of these parameters is **not** an authorisation to run P0.

**What P0 is:**
- A **diagnostic** thermal test of **at most 20 minutes**: janas-bench in a short configuration, on the base model's
  local `model.jns`, under the frozen thermal guard.
- No network, no DEV or held-out data.
- **It produces no baseline and authorises nothing else** (C8, T1-a, T1-full, REAP, T3, M1, E0–E9 stay not authorised).
- Phase 4 stays `OPEN — OUTCOME C`.

**Labels:**
- [V] verified (source, file or synthetic test named);
- [D] deduction;
- **[OWNER]** a value or choice the owner must fix before authorising.

**Sources:**
- Janas tree `~/janas` at `71f65eab89f411223baf644ab81dccaa8f84cb5c`, read with `git show` / `git grep` only;
- `scripts/run_rr1_baseline.sh` (the rr1 speed command, lines 75–77);
- `scripts/thermal_guard.py` (frozen);
- `scripts/rr1_guarded_scope.sh`;
- `scripts/qwse_private.py`;
- `PHASE4_P0_READINESS_AUDIT.md`;
- `PHASE4_THERMAL_FEASIBILITY_AUDIT.md` §7.

## 1. The janas-bench command (reconstructed from source; nothing run)

| point | finding | source |
|---|---|---|
| options accepted | `[<model>] --models --mtp/--no-mtp --prompt --gen --ctx --cache --reserve --rounds --settle --no-npu --prompt-on --drafts-on --reply-on --npu-int8 --gpu-profile`; any other option is refused (exit 2) | `src/bench/main.c` lines 236–311 [V] |
| defaults | `--ctx` 4096, `--prompt` 256, `--gen` 64, `--rounds` 3 | lines 229–232 [V] |
| constraint | `prompt + 2·gen + 64 ≤ ctx`, otherwise exit 2 | lines 316–326 [V] |
| model | an **existing file path** is used directly; a missing path with `/` or `.jns` is an error. **Only a catalog name triggers a download.** An absolute path to `model.jns` therefore never downloads | `src/common/model_pick.c` lines 140–165 [V] |
| MTP | a prediction file is taken from the catalog entry, or **beside the model**. The model's folder holds none (`api.json`, the GGUF, `model.jns`, hash files), as in rr1 | `src/bench/main.c` header; folder listing [V] |
| janas-server | **not used**: janas-bench links the engine directly | `src/bench/main.c` (no server reference) [V] |
| report | written to **`janas-bench-YYYYMMDD-HHMMSS.txt` in the current working directory** (relative path), plus stdout. Written progressively (`out()` prints to both); the summary table comes at the end | lines 349–352, 115–131, 646–648 [V] |
| tuning state | measurements **fill the engine's tuning profile in `~/.cache/janas/`** (`XDG_CACHE_HOME` honoured). rr1 therefore set `XDG_CACHE_HOME` to a fresh copy of the read-only seed | `src/bench/main.c` header; `src/chat/tune.c` line 38; `run_rr1_regression.sh` lines 73–75 [V] |
| internal timeouts | **none** in janas-bench (no alarm or timer) | source search [V] |
| termination | janas-bench installs **no SIGTERM handler**: `janas_stop_*` (`src/common/stop.c`) is not used by `src/bench` or `src/llm`, so SIGTERM ends it at once (default action) | `git grep` [V] |
| rr1 speed command | `cd "$OUT" && janas-bench "$M" --prompt 30720 --gen 128 --ctx 32768 --rounds 5 --no-npu --cache 6.1 > speed_30720.txt 2>&1`, with `XDG_CACHE_HOME` = fresh seed copy, `JANAS_WARM=0` | `run_rr1_baseline.sh` 75–77; `run_rr1_regression.sh` 25–33 [V] |

**P0 command, same structure as rr1; only the short-configuration values change:**

```
janas-bench <ABSOLUTE PATH>/models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns \
  --prompt P --gen G --ctx C --rounds R --no-npu --cache 6.1
```

(General form; the approved values follow.)

**Values approved (P0-D1): P = 4096, G = 64, C = 8192, R = 1.**
- The sources do not define a "short configuration". These are the owner's values.
- They satisfy janas-bench's own constraint, 4096 + 2·64 + 64 = 4288 ≤ 8192.
- The flags exist in the CLI at `71f65eab…` (verification test 21).

```
janas-bench <absolute path>/model.jns --prompt 4096 --gen 64 --ctx 8192 --rounds 1 --no-npu --cache 6.1
```

No flag or value may change without a new owner decision.
- **Why R = 1:** the number of configurations measured depends on the engine (thread counts, GPU), so the duration of
  a pass is unknown.
  - T0-a needed 11.7 h for 4 configurations × 5 rounds at 4k–32k (`PHASE4_T0_REPORT.md`).
  - One round gives the best chance of finishing within 20 minutes.
- **If it does not finish,** the supervisor's limit ends it. The thermal record is the main result; the throughput
  table may then be missing.

## 2. Supervisor and 20-minute limit [V by synthetic tests]

**Component:** `analysis/phase4/p0_preparation/p0_supervisor.py` (hash in the verification report).

**Where it runs:** inside the guarded scope. It is the command given to `rr1_guarded_scope.sh`, so the frozen guard
supervises it and everything it starts.

**What it does:**
- **Command:** starts exactly one command (janas-bench) in its own session and process group, with
  `PR_SET_PDEATHSIG(SIGKILL)`.
  - It records the pid, the process group and the start time.
  - It remembers descendants through `/proc` parent links (start-time checked).
- **Limit:** on a monotonic clock, absolute limit 1200 s (it refuses higher values).
  - SIGTERM at `1200 − grace(30) − 4 s`;
  - SIGKILL at the latest at 1200 s.
  - Signals go **only** to the command's group (while the command is still its leader with the recorded start time)
    and to verified descendants. **Never by name; no `pkill` or `killall`.**
- **External stop:** on SIGTERM, SIGHUP or SIGINT to itself (for example the guard stopping the scope), it forwards
  SIGTERM to the command group at once and SIGKILLs after the grace period, **capped at the limit** (P0-D7).
- **Supervisor error:** the `finally` path stops the command.
  - If the supervisor is killed, PDEATHSIG kills the command.
  - In any case the scope's cgroup holds everything, so the guard and systemd stop it as a whole.
- **Records** (private, created exclusively, 0600): `supervisor.json` (events, signals, pids, outcome, exit code,
  artefact hashes), `thermal.csv`, `command.log`.
- **Exit codes:**
  - the command's code if it completed;
  - 124 on the limit;
  - 128 + n on an external signal;
  - 125 on a supervisor error.

**Systemd backstop (approved, P0-D3):** `-p RuntimeMaxSec=1200` on the scope through the wrapper, **together with**
the supervisor's 1200-s monotonic limit. It replaces neither the supervisor nor the guard.
- Systemd then stops the scope at 1200 s from its start, whatever the supervisor does.
- Verified on a harmless `qwse-tgtest-*` scope (verification report, test 16).
- **`TimeoutStopSec` is not set,** so the guard's own stop sequence is unchanged.

**How the stops interact:**

| event | what happens |
|---|---|
| guard stop (≥ 95 °C for 10 s, ≥ 100 °C, sensor fault) | `systemctl --user stop --no-block <scope>`. Systemd sends **SIGTERM to every process in the scope's cgroup** (the supervisor and janas-bench together); janas-bench ends at once (no handler); the supervisor records `external_signal:SIGTERM`. The guard waits up to `STOP_TIMEOUT_S = 60` s for the cgroup to empty, then `systemctl kill --signal=SIGKILL` on its own unit, after a membership check (`thermal_guard.py` `stop()`, lines 450 ff.) |
| the supervisor's limit | SIGTERM, then SIGKILL inside 1200 s; the scope then ends with its last process; the guard records "scope ended" (no intervention) |
| `RuntimeMaxSec=1200` (P0-D3) | systemd stops the scope like a guard stop, but the guard records no intervention |

**The supervisor can only make a termination happen earlier, never later.** It neither changes nor delays the
guard's sequence.

## 3. The stop at 100 °C (frozen code, unchanged) [V by inspection]

**Sequence:**
- **When:** at the first sample ≥ 100 °C (samples every 2 s), `Evaluator.step` returns "stop" and `stop()` is called
  at once.
- **SIGTERM:** systemd delivers it to all processes of the scope. The default `KillMode=control-group` for scopes
  covers children too [D: systemd default; not overridden by the wrapper].
- **Orderly period:** up to 60 s (`STOP_TIMEOUT_S`). Then **SIGKILL** to the unit, only after checking that no
  foreign process appears in the cgroup listing.
- **A process that ignores SIGTERM** survives at most until that SIGKILL: 60 s, or systemd's own stop timeout if
  shorter.
  - **janas-bench has no SIGTERM handler**, so in P0 the stop takes effect at once.
  - Inside the supervisor's tree, the supervisor's 30-s escalation would end such a process earlier.

**Policy:** the spec defines "≥ 100 °C immediate **orderly** stop" (`PHASE4_THERMAL_GUARD_SPEC.md`; log row
2026-11-20). The code does exactly that.

**No incompatibility for P0** [D]. The residual 60-s window matters only for a process that ignores SIGTERM, and
janas-bench does not. **The 60 s and the sequence are left unchanged.**

## 4. 2-s thermal recorder [V by synthetic tests]

**The guard does not expose its sample stream.** Its records are aggregates plus events, and it offers no subscription
interface (readiness audit §5).

**The guard does export its sensor functions as a module API.** The recorder (part of `p0_supervisor.py`) imports
them read-only:
- `discover_sensor` (verified CPU model, k10temp `Tctl`, refusal with `Tdie`);
- `read_celsius` (missing, hung, non-numeric, NaN, out-of-range → `SensorError`);
- `Freshness(STALE_S)` (unchanged for 60 s → "not updating");
- `INTERVAL_S` (2 s).

**This is not a second protection.** The recorder **records only**: it never stops anything and applies no
threshold. The frozen guard stays the only thermal protection.

**CSV columns:** `wall_utc` (ms), `mono_s` (monotonic, relative to the start), `seq`, `status`
(ok | error | stale | missed), `tctl_c`, `detail` (the error text), `cpu_mhz_mean` (`scaling_cur_freq`),
`gpu_edge_c` (amdgpu `edge`, **diagnostic only**, a different sensor), `ram_current_b` and `swap_current_b` (the
scope cgroup's `memory.current` and `memory.swap.current`, P0-D6).
- At the end, `supervisor.json` → `memory` keeps **RAM** (`memory.max` limit, `memory.peak`, value at the end) and
  **swap** (`memory.swap.max`, `memory.swap.peak`, value at the end) apart.
- A `MemoryMax` event goes to `memory_limit_event` (from `memory.events`).
- Errors and missed slots are rows of their own with an **empty value**: never filled in.

**Load:** one sysfs read every 2 s, plus a `/proc` scan about every 1 s for descendant tracking. It measured 4.1 % of
one core on a synthetic run (verification report, test 17).

**Ending:** the recorder lives in the supervisor process, so it cannot outlive it.

## 5. Private directory

**The wrapper requires the run directory to be created by `scripts/qwse_private.py newrun RUN_ID` directly under
`~/.local/state/qwse/rr1-runs/`** (`check_dir(run=True)`).
- The suggested `~/.local/state/qwse/p0/` would therefore be **refused by the unchanged wrapper** for a real run.
- **Approved (P0-D2):** `~/.local/state/qwse/rr1-runs/<date>_p0-<id>/`, unique per run, 0700; the wrapper is not
  changed.
- The structure is created by `analysis/phase4/p0_preparation/p0_layout.py prepare` (verification test 20).

**Layout of one run** (all 0700 or 0600, outside the repository):

| path | content |
|---|---|
| `<run>/` | the guard's `p0-<id>.thermal.json`, `.thermal.events.jsonl`, `.scope_exit`, the wrapper's `p0-<id>.wrapper.json` |
| `<run>/sup/` | `supervisor.json`, `thermal.csv`, `command.log` (janas-bench stdout/stderr) |
| `<run>/work/` | the working directory: janas-bench writes `janas-bench-*.txt` here |
| `<run>/janas_state/janas/` | fresh copy of the seed `~/QWSE_phase4_state/janas-seed-20261118/janas`, verified against `SEED_MANIFEST.sha256`; `XDG_CACHE_HOME=<run>/janas_state` |
| `<run>/tmp/` | `TMPDIR` |
| `<run>/manifest.json` | the final manifest (§8, step 11) |

**Protection of the repository and the user's state:**
- The working directory is private.
- `XDG_CACHE_HOME` keeps janas-bench from writing the user's `~/.cache/janas`.
- The supervisor refuses an output or working directory inside the repository (`qwse_private.check_dir`, verification
  report test 12).

## 6. Hashes

Current values and provenance are in `PHASE4_P0_ARTIFACT_INVENTORY.md`.

**Approved (P0-D5):** the fingerprints in `PHASE4_P0_HASH_SNAPSHOT.md` (not a frozen manifest). **A P0 run checks:**
- the frozen guard hash (`c1ba00a7…`, frozen);
- `janas-server` is not used;
- `model.jns` against `da1fc9d1…`;
- the seed manifest;
- the wrapper, `qwse_private.py` and `janas-bench` against the snapshot;
- `p0_supervisor.py` and `p0_layout.py` against the hashes named in the P0 authorisation.

## 7. Decisions resolved and remaining notes

**Resolved:**
- **P0-D1:** the configuration.
- **P0-D2:** the directory.
- **P0-D3:** `RuntimeMaxSec=1200`.
- **P0-D4:** `MemoryMax=11G`. When it is reached, the kernel's OOM killer acts inside the scope. The supervisor
  records `memory_limit_event` from the scope's `memory.events` (verification test 23) and the session ends. The limit
  is never raised; no user process is touched.
- **P0-D5:** the hash snapshot.

**P0-D6, swap (resolved):**
- The rr1 swap policy is kept: **`MemoryMax=11G`, no `MemorySwapMax`**. The approved command adds no swap limit.
- `MemoryMax` is **a RAM limit, not a RAM+swap limit.** With swap available, the kernel may swap the scope's memory
  before any OOM kill.
- Swap use is recorded (§4) **as a diagnostic datum**. It never changes a parameter automatically.

**P0-D7, the 1200 s (resolved):**

| outside the 1200 s (before the session; no model load) | inside the 1200 s (the guarded session = the scope) |
|---|---|
| step 1 preflight; step 2 hashes; step 3 full `model.jns` sha256; step 4 private directory; the wrapper's guard preflight and **cooling wait, up to 900 s** (fixed in the wrapper; it refuses to start if Tctl stays ≥ 90 °C, so it never lets unsafe conditions pass) | model loading, warm-up, the janas-bench measurements, thermal recording, and finalising the session's own results (`supervisor.json`, `thermal.csv`, `command.log`, janas-bench's report) |

**The two timers protect the same session and cannot extend each other:**
- **systemd** counts `RuntimeMaxSec=1200` from the scope's activation;
- **the supervisor** counts 1200 s on a monotonic clock from its own start inside the scope, a fraction of a second
  later. Its SIGTERM comes at 1166 s and its SIGKILL at the latest at 1196 s, so it acts before systemd's limit.
  - An external stop (guard or systemd) is capped at the same limit (verification test 26).
- **Neither timer can be restarted or reset by any step.** The supervisor fixes its deadline once at start, and
  nothing in the procedure changes the scope's properties.
- **The effective end is the earlier of the two.**

**After the scope ends** (no load):
- the wrapper's post-run checks and the guard's final record;
- the manifest (step 11), which hashes the finished session records.

**Network:** with an absolute path to an existing `.jns`, janas-bench has no download path (§1). No further isolation
is added.

## 8. Procedure (for a future authorised P0 only)

**Every step stops the procedure on failure; nothing is retried automatically.**

**Steps 1–4 and the wrapper's cooling wait are outside the 1200-s session; steps 5–8 are the session; steps 9–12
come after it (P0-D7).**

1. **Preflight** (read-only):
   - no QWSE process, `qwse-*` unit, watcher or tmux;
   - no heavy user job: cargo, rustc, javac, buildslot, compilers;
   - load average below 2;
   - at least 20 GiB free in `/home`;
   - k10temp exposes `Tctl` only;
   - Tctl below 80 °C on 3 readings 5 s apart.
2. **Hashes:**
   - `thermal_guard.py` = `c1ba00a7…` (frozen);
   - the wrapper, `qwse_private.py` and `janas-bench` = `PHASE4_P0_HASH_SNAPSHOT.md` (P0-D5);
   - `p0_supervisor.py` and `p0_layout.py` = the hashes named in the authorisation.
3. **`model.jns`:** `sha256sum -c models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns.sha256` (reads 21
   GB; local only).
   - **This happens before the scope starts, so before janas-bench loads the model.** A mismatch stops the procedure.
4. **Private directory:**
   - `python3 scripts/qwse_private.py newrun p0-<id>`;
   - `python3 -I -B analysis/phase4/p0_preparation/p0_layout.py prepare <run> --seed ~/QWSE_phase4_state/janas-seed-20261118`:
     it creates `sup/`, `work/`, `janas_state/`, `tmp/` (0700) and copies the seed's `janas/`, verified against
     `SEED_MANIFEST.sha256`.
5–8. **Guard, recorder, Janas and limit,** in one command:

```
bash scripts/rr1_guarded_scope.sh p0-<id> qwse-p0-<id> <run> -p MemoryMax=11G -p RuntimeMaxSec=1200 -- \
  env -u LD_LIBRARY_PATH XDG_CACHE_HOME=<run>/janas_state JANAS_WARM=0 TMPDIR=<run>/tmp \
  python3 -I -B analysis/phase4/p0_preparation/p0_supervisor.py --out <run>/sup --workdir <run>/work \
    --max-seconds 1200 --grace 30 -- \
  ~/janas/bin/x86_64-linux/janas-bench <abs>/model.jns --prompt 4096 --gen 64 --ctx 8192 --rounds 1 --no-npu --cache 6.1
```

   - The wrapper runs the guard's preflight (`--wait-cool 900`) and arms the guard. Only then does it start the scope.
   - **The unit name `qwse-p0-<id>` is accepted by the guard's pattern** (`qwse-…scope`). It is neither a test unit
     nor an rr1 unit.
9. **Stop and collection:** the wrapper's exit code:
   - 0 or the command's own code: normal;
   - 75: the guard intervened or the run did not end cleanly;
   - 74: incomplete records;
   - 3: refused before start.
10. **Residual processes:**
    - the scope and the guard unit are inactive;
    - the cgroup is empty (the wrapper verifies this);
    - `supervisor.json` reports `processes_left: []`.
11. **Final manifest** `<run>/manifest.json`, written by `p0_layout.py manifest <run> --command-json <file>` (exclusive,
    0600; verification test 24):
    - the sha256 and size of every record and result file (`janas_state` excluded; it is verified at step 4);
    - the command record (`--command-json`): the exact argv, the input hashes of steps 2–3, the start and end times and
      the wrapper's exit code.
12. **Diagnostic PASS / FAIL** (feasibility audit §7):
    - **promising:** 20 minutes (or completion) with no guard stop, Tctl 99th percentile ≤ 92 °C, and no reading
      ≥ 97 °C;
    - **current conditions confirmed infeasible:** a guard stop within ≤ 5 minutes;
    - **otherwise:** inconclusive.
    - Decode speed, if the table was produced, is compared with 6.2 tok/s for information only.
    - **No result is a baseline.**
