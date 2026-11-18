# Phase 4 — `t0a_measure.py` schema v2: per-process memory of the server (2026-11-18)

Authorised by the owner on 2026-11-18 (priority D). Files:
- `scripts/t0a_measure.py` (sha256 `fce37fcd…`), extended;
- `phase4/qwse_p4/procmem.py` (`e7503792…`, new);
- `phase4/tests/test_procmem.py` (`bbe802bb…`, new).

`phase4/qwse_p4/memsample.py`, which the measurements already use, is part of the frozen Phase 4 plan and is
**unchanged** (`51a07d32…`).

## 1. Schema v1, documented before the change [V]

One JSON per run in `results/t0a_q36_35b/<name>.measure.json`. The memory fields are sampled every 0.5 s by
`memsample.sample()`.

| field | meaning |
|---|---|
| `name`, `command`, `exit_code`, `wall_s`, `start`, `waited_for_foreign_s` | the run |
| `samples` | number of 0.5 s samples |
| `disk_free_gb_before` / `_after` | free disk on the project's filesystem, GB |
| `ram_used_gib {peak, mean}` | **system-wide** MemTotal − MemAvailable |
| `swap_used_gib {peak, mean}` | **system-wide** SwapTotal − SwapFree (zram + swap file) |
| `gtt_used_gib {peak, mean}` | GPU GTT in use (absent when not readable) |
| `rss_gib {peak, mean}` | RSS of the **first** `janas-server`/`llama-server`/`janas-bench` found by `pgrep -x` at each sample, plus its children (psutil) |
| `swap_growth_gib` | peak system swap during the run minus system swap at start |

## 2. What v2 adds (no v1 field renamed, removed or redefined)

| field | content |
|---|---|
| `schema_version` | `2` |
| `process_memory.method`, `interval_s`, `samples`, `monitor_seconds`, `fallbacks`, `missing` | how, how often and for how long; which fallbacks were used; which values could not be measured. These are null, never 0 |
| `process_memory.single_gib {rss, pss, swap_pss, vm_swap}` | peak of **one** target process (`janas-server`, `llama-server` or `janas-bench`): maximum over the target processes of their own peaks |
| `process_memory.group_gib {rss, pss, swap_pss, vm_swap, processes_max, rss_sum_may_double_count_shared}` | peak of the **sum** over the target processes and their descendants, per sample. `pss` and `swap_pss` split shared pages in proportion, so their sums do not count a page twice. The `rss` sum can, as flagged |
| `process_memory.tree_gib {…, processes_max}` | the same over **every process of the measured command**: harness, server, sandboxes |
| `process_memory.processes[]` | each process seen: pid, start time (ticks), comm, target or not, `exited_during_run`, seconds seen, own peaks |
| `cgroup {before, after}` | `memory.peak`, `memory.swap.peak`, `memory.current`, `memory.swap.current` of the cgroup v2 the run executes in (its `systemd-run` unit), read by the kernel |

**Three scopes kept apart:**
- one process (`single`);
- the server's group (`group`);
- the whole measured command (`tree`);
- the system-wide v1 fields, unchanged; the Addendum 1 criteria use these.

## 3. Method and reliability

- **Sources:** `/proc/<pid>/smaps_rollup` (Rss, Pss, Swap, SwapPss) and `/proc/<pid>/status` (VmRSS, VmSwap).
  Without a readable `smaps_rollup`, Rss comes from VmRSS, and Pss/SwapPss are null with fallback
  `status_without_smaps_rollup`.
- **Scope safety:** processes are found by walking the measured command's own tree (`/proc/<pid>/stat` ppid map).
  A process outside it is never counted, even if it has the same name (tested).
- **Recycled pids:** a process is identified by (pid, start time from `/proc/<pid>/stat` field 22) (tested).
- **Processes ending or starting during the run:** a process that vanishes between listing and reading is skipped
  for that sample. One that ends is marked `exited_during_run`. Children created later are picked up at the next
  sample (tested).
- **Never blocks the run:** sampling runs in a daemon thread, and any sampling error is recorded as fallback
  `sample_error` instead of propagating.
- **Cost:** reading `smaps_rollup` of a synthetic process with 1.5 GiB RSS took **17.9 ms** (measured,
  2026-11-18).
  - For an 8 GiB server it may take several times longer [E]. It walks the page tables under the mmap lock in read
    mode.
  - Default interval 1.0 s, set by `QWSE_MEASURE_PROC_INTERVAL`. **The reproducible-baseline runs use 2.0 s.**
- **No new dependency:** `/proc` and the standard library. psutil was already used by memsample.
- **Other changes to the tool:**
  - output directory via `QWSE_MEASURE_OUT` (the default is unchanged);
  - **an existing output file is no longer overwritten**: the run stops before starting the command;
  - the command is started with `Popen` + `wait`, with the same semantics as `subprocess.run`, to obtain its pid.

## 4. Tests (`phase4/tests/test_procmem.py`, 7, synthetic processes)

| test | checks |
|---|---|
| `test_single_group_and_tree_with_real_processes` | a fake `janas-server` holding 60 MB forks a child that shares those pages: group Rss > 1.6 × 60 MB, but group Pss < 1.35 × 60 MB (**no double counting**); `processes_max` ≥ 2; tree ⊇ group |
| `test_processes_that_end_are_recorded_and_do_not_break_sampling` | the server ends mid-run: `exited_during_run`, no `sample_error`, sampling continues |
| `test_children_created_during_the_run_are_included` | a server started after sampling began is found |
| `test_fallback_when_smaps_rollup_is_unavailable` | Pss null (not 0) and listed as missing; Rss from VmRSS; fallback recorded |
| `test_foreign_processes_are_not_attributed` | a same-named process outside the tree is ignored |
| `test_recycled_pid_is_a_different_process` | the same pid with a different start time is two records |
| `test_t0a_measure_schema_v2_is_backward_compatible` | a real `t0a_measure.py` run: every v1 key present with the same shape, the v2 keys present, an existing output is refused |

- These 7 tests and the frozen `test_memsample` (2) pass with `python -X dev` and ResourceWarning as error.
- The whole Phase 4 suite passes, with the same 2 pre-existing network skips.
