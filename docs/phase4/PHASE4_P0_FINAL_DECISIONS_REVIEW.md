# Phase 4 — P0 final decisions review (2026-11-24). P0 is NOT authorised

**Scope:**
- Phase 4 stays `OPEN — OUTCOME C`.
- This review records the owner's decisions P0-D6 and P0-D7, their integration into the procedure, and the
  consistency checks.
- **No model was loaded, no janas-bench or janas-server was started, no benchmark or real thermal test was run.**

## 1. Decisions P0-D1 to P0-D7

| id | decision |
|---|---|
| P0-D1 | `janas-bench <abs>/model.jns --prompt 4096 --gen 64 --ctx 8192 --rounds 1 --no-npu --cache 6.1` |
| P0-D2 | `~/.local/state/qwse/rr1-runs/<date>_p0-<id>/`, unique per run, 0700 (`sup/`, `work/`, `janas_state/`, `tmp/`, manifest, results) |
| P0-D3 | `RuntimeMaxSec=1200` with the supervisor's 1200-s monotonic limit |
| P0-D4 | `MemoryMax=11G`; events recorded; never raised automatically |
| P0-D5 | owner-approved hash fingerprints (`PHASE4_P0_HASH_SNAPSHOT.md`); no frozen manifest changed |
| **P0-D6** | rr1 swap policy kept: `MemoryMax=11G`, **no `MemorySwapMax`**; RAM and swap use recorded; `MemoryMax` is a RAM limit, not RAM+swap; swap use is diagnostic only |
| **P0-D7** | the 1200 s cover **only the guarded session** (model load, warm-up, measurements, thermal recording, finalising the session's results). Preflight, hash checks, the `model.jns` sha256, directory preparation and the cooling wait (≤ 900 s) are outside. Enforced by both timers; neither can extend the other |

## 2. Decision log

- `docs/phase4/PHASE4_OWNER_DECISION_LOG.md` was **`64acf021…` before the update**, the expected value, so the
  update went ahead.
- P0-D6 and P0-D7 were **appended**. No earlier entry was changed.
- Now sha256 `17cff5370e78cbc66e5baed87fc8d0f458904af9d6b608518fc867e8130c2648`.
- It contains P0-D1…D5 (lines 114–129) and P0-D6…D7 (lines 133–144).

## 3. Procedure

- `docs/phase4/PHASE4_P0_EXECUTION_PROCEDURE.md` was **`8fa4814e…` before the update**, the expected value.
- It is now sha256 `47e648700263a30c7d9c703aaf5979cd8ca1e3d890731ba252b6c33b76035739`.
- **Changes:**
  - an "Update 2" note;
  - the RAM/swap recording (§4);
  - the external-stop cap (§2);
  - §7 rewritten with P0-D6 and P0-D7 as resolved, including the inside/outside table for the 1200 s;
  - §8 labels steps 1–4 and the cooling wait as outside the session, 5–8 as the session, and 9–12 as after it.

## 4. Complete P0 configuration (for a future authorised run)

**Before the session** (outside the 1200 s; no model load):
1. preflight;
2. hashes against the snapshot and the authorisation;
3. `model.jns` sha256 against `da1fc9d1…`;
4. `qwse_private.py newrun p0-<id>` and `p0_layout.py prepare`.

**The session:**

```
bash scripts/rr1_guarded_scope.sh p0-<id> qwse-p0-<id> <run> -p MemoryMax=11G -p RuntimeMaxSec=1200 -- \
  env -u LD_LIBRARY_PATH XDG_CACHE_HOME=<run>/janas_state JANAS_WARM=0 TMPDIR=<run>/tmp \
  python3 -I -B analysis/phase4/p0_preparation/p0_supervisor.py --out <run>/sup --workdir <run>/work \
    --max-seconds 1200 --grace 30 -- \
  ~/janas/bin/x86_64-linux/janas-bench <abs>/model.jns --prompt 4096 --gen 64 --ctx 8192 --rounds 1 --no-npu --cache 6.1
```

**After the session:** the wrapper's exit code, the residual-process check, `p0_layout.py manifest`, and the
diagnostic criteria.

**Thermal protection:** the frozen guard (90 / 95 °C for 10 s / 100 °C, every 2 s), unchanged, through the
unchanged wrapper.

## 5. RAM and swap (P0-D6)

| item | setting / record |
|---|---|
| RAM limit | `MemoryMax=11G` on the scope (11 811 160 064 B), unchanged |
| swap limit | **none set** (`memory.swap.max` = `max`, as in rr1) |
| recorded every 2 s | `ram_current_b` (`memory.current`), `swap_current_b` (`memory.swap.current`) in `thermal.csv` |
| recorded at the end | `supervisor.json` → `memory.ram` {limit, peak, current at end} and `memory.swap` {limit, peak, current at end}, **kept apart**, with the note "memory.max limits RAM only; swap use is diagnostic and changes no parameter" |
| limit events | `memory_limit_event` (OOM kills counted from the scope's `memory.events`) |
| automatic changes | none |

## 6. Timing (P0-D7)

**What is inside the 1200 s:** exactly the guarded scope.

**The two timers:**
- **systemd:** `RuntimeMaxSec=1200`, counted from the scope's activation;
- **the supervisor:** 1200 s on a monotonic clock from its own start inside the scope. Its SIGTERM comes at 1166 s,
  its SIGKILL at the latest at 1196 s.

**The effective end is the earlier of the two. No step restarts or resets either timer:**
- the supervisor fixes its deadline once;
- nothing in the procedure changes the scope's properties.

**An external stop** (guard or systemd) is handled by the supervisor with SIGTERM and then SIGKILL **capped at the
limit**. Given the SIGTERM point (limit − grace − margin), a signal plus the grace period cannot pass the limit; the
cap is a second guard.

**What is outside:** the steps before the scope, including the wrapper's fixed cooling wait of up to 900 s.
- That wait refuses to start the scope if Tctl stays ≥ 90 °C, so it never lets unsafe conditions through.

## 7. Checks

**Documentary checks:**

| # | check | result |
|---|---|---|
| 1 | decision log ↔ procedure | consistent: every P0-D1…D7 value appears identically in both |
| 2 | P0-D6 and P0-D7 present | yes (log lines 133–144; procedure §7) |
| 3 | RAM and swap parameters | `MemoryMax=11G` present in the command; **`MemorySwapMax` appears in no command block** (only in prose, saying it is not set) |
| 4 | the 1200-s session bounded | yes: the §7 table and the §8 step labels |
| 5 | janas command = P0-D1 | yes: the exact argument string appears in §1 and §8 |
| 6 | systemd timer present | `-p RuntimeMaxSec=1200` in the §8 command |
| 7 | supervisor limit present | `--max-seconds 1200 --grace 30` in the §8 command |
| 8 | preparation, cooling and session separated | yes (§7 table; §8 labels) |

**Technical change and synthetic re-verification.** P0-D6 required **recording swap**, which the supervisor did not
yet do. Two changes were made to `p0_supervisor.py`:
- `cgroup_now()` gives two new CSV columns (`ram_current_b`, `swap_current_b`);
- `cgroup_memory()` now also reads `memory.current`, `memory.swap.{max,peak,current}`, which fill the
  `supervisor.json` `memory` block.

The code also gained the **cap on the external-stop SIGKILL** (P0-D7).

**Because the supervisor's code changed, the earlier 26 tests no longer applied to it.** The whole suite was re-run
with 2 new tests and 1 extended test:

| run | code (supervisor / layout / tests) | log | result |
|---|---|---|---|
| run3 (previous) | `08c91319…` / `9522765c…` / `03cbc4a7…` | `e8e369f8…` | 26/26 (history) |
| **run4 (current)** | `aecb9f3a6ac9ef8242a49857ce265479d4ee642f81c8be193529e32680d4ce08` / `9522765cb7a307c5aff4703127535ca63a02141a30d47d78fb04ee000e17d9cc` / `989ffeabb687a81fbf35bcd7483fbee75ecca4bce7f1313128297ce5da6f2256` | `~/.local/state/qwse/p0_preparation_20261124/run4/stdout.log` `a021e4b87d0e46b87d9bbde0d4ec7845f3c99547c5ee959030a73c733d50b8f9` | **28/28 OK** (166.7 s) |

**New and extended tests:**
- `test_25`: RAM and swap columns and the separated `memory` block (synthetic);
- `test_26`: an external stop just before the SIGTERM point stays within the limit (fake clock);
- `test_22` (integration, frozen wrapper and guard in test mode): inside the real scope
  `memory.max` = 11811160064, `memory.swap.max` = `max` (no swap limit), a swap peak recorded, and RAM and swap
  columns filled.

**Other:**
- supervisor load 3.8 % of one core;
- Tctl about 51 °C at the start;
- the two "failed" test scopes were cleared with `systemctl --user reset-failed` on their names.

## 8. Discrepancies

None found between the decision log, the procedure and the tested components. **Two points are recorded, not
conflicts:**
- The cap on the external-stop SIGKILL cannot bind with the current grace and margin values. It is kept as
  defence-in-depth.
- The wrapper's post-run checks and the final manifest happen after the scope has ended.
  - They are bookkeeping on the finished session records and carry no load.
  - The session's own results (supervisor records, CSV, log, janas report) are finalised inside the 1200 s, as P0-D7
    requires.

## 9. Final state

**`READY_FOR_OWNER_REVIEW`**

- Decisions P0-D1…D7 are registered.
- The procedure is consistent.
- All tests were synthetic: no model loaded, no real benchmark, and no threshold or frozen component changed
  (`thermal_guard.py` `c1ba00a7…`, the rr1 scripts, `qwse_private.py` and watcher v2 are unchanged).
- **P0 still needs a separate, explicit owner authorisation.** It should name the run id and the hashes of
  `p0_supervisor.py` and `p0_layout.py` (§7).

## Files created or modified (sha256)

| file | status | sha256 |
|---|---|---|
| `docs/phase4/PHASE4_OWNER_DECISION_LOG.md` | appended | `17cff5370e78cbc66e5baed87fc8d0f458904af9d6b608518fc867e8130c2648` |
| `docs/phase4/PHASE4_P0_EXECUTION_PROCEDURE.md` | updated | `47e648700263a30c7d9c703aaf5979cd8ca1e3d890731ba252b6c33b76035739` |
| `analysis/phase4/p0_preparation/p0_supervisor.py` | updated | `aecb9f3a6ac9ef8242a49857ce265479d4ee642f81c8be193529e32680d4ce08` |
| `analysis/phase4/p0_preparation/test_p0_supervisor.py` | updated | `989ffeabb687a81fbf35bcd7483fbee75ecca4bce7f1313128297ce5da6f2256` |
| `docs/phase4/PHASE4_P0_FINAL_DECISIONS_REVIEW.md` | new | see the reply that delivered it (a file cannot contain its own hash) |
