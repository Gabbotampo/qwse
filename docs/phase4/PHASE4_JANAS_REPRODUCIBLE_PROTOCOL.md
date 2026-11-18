# Phase 4 — reproducible Janas measurement protocol (rr1) and isolated Janas state (2026-11-18)

Authorised by the owner on 2026-11-18 (priorities E and F). It builds on PHASE4_BENCHMARK_ENVIRONMENT_AUDIT.md (§1–§4).
- Every option below was checked in Janas's source (`~/janas`, commit `71f65ea`) or in its `--help`.
- **6.1 GiB is a calibration value, not a decision for the T1 build.**
- In this session only the baseline (the original base model) is run under the protocol. No variant.

## 1. Isolated Janas state: the seed (priority E) [V]

**Before copying:**
- no Janas process was running;
- `~/.cache/janas` held 13 070 446 029 bytes in 124 files and no symlinks;
- `/home` had 79.8 GB free.
- `~/QWSE_DATA` does not exist, so the seed is under the home directory, outside the Git repository.

| content | size | in the seed? | reason |
|---|---:|---|---|
| `tuning.txt` (tuner: thread and device choice per kind of pass) | 12.9 kB | yes | engine state that changes measurements |
| `experts-*.bin` (4 expert-usage profiles; the base is `76122916889eceda`) | 0.2–42 kB | yes | engine state (ignored when `JANAS_WARM=0`) |
| `drafts-*.bin`, `attn.txt`, `gpu_selfcheck`, `tune-*.conf` | < 1 kB each | yes | engine tuning and self-check results |
| `keep-<fingerprint>/` (4 directories; the base's holds **8.48 GB**) | 13.07 GB in total | **no** | saved conversation states, `--keep-disk`; see below |
| `chat_history` | 2.4 kB | **no** | personal data (the owner's chats) |
| `mcp/` (10 tool logs) | 1.1 kB | **no** | the owner's tool usage logs, unrelated to measurements |

**New variability source found while inspecting [V]:** the default `--keep-disk 8` saves the computed states of
conversations on disk (`~/.cache/janas/keep-<model fingerprint>/`). A server started later can reuse them, so a
prompt seen in an earlier run may be read again faster. The earlier baseline runs had this on, and the base's
directory holds 8.48 GB. The protocol turns it off (`--keep-disk 0`) and starts each run from the seed, which has
no `keep-*` directory.

**The seed:**
- `~/QWSE_phase4_state/janas-seed-20261118/janas/`: 14 files, 122 792 bytes.
- Manifest `SEED_MANIFEST.sha256`: sha256 `5e2de857…`, listing the 14 files.
- Copied with `rsync -a --no-links` and the exclusions above:
  - the sha256 of all 14 files equal the originals;
  - 0 symlinks, 0 hardlinks;
  - the original's modification times are unchanged.
- **Read-only:** files 0400, directories 0500, the parent 0700.
- It is **not identical** to `~/.cache/janas`: the exclusions are deliberate and listed above.
- **Each run** gets a fresh copy, `~/QWSE_phase4_state/runs-rr1/<suite>/janas` (copied, made writable, checked
  against the manifest), and `XDG_CACHE_HOME` points to it. No run reuses another run's state.
- All of Janas's state paths go through `janas_cache_dir()`, which honours `XDG_CACHE_HOME` (`src/llm/tuner.c:322`;
  also `common/mcp_client.c`).

## 2. Protocol rr1 (priority F)

| element | setting | verified in |
|---|---|---|
| expert cache | `--cache 6.1` (server and janas-bench) | `server/main.c:327`, `bench/main.c:296`; the startup line prints "expert cache 6.1 GiB" |
| profile warm-up | `JANAS_WARM=0`: the profile is neither read nor written | `llm/model_load.c:1447–1449`; the startup line then has no "experts loading in the background" (`llm/api.c:744–746`) |
| conversation memory | `--keep 2 --keep-memory 0.7`; `--keep-disk 0` | `server/main.c:364–369`. 0.7 GiB is what the automatic rule (half of free RAM after cache and reserve, `llm/api_keep.c:256`) gives at the baselines' typical idle start (MemAvailable ≈ 10–11 GiB, cache 6.1, reserve 3.0) |
| other server options | `--quality high --no-store`, context 32768 (unchanged from the earlier baselines) | harness `common.py` |
| state | a fresh copy of the read-only seed per suite, as `XDG_CACHE_HOME` | §1 |
| threads | the engine's own tuner, starting from the seed's `tuning.txt` (same start for every run) | `llm/model_tune.c:219–231` |
| power | mains required (`/sys/class/power_supply/ACAD/online` = 1), otherwise the suite is not run | `llm/api.c:80–85` (auto → eco on battery) |
| GPU | the same driver and settings (`QWSE_LLAMA_BIN=p3`, `GGML_VK_FA_WG_PER_CORE=8` as before); GTT in use recorded before each suite | — |
| idle machine | `scripts/wait_idle.sh` (load < 2, MemAvailable ≥ 9 GiB, sustained 120 s) before every suite | — |
| measurement | `t0a_measure.py` schema v2, process sampling every 2 s, outputs in `results/rr1_q36_35b/`, never overwritten | PHASE4_MEASURE_SCHEMA_V2 |
| isolation | every suite in its own `systemd-run --scope` (`MemoryMax=11G`), so the cgroup peaks belong to the suite alone | — |
| guard | `scripts/rr1_guard.py`: checks each engine startup line (cache = 6.1 GiB, no warm loading) and stops the suite's own scope if it differs. It also stops the scope if MemAvailable stays < 1 GiB for 60 s, or if system swap grows > 6 GiB. It never touches other processes | tested on a dummy scope: wrong cache detected and the scope stopped |
| conditions recorded | `results/rr1_q36_35b/<suite>.env.txt`: time, AC, meminfo, `/proc/swaps`, GTT, disk, temperatures (`sensors`), load, Janas settings, janas-server sha256, Janas commit | — |
| integrity | base GGUF sha256 `17409d9b…`, `model.jns` sha256 `da1fc9d1…`, the DEV freezes and the seed manifest, checked before the first suite | — |

**Paired comparison, for the future (not authorised now):**
- the same protocol for the baseline and the variant: same cache, seed, conversation settings, power, idle gate
  and commands;
- alternated order B, V, V, B per suite where both models are authorised;
- each run on its own fresh seed copy.
- **This session runs only the baseline.**

## 3. Limits and risks

- **A fixed 6.1 GiB cache with ≈ 10 GiB free at start leaves less margin** than the automatic size did when free
  RAM was lower: the automatic size kept a 3 GiB reserve. More pressure on zram swap is possible.
  - The guard and `MemoryMax` bound the risk.
  - Swap figures under rr1 are therefore not comparable with the old automatic-cache baseline. That is expected.
- `JANAS_WARM=0` slows the first minutes of each suite (a cold cache). It is equal for any model run under rr1,
  but differs from the old baseline.
- `--keep-disk 0` removes cross-run prompt reuse. Multi-turn suites can be slower than the old baseline, which may
  have reused states saved by earlier runs.
- Temperatures are recorded, not thresholded: no limit is configured in the project.
- The protocol applies to Janas on this laptop. A different machine needs its own calibration.
