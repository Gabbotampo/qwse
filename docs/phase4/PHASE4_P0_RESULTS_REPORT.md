# Phase 4 — P0 results: controlled thermal test (2026-11-24)

**Authorisation and scope:**
- **Authorised by the owner** for a single run on 2026-11-24. The owner approved option B (P0-D8), the listed
  hashes, `MemoryMax=11G`, no `MemorySwapMax`, the 1200-s limit and the unchanged thermal guard.
- **Only P0 was authorised.** It authorises no C8, T1-a, merge, variant or later benchmark. Phase 4 stays
  `OPEN — OUTCOME C`.
- **The result is diagnostic, not a baseline.**

**Labels:** [V] read from the run records named here; [D] deduction.

## 1. Outcome

**The thermal guard stopped the session 80 s after it started:** Tctl 102.0 °C ≥ 100 °C, the immediate orderly
stop, during janas-bench's **warm-up**, before any measurement.

**By the pre-registered criteria** (procedure §8 step 12, feasibility audit §7), this is **"current conditions
confirmed infeasible"**: a guard stop within ≤ 5 minutes [V].

## 2. Run identity [V]

| item | value |
|---|---|
| run id (format P0-D8, generated at execution time) | `p0-20261124_155330` |
| private directory | `~/.local/state/qwse/rr1-runs/2026-11-24_p0-20261124_155330/` (0700) |
| unit | `qwse-p0-20261124_155330.scope`, guard `qwse-thermal-p0-20261124_155330.service` |
| command | `janas-bench <abs>/model.jns --prompt 4096 --gen 64 --ctx 8192 --rounds 1 --no-npu --cache 6.1` (P0-D1), in the wrapper with `-p MemoryMax=11G -p RuntimeMaxSec=1200`, under the supervisor (`--max-seconds 1200 --grace 30`), with `XDG_CACHE_HOME=<run>/janas_state`, `JANAS_WARM=0`, `TMPDIR=<run>/tmp`, cwd `<run>/work` |

**Hashes verified before the run, all equal to the approved values:**
- `p0_supervisor.py` `aecb9f3a…`; `p0_layout.py` `9522765c…`;
- `thermal_guard.py` `c1ba00a7…` (FROZEN v3 OK);
- `rr1_guarded_scope.sh` `2515c103…`; `qwse_private.py` `a727d388…`;
- `janas-bench` `69b0e3b6…`; Janas commit `71f65eab…`.

**`model.jns`:** `sha256sum -c` **OK** against `da1fc9d1…` (15:53, 20 s), before the session.

**Seed copy:** 14 files verified.

## 3. Preflight (2026-11-24 15:52) [V]

- No QWSE process, `qwse-*` unit, watcher or tmux; no heavy job.
- Load 0.85; 77 GiB free; swap used 0 B.
- k10temp `Tctl` only.
- Tctl readings 52.3 / 44.5 / 37.4 °C, 5 s apart (all < 80 °C).
- The guard's own preflight: "thermal preflight OK: Tctl 57.1 C".
- Guard armed at 15:53:44.

## 4. Thermal profile (2-s recorder, k10temp Tctl, 41 samples, 0 sensor errors, 0 missed) [V]

| | value |
|---|---|
| first sample | 56.1 °C |
| first ≥ 80 °C | 42 s |
| first ≥ 90 °C | 68 s; the guard's first warning event at 15:54:52, 93.5 °C |
| first ≥ 95 °C | 74 s (not held for 10 s: 97.5 → 95.6 → 93.5) |
| first ≥ 100 °C | 80 s (recorder 101.6 °C; guard sample 102.0 °C at 15:55:04) → **immediate stop** |
| mean / median over the 80 s | 79.2 / 77.4 °C |
| CPU frequency (mean of cores) | 1 691 – 4 012 MHz |
| GPU edge (diagnostic, a different sensor) | max 69 °C |

## 5. Stop and cleanup [V]

**Guard** (`p0-20261124_155330.thermal.json`):
- intervention "Tctl 102.0 C >= 100 C: immediate stop";
- stop outcome **`orderly_completed`**: stop request accepted, **no SIGKILL needed**, `remaining_pids: []`;
- guard exit 10.

**Wrapper** (`p0-20261124_155330.wrapper.json`):
- command rc 143 (SIGTERM);
- **wrapper exit 75** (guard intervened);
- scope and guard inactive afterwards, cgroup absent;
- `records_ok: true`.

**Supervisor** (`sup/supervisor.json`):
- outcome `external_signal:SIGTERM`, janas-bench exit −15;
- elapsed 80.2 s;
- `processes_left: []`.
- It sent no signal itself: systemd's SIGTERM reached janas-bench directly and ended it at once.

**After the run:**
- no `qwse-*` unit and no janas or supervisor process remain;
- no file was written in the repository during the run, and none in the user's `~/.cache/janas`.

## 6. Memory (P0-D6: RAM limit and swap kept apart) [V]

| | RAM | swap |
|---|---|---|
| limit | `memory.max` = 11 811 160 064 B (11 GiB) | `memory.swap.max` = `max` (no limit set, as in rr1) |
| peak | `memory.peak` = 8 709 083 136 B (8.11 GiB) | `memory.swap.peak` = 0 |
| `MemoryMax` event | none | — |

## 7. janas-bench [V]

**Reached:** the model opened (context 8192, expert cache 6.1 GiB, up to 16 threads, AVX2, GPU active), and
"warming up the expert cache...".

**Stopped there:** no configuration was measured, so no prefill or decode speed is available.
- `sup/command.log` holds janas-bench's output.
- The report file `work/janas-bench-20261124-155344.txt` is **0 bytes**: the output buffered for it was lost when
  SIGTERM ended the process.

**Message seen:** "radv/amdgpu: Not enough memory for command submission". The same message was noted at the start of
every janas-bench run in T0-a (`PHASE4_T0_REPORT.md` §4 item 4); not new.

## 8. Anomaly found (prototype; it did not affect this result)

**`p0_layout.py` left `janas_state/janas` at mode 0500:**
- `shutil.copytree` copied the seed directory's own read-only mode;
- the chmod loop fixed the files (0600) but not that directory.
- The rr1 runner does `chmod -R u+w` after its copy.

**Effect in this run:** Janas rewrote an existing file (`gpu_selfcheck`, which was allowed), and no new file was
needed before the stop.

**Risk for a longer run:** Janas could not have created new state files, for example a tuning profile for this model.

**Correction:** not made. It needs the owner's decision; P0 is over and nothing is re-run.

## 9. Reading [D]

- **This is the first measurement at 2-s resolution** of the hottest Janas profile under the guard. It was taken after
  the owner's cleaning, the reboot and the new kernel 7.3.5.
- **From a cool start (37–57 °C), Tctl reached the immediate-stop level in about 80 s.** That was during the warm-up
  alone, before any measurement load.
- **It confirms the feasibility audit's conclusion:** under the current operating conditions, no heavy DEV suite (the
  shortest about 30 min, reason-dev about 19 h, with no resume) can complete under the frozen guard.
- **The cleaning and reboot did not change this.** Their effect cannot be separated anyway, because the pre-cleaning
  state is undocumented.
- **Frequencies reached up to 4.0 GHz.** This is consistent with temperature-limited boosting: the firmware runs the
  CPU up to its thermal limit (feasibility audit §3, §6). It is not proven.

## 10. Records (private directory; `manifest.json` lists every file with its sha256)

| file | sha256 |
|---|---|
| `manifest.json` | `0505426e583c21dbb4c95fc8eac5c76c977fcf808f17d7f0cfad5931897e3e6c` |
| `command.json` | `07e71538133148e2c546bded74d38a35bb2623ed163684e8330561e52ef9b971` |
| `p0-20261124_155330.thermal.json` | `86ff0a03839facd037624808d87d08f99b80521ab5f085aa52c922499059a6c7` |
| `p0-20261124_155330.wrapper.json` | `c53fa8e9adb752d271d87fa8fdcbddb7650ee160feb405501a8c3c1074453e21` |
| `sup/supervisor.json` | `ff881e1ae6cee3df14b89281a1734aae896e19e1d94523a253b5bfd063b3b65a` |
| `sup/thermal.csv` | `4cad86b4d90775d7beff3188107ebba5d0e03ae5b2de268fc3a66ec943e7d627` |
| `sup/command.log` | `f71b9ce0687c4f2659ce5d0dae0ed9b3bcec55066472156d93bcad6df048819b` |

## 11. What follows (owner decisions; nothing is authorised)

The options already listed in `PHASE4_THERMAL_FEASIBILITY_AUDIT.md` §4 and §8:

**Changes to the operating point, each a separate test:**
- P2: `CPUQuota` on the scope;
- P3: CPU boost off, applied by the owner.
- Both change run timing and speed, so a re-baseline of rr1 would follow.

**Other routes:**
- a technically motivated change to the guard's thresholds, by a new decision;
- **or** accepting that Phase 4 evaluations cannot run on this machine as it is.

**C8, T1-a and every other step stay not authorised.**

---

## Update of 2026-11-24: §8 defect corrected

**Change in `p0_layout.py`** (`9522765c…` → `99b1518311e247d3bb452d8c74564c91c55f3b305059077169eaa18a204dd15f`):
- the copy now uses `copytree(…, copy_function=shutil.copyfile)`, so the seed's read-only modes are not carried over;
- the copy's **root** and all its entries are set to 0700 (directories) and 0600 (files);
- the seed's tree state (paths, modes, sha256) is compared before and after the copy, and the run is refused if it
  changed.

**Tests:** `test_p0_supervisor.py` is now `1ad0f3475b571203f6d0e54ffc23191b75d19c9f58e00ce75e60eb59a7445041`.
- `test_20` now uses a read-only seed (0500/0400, like the real one). It checks that the seed is unchanged, that the
  copy's root is 0700 and that a new file can be created in the copy.
- `test_20` and `test_24` passed: 2/2.
- The other tests did not depend on `p0_layout.py` and were not re-run.

**Check on the real seed**, read-only, into a temporary directory that was then deleted:
- 14 files verified;
- copy root 0700 and writable;
- the real seed still 0500 and intact against its manifest.
