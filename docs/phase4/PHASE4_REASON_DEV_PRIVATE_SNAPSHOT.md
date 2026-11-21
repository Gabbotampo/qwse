# Phase 4 — reason-dev private snapshot (2026-11-21)

**New snapshot: `rr1h-2d991ecff77142a8`.**
- manifest sha256 `8df17ec5…`; import plan sha256 `08aed247…`;
- 1 074 files, 120.4 MB;
- created next to the earlier snapshots `rr1h-614b91d43aa1f280`, `rr1h-8fa54a217d03b906` and `rr1h-a2c3dd5cbfb0e1cb`,
  none of them rewritten.

## 1. reason-dev content

| group | files | authority |
|---|---|---|
| runner and tasks | `run_reason_dev.py`, `common.py`, `reason_metrics.py`, `reason_dev.py`, `reason_dev_manifest.py` | FROZEN_reason-dev-runner-v2, FROZEN_reason-dev-v1 (`benchmarks/sealed/…` excluded) |
| native tool | `tools/llama.cpp/build/bin/llama-tokenize` and the six libraries under their SONAME names | FROZEN_reason-dev-native-v1 + the native manifest |
| gguf-py | 12 files of `tools/llama.cpp-p3/gguf-py/gguf/` | identical blobs at the clean llama.cpp-p3 HEAD |
| vendored | numpy (905), PyYAML (19), plus psutil and requests with their dependencies | pip RECORD |
| model | **not copied** | — |

- The seven native copies are byte-identical to the originals and to the frozen hashes, with independent inodes, no
  symlinks and link count 1. The binary is 0500, the libraries 0400.
- **Workspaces are now per suite, also for vendored packages.** A suite's workspace holds only the packages its third
  parties need (`VENDOR_DEPS`). The seven earlier suites therefore keep their workspaces unchanged (106–113 files);
  reason-dev's has 1 050.

## 2. Real workspaces (checked, nothing executed)

**A real `reason_dev` workspace passed `qwse_harness check`:**
- 1 050 files verified;
- local imports (`common`, `reason_metrics`, `gguf`) resolve to the workspace;
- `numpy` and `yaml` are located in `vendor/`, not imported;
- the model path is an empty, read-only **placeholder** (`models/candidates/…/…Q4_K_M.gguf`, 0 bytes).

The seven other suites' workspaces from the new snapshot also pass.

## 3. Isolation design for a future authorised run (implemented, synthetically tested)

| aspect | design |
|---|---|
| held-out | not in the snapshot; the repository hidden in the sandbox, so `…/benchmarks/sealed` does not resolve; the runner has no held-out mode (it builds only `DEV_SEED` items and asserts `DEV_ITEMS_SHA256`) |
| model | the real GGUF bound **read-only** onto the workspace placeholder at the path the runner derives (`ROOT/models/…`); never copied; identity from the recorded hash `17409d9b…` (FROZEN_t1-spec-v1), to be re-hashed only in an authorised run |
| tool | `LD_LIBRARY_PATH` → the workspace copy; the same directory bound read-only at the absolute RUNPATH path |
| gguf-py, numpy, yaml | from the workspace (`tools/llama.cpp-p3/gguf-py`, `vendor/`) |
| output | `results/<tag>/reason_dev.json` in the workspace, private; published only through the `reason_dev/2` schema |
| thermal guard and broker | thermal guard as for every suite; no broker (the runner scores in-process, no `systemd-run`) |

**Synthetic end-to-end (`test_reason_dev_private.DevIsolationE2E`).** A fixture runner at the real path, with a
synthetic `reason_metrics`, gguf, numpy, yaml, tool stand-in and GGUF stand-in, ran through the orchestrator in test
mode, with the explicit test-only opt-in `QWSE_PRIVATE_SUITE_TEST_REASON_DEV=1`, and showed:
- the workspace has no `benchmarks/sealed`;
- a synthetic sealed file is unreadable, and **the real sealed path does not even resolve** (ENOENT inside the
  sandbox, without touching it);
- the model path reads the stand-in's content and refuses writes;
- `LD_LIBRARY_PATH` is the workspace copy, and the RUNPATH directory lists exactly the seven private files;
- the tool runs from the workspace path;
- gguf and numpy come from the workspace;
- writing into the repository is refused;
- the run stays in the guarded scope;
- the raw file is 0600 and private, and the public `reason_dev/2` summary has no text;
- nothing is written in the repository.

Without the opt-in, `reason_dev` exits 30 even in test mode (`test_private_harness`, unchanged). Without the
synthetic snapshot (real mode), it exits 30 too.

**Regression found and fixed during the final suite run:** the first version admitted `reason_dev` in test mode
with any synthetic snapshot. The existing test `test_blocked_and_real_mode_restrictions` caught it (20 instead of
30). The block now needs the explicit opt-in. The existing test was not changed.

## 4. Still blocked

- **Real runs of reason-dev are not authorised.** They would first need an authorised execution check of:
  - the native loader resolution;
  - Vulkan inside the sandbox;
  - the read-only model mount with the real file;
  - the model hash re-verification.
- Without one, the suite stays blocked (exit 30).
- Resume: see PHASE4_RUN_RECOVERY_POLICY (full re-run only).
