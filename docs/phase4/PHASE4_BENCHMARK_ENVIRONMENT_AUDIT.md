# Phase 4 — benchmark environment audit: Janas expert cache and memory/swap variability (2026-11-17)

Authorised by the owner on 2026-11-17 (autonomous session, priority B): investigate, **without running any
benchmark or inference**, the two variability sources flagged in Addendum 1 §3.

**What was done:**
- read Janas's source (`~/janas`, commit `71f65ea`) and docs;
- `--help` of `janas-server` and `janas-bench`;
- the logs already recorded;
- read-only system files (`/proc/swaps`, cgroup files, the first 64 bytes of the base `.jns`).

No Janas server was started and no configuration was changed. Evidence labels: [V] verified in code, help or data;
[I] inference.

## 1. Answers to the owner's questions

| # | question | answer | evidence |
|---|---|---|---|
| 1 | Can the expert cache size be set explicitly? | **Yes** [V] | `janas-server --help`: `--cache GIB  memory for the experts (default: automatic)`; `janas-bench --help`: `[--cache <GiB>] [--reserve <GiB>]` |
| 2 | Exact option name | **`--cache <GiB>`** for both `janas-server` and `janas-bench` [V] | `src/server/main.c:327`, `c->llm.cache_bytes = real(…, 0, 1 << 20) * 2^30`; `src/bench/main.c:296` |
| 3 | Valid values and limits | a real number of GiB in [0, 2^20]. **0 or absent = automatic.** The budget is rounded down to whole expert slots, one slot per expert of the largest size, and capped at one slot per expert of the model. It is refused if it holds fewer slots than the experts used per token (8) [V] | `server/main.c:327`; `llm/expert_cache.c:453–515` (`n_slots = n < keys ? n : keys`; `mn < n_expert_used` fails) |
| 4 | Can it be fixed identically for baseline and variant? | **Yes**, by passing the same `--cache` to both. The harness already forwards extra server arguments through the environment variable `QWSE_JANAS_ARGS` (`benchmarks/harness/common.py:21`), so no code change is needed [V]. The variant's experts are larger (23.05 GB against 19.50 GB), so the same budget covers a smaller share (0.26 against 0.31 at 6.1 GiB) [I]. That is inherent to the variant and fair under an equal RAM budget | — |
| 5 | Allocated at start, or changing during the run? | **Fixed at start:** one 4 KiB-aligned arena of fixed slots, LRU, created when the model loads. It is not resized. It **fills progressively** (background warm-up plus misses), so the process RSS **grows** during a run up to about the arena size [V] | `llm/expert_cache.h:4–13` ("A fixed number of slots … lives in one 4 KiB-aligned arena"); `expert_cache.c:558` (`janas_aligned_alloc(JANAS_HUGE_PAGE, arena_bytes)`); no resize path in `expert_cache.c` |
| 6 | Other automatic parameters that depend on free RAM, or on state | see §2 | — |
| 7 | Metrics affected by the cache | RSS and RAM in use (the arena's touched pages); swap growth (memory pressure on everything else); decode speed through the hit rate (baseline 32k: 85.8 % hits with 6.1 GiB); prefill to a lesser degree [V for the hit rate in `results/t0a_q36_35b/speed_30720.txt`; I for the mechanism] | — |
| 8 | Swap growth attributable to Janas versus system noise | see §3 | — |

## 2. Automatic and state-dependent behaviour found in the code [V]

1. **Automatic cache size**, `llm/api.c:603–633`, when `--cache` is absent:
   - `reserve = --reserve` or max(MemTotal / 5, 2 GiB), i.e. 3.0 GiB on this 15 GiB machine;
   - `cache = MemAvailable − (fixed needs + reserve)`, at least 1 GiB, at most all experts.
   - It is computed from **MemAvailable at the moment of loading**, which explains the 3.6–6.1 GiB seen in the
     baseline. From the 32k speed run, where MemAvailable was 11.2 GiB, the cache 6.1 GiB and the reserve 3.0 GiB,
     the fixed needs are ≈ 2.1 GiB [I, arithmetic].
2. **Warm-up from a persistent profile**, `llm/model_load.c:1442–1465`, `model_tune.c:335–410`.
   - At load the server fills the cache, in the background, with "the experts this machine used most with this
     model". The counts come from `~/.cache/janas/experts-<fingerprint>.bin`.
   - At close it **adds the session's counts** to that file (`janas_m_profile_write`).
   - The fingerprint is the model's `general.name`, its geometry and **its file size**.
   - Consequences:
     - the baseline's starting cache depends on all earlier sessions with the base: the base's profile file was
       last written on 2026-11-17 19:34, at the end of reason-dev;
     - **a variant file has a different size, so it starts with an empty profile**, i.e. a cold cache, while the
       base starts warm. That is a systematic bias against the variant in the first minutes of each run.
   - `JANAS_WARM=0` neither reads nor writes the profile. `XDG_CACHE_HOME` relocates the whole state directory
     (`tuner.c:322–326`).
3. **Persistent tuner**, `llm/tuner.c`, `model_tune.c:219–231`.
   - The thread and device choice per kind of pass is learned and saved in `~/.cache/janas/tuning.txt`.
   - The key is the CPU, the thread layout, the GPU state and the **model name**.
   - The base and a variant share the same `general.name`, so they would share learned choices.
4. **`--keep-memory`**, when absent:
   - half of what is free after the cache and the reserve, at least 256 MiB (`llm/api_keep.c:250–259`);
   - the harness uses `--keep 2`, so this memory is used and depends on free RAM at start.
5. **`--mode auto`** (the default) switches to eco, with no GPU passes, on battery (`llm/api.c:80–85`). The runs
   must be on mains power; janas-bench reports `power: mains`.
6. **GPU and GTT:**
   - the GPU takes part only where the shared memory allows;
   - the baseline 32k speed run logged `radv/amdgpu: Not enough memory for command submission` and passes "not
     whole on the card";
   - GTT pressure therefore changes which device runs a pass [V, log].
7. **Not applicable here [V]:**
   - expert bit-lowering (only for JNS version 3 bit planes; the base `.jns` is version 2, header bytes 8–11 = 2);
   - leaving light experts out (`miss_skip`) needs `--quality` below medium, and the harness uses
     `--quality high`;
   - NPU: none usable.

**System-level sources [V]:**
- Swap is **zram** (7.5 GiB, priority 100, compressed in RAM) plus a 4 GiB swap file; swappiness 10.
- Swap already in use at the start of each run varied with the desktop's history: swap peak of 3.2–5.5 GiB in the
  baseline runs, against growth of 0.09–2.21 GiB.
- Runs of the same suite differ in workload: agent-dev-24 seed 1 lasted 8 755 s, seed 2 4 326 s, so longer
  pressure means more pages pushed to swap [I].
- Transparent huge pages are `always`, with defrag on `madvise`; Janas asks for huge pages on its arena.

## 3. Attributing swap growth to Janas (verified mechanisms, no measurement taken)

- The current metric (`t0a_measure.py`) is **system-wide**: SwapTotal − SwapFree. It mixes Janas's own swapped
  pages with the desktop's pages that Janas's pressure pushes out, and with unrelated activity.
- **Cgroup v2 accounting is available [V]:** the session's scope has `memory.peak`, `memory.swap.current`,
  `memory.swap.peak` and `memory.stat`.
  - The runs already execute in their own `systemd-run` unit.
  - Its cgroup gives the kernel's exact peak RAM and peak swap of everything the run started: the harness,
    `janas-server` and the sandboxes.
- **Per process:** `/proc/<pid>/status` → `VmRSS` and `VmSwap` of `janas-server`, sampled with the existing 0.5 s
  sampler.
- **Recommended:** record all three: system-wide (the Addendum 1 criterion, unchanged), cgroup peaks and Janas
  VmSwap.
  - Then a variant's extra swap can be split into "Janas's own pages" and "pressure on other processes".
  - The acceptance rule stays the one fixed in Addendum 1. The new figures are diagnostics.

## 4. Protocol options for future baseline/variant comparisons

| | **A — fixed cache** | **B — paired session** | **C — fixed cache + clean state + cgroup accounting (A extended)** |
|---|---|---|---|
| what | same `--cache` (and explicit `--keep-memory`) for baseline and variant | baseline and variant in the same controlled session, in an order fixed beforehand (e.g. B, V, V, B) | A, plus `JANAS_WARM=0` (no profile read or write) or an identical profile snapshot; each run with its own fresh `XDG_CACHE_HOME`, a copy of one frozen snapshot of the tuner and profile state; mains power; `wait_idle.sh`; cgroup and VmSwap recorded |
| controls | cache size, keep memory | slow drift of the system (swap already used, desktop) by pairing | cache, keep memory, warm-up history, tuner history, power, attribution of swap |
| reproducibility | good for RAM and speed; history effects remain | good for drift; does not remove the cache's auto-sizing | **best** |
| RAM risk | a fixed value above what the free RAM allows at start can push into swap or OOM, so it must not exceed the value an idle machine supports | as now | as A |
| effect on speed | equal coverage per GiB; a cold start (if warm-up is off) slows the first minutes for both | the auto cache may still differ between the paired runs | equal start for both; the first minutes are slower than in the old baseline, so a **new baseline is required** |
| feasible on this laptop | yes | yes, but doubles the session length | yes |
| runs needed | baseline re-run with the fixed cache + variant | ≥ 2 per model for an order effect | baseline re-run + variant; for the speed criterion, the baseline janas-bench at 32k took 5.4 h (4 configurations × 5 rounds), so repeats are expensive |

**Recommendation: C**, combined with B's pairing where time allows: alternated runs, B V V B, for the speed
measurement.

Reasons:
- C removes every state dependence found in §2 without changing the benchmarks.
- It makes the RAM comparison homogeneous: same cache, same keep memory, same reserve.
- It attributes swap.

**On the cache value** (none of 3.6, 4.8 or 6.1 is chosen here):
- The value must be one an idle machine supports for both models. Free RAM at start was about 10–11.2 GiB, with
  fixed needs ≈ 2.1 GiB and a 3.0 GiB margin.
- **6.1 GiB** is the cache that was in effect for the 6.3 tok/s speed reference. Fixing it would keep continuity
  with that reference, and the observed RAM in use for that run (13.5 GiB peak, swap +0.62 GiB) shows the hardware
  sustains it.
- The server-based suites ran at 5.5–6.0 GiB, so **they would need a new baseline under the fixed value anyway.**
- The value is the owner's decision. The rule "6.1 GiB, equal to the speed reference" is the one supported by the
  existing data.

## 5. Risks

- **Re-baselining is required** for any protocol that fixes the cache or disables warm-up. The existing baseline
  numbers (Addendum 1 tables) were measured under auto-sizing with a warm profile. Comparing a C-protocol variant
  with them would mix conditions.
- A fixed cache close to the auto value leaves the same 3 GiB margin. If the desktop is busier at start, the fixed
  value then pushes more into zram swap. `wait_idle.sh` and the existing ≥ 9 GiB MemAvailable gate are needed.
- `JANAS_WARM=0` changes the early-phase speed of long suites. That is equal for both models, but it is a change
  against the old baseline.
- An isolated `XDG_CACHE_HOME` makes the tuner re-learn. janas-bench measures each configuration explicitly, but
  the server's choices in the first requests may differ.
- GTT exhaustion (seen in the baseline 32k run) can move passes off the GPU in any protocol. It is recorded, not
  controlled.

## 6. Conditions to apply it, and what needs a future authorisation

| step | needs authorisation |
|---|---|
| choosing the fixed cache value (and `--keep-memory`) | owner's decision |
| a measurement-tool extension: `t0a_measure.py` also records cgroup `memory.peak`/`memory.swap.peak` of its unit and `VmSwap` of janas-server (new fields only; the old ones unchanged) | code change, small, no benchmark; to be authorised |
| re-running the base baseline (suites and janas-bench 32k) under protocol C | **benchmark runs on the base** |
| running C8 / T1-a under protocol C | **C8 / T1-a authorisation** (not given) |
| creating the frozen snapshot of `~/.cache/janas` for the runs (a copy, the original untouched) | file operation in the user's cache directory; to be authorised |

Nothing in this audit was measured. All figures quoted come from earlier recorded runs.
