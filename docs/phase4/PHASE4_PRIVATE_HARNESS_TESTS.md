# Phase 4 — Private frozen-harness tests (2026-11-21)

- Files: `phase4/tests/test_private_harness.py` (24 tests; one has 7 sub-cases); architecture:
  PHASE4_PRIVATE_HARNESS_ARCHITECTURE.md.
- Run with: `cd phase4 && python -m unittest tests.test_private_harness -v`
- **No real harness, benchmark, model, inference or weight was used.**

**The fixtures:**
- an artificial `HOME` per test;
- a synthetic harness tree outside the repository, with:
  - `benchmarks/harness/fixture_harness.py`, which mimics the frozen harnesses: root from
    `Path(__file__).resolve().parents[2]`, results under `<root>/results/<tag>/quality_<stamp>/`, its own
    `sys.path.insert`, a local module named `common` like the real one, and a vendored stand-in package `fakepkg`;
  - a raw `bench_quality/1` summary with planted private values (home path, IP, transcript and prompt markers);
- simulated temperatures and harmless processes;
- a foreign `sleep 600` that must survive every pipeline test, and did.

## 1. The real snapshot (verified, not executed)

`rr1h-8fa54a217d03b906`:
- 127 files, `qwse_harness.py verify` passes;
- every one of the 25 project files is byte-identical in the original, the manifest and the copy;
- 102 vendored files match their pip `RECORD` (certifi 7, charset_normalizer 15, idna 11, psutil 11, requests 20,
  urllib3 38).

| file | bytes | authority | sha256 (original = copy) |
|---|---:|---|---|
| benchmarks/agent/agent_dev24_manifest.py | 5968 | FROZEN_agent-dev-24-v1 | `13d3f3f9bdaa9351505a4d4bcaf3e9518982d85adfee4513f7696a60c78666d7` |
| benchmarks/agent/harness.py | 16643 | FROZEN_agent-dev-24-v1, FROZEN_agent-v1 | `289be7b4575b160c8ba1267654416a94bad7b825435813c60816b2214a3eaf12` |
| benchmarks/agent/harness_dev24.py | 1300 | FROZEN_agent-dev-24-v1 | `ce29b1ef876e08cd2168c3160b17041013e1e658145f35b502f1f16099643aaa` |
| benchmarks/agent/tasks_dev.py | 28514 | FROZEN_agent-dev-24-v1, FROZEN_phase4-dev | `bc186e7ae58b4113a123eb567d2971ace6088734d4ba781a2db24cc4a18ba4ce` |
| benchmarks/agent/tasks_dev24.py | 517 | FROZEN_agent-dev-24-v1 | `fd0d812e73b87f33ad3a8fb20ec7bd3ca7feb367e8ee3a5e986728ee27b33038` |
| benchmarks/agent/tasks_dev24_new.py | 53508 | FROZEN_agent-dev-24-v1 | `10edaaac88d92445372cdb81ab1b53960950ff77fc25c39fa3fbd71d821002ac` |
| benchmarks/agent/tasks_js_c.py | 22329 | FROZEN_agent-v1 | `566873a2cca09b3a460d68d5f9c954cb8f7de2f7cc2ae8f329216a033f1b8e3a` |
| benchmarks/agent/tasks_py_a.py | 31138 | FROZEN_agent-v1 | `df9f69b08e24ab4e247e7c93995d08db3dd9ad75c253f17d4d86dbb2c13b4e3d` |
| benchmarks/agent/tasks_py_b.py | 31106 | FROZEN_agent-v1 | `8e98a2f4ca3a5b215ecc3f7ce5b11a3cfd72be0f80634d298d01b31b45b85b58` |
| benchmarks/external/HumanEval.jsonl.gz | 44877 | published commit | `b796127e635a67f93fb35c04f4cb03cf06f38c8072ee7cee8833d7bee06979ef` |
| benchmarks/external/xstest/SOURCE.json | 1589 | FROZEN_phase4-dev | `333edade8fb9084e1a510f28555759b17ac1fe6ae2ad9fb5db4132401c444202` |
| benchmarks/external/xstest/xstest_prompts.csv | 38719 | FROZEN_phase4-dev | `11783fb294ed017473ee53c207d71f2161c7672c8d0b037501e78387f801cb5a` |
| benchmarks/harness/bench_quality.py | 11951 | rr1 regression inputs | `d37030862ecb9eda51cab281d345baa205fac87c49a8a087db5bfb578acdde92` |
| benchmarks/harness/bench_refusal.py | 3420 | FROZEN_phase4-dev | `9bc2611d631c6e5aeb4a2c14deeb9a84d8114a2b19294f740f866a2f6c20a555` |
| benchmarks/harness/common.py | 8952 | FROZEN_reason-dev-runner-v1/v2, rr1 regression inputs | `c18f8a2856e8e8d97096a25671a6653c2e0f62019cd361ee9bb86a95d2321f03` |
| benchmarks/tasks/code_hard.py | 742 | FROZEN_code-hard-v1 | `b0f708602df15fa85e473a749a86120688eae4c6cb4da16f5af4203b0bf05059` |
| benchmarks/tasks/code_hard_gen.py | 52351 | FROZEN_code-hard-v1 | `75cc06a3242bd61a034c8bfe2597d048073bc8e7058c9c2aca548b6448dd4d09` |
| benchmarks/tasks/ctx32k_dev.py | 9415 | FROZEN_ctx32k-dev-v2, FROZEN_phase4-dev | `4a5acf24ed7faf3c1ec9fac3e5f786612ade459a34d7a59efc67cafd320c4973` |
| benchmarks/tasks/ctx32k_dev_v2.py | 1784 | FROZEN_ctx32k-dev-v2 | `47245af874772c4f5278a2017ccfad540d43894e74498ae7eaa66d2ab463e3dd` |
| benchmarks/tasks/humaneval_common.py | 1673 | published commit | `85e1d687c4100cc415effe64774e2602c17974ec774652481d2cb885e66cfb6f` |
| benchmarks/tasks/humaneval_dev.py | 275 | rr1 regression inputs | `32f2cba3155d6ea7eddbb142b343f8240f0f187c7c38b5776b4037eadf9b5df6` |
| benchmarks/tasks/humaneval_dev_screen_ids.txt | 175 | rr1 regression inputs | `c8f735429386f74c01a58e95035cc07ceae4a86fcac71ad52dcd8ecf1c834728` |
| benchmarks/tasks/refusal_dev.py | 6889 | FROZEN_phase4-dev | `ed71602863c007de9ff0693caefb1385480a6fd159250990376b2ec47343bee5` |
| benchmarks/tasks/zh_dev.py | 24349 | FROZEN_phase4-dev | `1c1c1ec31c85c25c14d6083d404fc8b3fc2d7dcff19729021879db73e8b2e11d` |
| scripts/run_zh_dev.sh | 848 | FROZEN_phase4-dev | `e745c79da3d57be687a76572c2e05b70dd747c68caef9dc244f988e0d4bce5c2` |

**A real workspace (`isolation-check-3`) passed `qwse_harness.py check`:**
- 127 files verified;
- five root computations equal to the workspace;
- all 12 local modules and `psutil` / `requests` resolving to the workspace;
- `sys.path` = working directory (the workspace), `vendor/`, standard library;
- code read-only, write directories 0700.

## 2. Synthetic tests: 24 of 24 passed

| area (brief §) | test | shown |
|---|---|---|
| 8.1 snapshots | `test_byte_copy_hashes_sizes_inodes_permissions` | byte-identical copies, equal sha256 and size, new inodes, link count 1, files 0400 / 0500, directories and snapshot 0500, harness root 0700 |
| | `test_existing_snapshot_verified_not_rewritten` | a second `snapshot()` verifies and returns the same directory; the manifest inode is unchanged |
| | `test_missing_unexpected_modified_symlink_hardlink` (5 cases) | a missing, unexpected or modified file, a symlink or a hard link in a snapshot fails verification, and no workspace can be made from it |
| | `test_writable_snapshot_refused` | a writable snapshot is refused |
| | `test_id_collision_refused` | the same id with different content is refused |
| | `test_authority` | a recorded hash that differs refuses the file; no recorded hash and no identical published blob refuses it |
| | `test_real_inventory_is_authorised` | the real inventory (read-only) has an authority for every file, and contains no `benchmarks/sealed/`, held-out generator, `models/` or `results/` |
| 8.2 workspaces | `test_two_independent_workspaces` | two workspaces from one snapshot share no inode with each other or with the snapshot; output in one does not appear in the other; code is read-only (PermissionError); the snapshot still verifies; a run id cannot be reused |
| | `test_repository_untouched` | creating a snapshot and a workspace writes nothing in the repository |
| | `test_workspace_location_and_env` | a repository directory is refused as a workspace; repository entries are removed from `PATH` and `PYTHONPATH`, and `QWSE_ROOT` is dropped; another variable pointing into the repository refuses the environment |
| 8.3 paths | `test_allowed_writes_stay_in_workspace` | the fixture's root, cwd, cwd-relative `results/…`, `__file__`-based output, `tempfile` file, cache file, and the imported `common` and `fakepkg` all resolve inside the workspace |
| | `test_symlink_in_results_refused` | a symlink created by the harness inside `results/` fails the isolation check |
| | `test_traversal_lands_outside_workspace_and_is_detected` | `results/../../escaped.txt` lands in the private run directory, never the repository; the orchestrator refuses it (pipeline case `escape`) |
| | `test_repo_write_detection` | a file written in a (synthetic) repository during the run is detected; bytecode caches are not |
| | `test_args` | a harness argument with an absolute path, `..`, `--tag`, a relative or missing model is refused |
| 8.4 imports | `test_imports` | the local `common` and the vendored package resolve from the copy; a module that only the repository provides is refused ("qwse_private -> REPOSITORY"); a missing module is an explicit error |
| 8.5 pipeline (orchestrator, test mode, real thermal guard with simulated sensor) | `test_success_raw_private_public_sanitised` | exit 0; the public summary has none of the planted values (2/4 counted); the raw summary stays in the workspace (0600 in a 0700 directory), unchanged; pipeline record (0600) with input = raw hash and output = public hash; thermal and wrapper records private, `records_ok` true; nothing written in the repository |
| | `test_failures_publish_nothing` (7 cases) | harness exit 3, 75, 74 → 23 (not mistaken for a guard refusal or intervention); missing raw summary → 26; unknown schema → 27; path escape → 29; symlink → 29. In every case: no public directory, no staging left, a pipeline record with the exit code |
| | `test_guard_refusal_without_sensor` | no sensor → 22, the harness never ran |
| | `test_existing_public_never_overwritten` | exit 28; the existing file is unchanged |
| | `test_thermal_stop_publishes_nothing` | 100 °C during the run → 24; the guard's record says "immediate"; nothing published |
| | `test_blocked_and_real_mode_restrictions` | `reason_dev` → 30; the fixture suite and a test snapshot are refused outside test mode (2 and 20) |
| 8.7 thermal guard | `test_guard_unchanged` | constants 90 / 95 for 10 s / 100 °C / 2 s unchanged; a pipeline run's guard record shows the same thresholds, the scope identity of this run and a normal end |
| 8.6 exporter | `test_export_contains_only_sanitised` | the frozen exporter (hash checked) run unchanged on a synthetic repository returns 0 (no check failed) and exports the sanitised summary and the documentation. **No** workspace, snapshot, run directory, thermal or wrapper record, environment file, transcript, pipeline record, manifest, fixture harness or raw-summary directory appears, by file name or path; no planted value appears in any exported content |

## 3. Defects found by the tests and fixed

| defect | fix |
|---|---|
| the agent harness's import path (`benchmarks/agent` **and** `benchmarks/harness`) was modelled with one directory, so `bench_quality` and `common` showed as MISSING | the probe reproduces several `sys.path.insert` calls |
| a third-party import failure crashed the probe instead of reporting it | reported as `<pkg> -> MISSING` |
| the snapshot format had no import plan, so synthetic snapshots could not be checked | `imports.json` is part of the snapshot and of its id; the first development snapshot (without it) is no longer valid and was left in place |
| a harness exiting 3, 74 or 75 would have been classified as guard refusal, records failure or intervention | the orchestrator decides from `scope_exit` and `wrapper.json` |
| the orchestrator did not expect `workspace.imports.json` next to the workspace | added to the allowed files |

Fail-closed by design: one pipeline test failed once because I edited a test file in the repository during the run
(the repository-write check). It passed on re-run without concurrent edits.

## 4. Full Phase 4 suite

`cd phase4 && python -m unittest discover -s tests`: **209 tests, OK, 2 skipped** (903 s). The 2 skipped are the real-tensor tests, not enabled. This is the 185 tests of the previous suite (all unchanged) plus the 24 new ones; none was removed or weakened.

## 5. Limits

- The tests prove the mechanism with a fixture harness. Executing the real frozen harnesses from a workspace is not
  authorised and has not been done (ARCHITECTURE §8).
- Arbitrary absolute writes by a process cannot be prevented without privileges. They are detected after the run
  (exit 29), and the frozen code was reviewed for its write paths.
