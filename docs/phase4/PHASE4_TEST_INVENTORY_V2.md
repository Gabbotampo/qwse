# Phase 4 — Test inventory v2 (protocol 2, 2026-11-21)

**Method: static only.** `ast` scan of every test module of `phase4/tests` plus a manual reading of each module's subprocess, file, network and import use (also the frozen harness code the tests call). **No test was run and no restricted module imported** to build this inventory. The registry `phase4/tests/_test_registry.py` holds exactly this classification, pinned to each file's sha256.

**Totals:** 25 modules, 293 tests.
- `safe_synthetic`: 277 tests, included by default;
- restricted: 16 tests, excluded.

**Outside `phase4/tests`, nothing is collected:**
- `tools/llama.cpp*` holds third-party llama.cpp/gguf-py tests (98 files);
- `results/*/work/*/tests` holds model-generated agent workspaces;
- `benchmarks/`, `models/`: no project tests.

These are never collected (`pytest.ini`, root `conftest.py`; unittest does not reach them, as they are not packages).

## 1. Restricted tests (excluded)

| test | categories | actions and resources | future authorisation needed |
|---|---|---|---|
| `test_dev_sets.TestDevSets.test_agent_dev_self_test` | external_tool_execution, heldout_access | see module note | never (held-out) |
| `test_dev_sets.TestDevSets.test_ctx32k` | external_tool_execution | see module note | external tools |
| `test_dev_sets.TestDevSets.test_zh_dev` | external_tool_execution | see module note | external tools |
| `test_moe_capture.TestCapture.test_capture_matches_numpy_router` | external_tool_execution, real_model_metadata, inference | see module note | new reviewed registry entry (import never) + external tools, real model metadata, inference |
| `test_moe_capture.TestCheckSource.test_structural_and_deep_check_on_quantised` | external_tool_execution, real_model_metadata | see module note | new reviewed registry entry (import never) + external tools, real model metadata |
| `test_moe_capture.TestGGUFPrune.test_prune_runs_and_routes_among_kept` | external_tool_execution, real_model_metadata, inference | see module note | new reviewed registry entry (import never) + external tools, real model metadata, inference |
| `test_moe_capture.TestGGUFPruneQuantised.test_full_verification_q4_k_and_q6_k` | external_tool_execution, real_model_metadata, inference | see module note | new reviewed registry entry (import never) + external tools, real model metadata, inference |
| `test_moe_capture.TestGGUFPruneQuantised.test_noop_keeps_model_identical` | external_tool_execution, real_model_metadata, inference | see module note | new reviewed registry entry (import never) + external tools, real model metadata, inference |
| `test_private_harness.Snapshots.test_real_inventory_is_authorised` | heldout_access | see module note | never (held-out) |
| `test_reason_dev.TestReasonDev.test_tokens_and_repetition` | external_tool_execution, real_model_metadata | see module note | external tools, real model metadata |
| `test_reason_dev_private.NativeManifest.test_drift_detected` | external_tool_execution | see module note | external tools |
| `test_reason_dev_private.NativeManifest.test_frozen_and_reverified` | external_tool_execution | see module note | external tools |
| `test_reason_dev_private.NativeManifest.test_private_copies_and_vendored_python` | heldout_access | see module note | never (held-out) |
| `test_stream.TestGraftReal.test_graft_rows_and_rollback_on_real_tensors` | network_access, real_weight_access | see module note | network, real weights |
| `test_stream.TestStreamReal.test_real_prune_and_expert_merge` | network_access, real_weight_access | see module note | network, real weights |
| `test_thermal_guard.Logic.test_real_sensor_discovery` | environmental_diagnostic | see module note | environmental diagnostic |

## 2. Modules

| module | sha256 (first 16) | import | gate | tests (safe / restricted) | actions and resources | isolation |
|---|---|---|---|---|---|---|
| `test.py` | `b12502731eabe2b0` | safe | no | 3 / 0 | policy guard: installs the fail-closed guard, checks it is active, that the tree is classified and that no package code ran before it; no external resource | temp dirs / in-process |
| `test_benchmark_summary.py` | `ddf8ab96f593b5a6` | safe | no | 16 / 0 | public summary sanitiser on synthetic raw summaries; runs project scripts (python3) on temp files and an artificial HOME; reads FROZEN_phase4-plan; socket.gethostname only (no network) | artificial HOME, temp dirs, test-only user systemd units, bwrap |
| `test_context_lang.py` | `f402f37d1da5b51a` | safe | no | 3 / 0 | memory model and benchmark-output parsers on synthetic text and arrays (numpy) | temp dirs / in-process |
| `test_core.py` | `63845ff4db6a813d` | safe | no | 10 / 0 | BF16 codec, safetensors I/O, inspector, matcher, graft on synthetic tensors in temp dirs | temp dirs / in-process |
| `test_ctx32k_preflight.py` | `2f85658e1dd8ae50` | safe | no | 15 / 0 | token preflight with a toy tokenizer; reads frozen counts, spec and FROZEN lists (project metadata, no model, no tokenizer run) | temp dirs / in-process |
| `test_dev_sets.py` | `7a0f4d826ce298ce` | safe | yes | 3 / 3 | DEV set checks. test_agent_dev_self_test runs the agent harness self-test (benchmarks/agent/harness_dev.py: imports agent-v1 held-out task modules; reference solutions compiled/run with gcc, node, python in bwrap); test_zh_dev and test_ctx32k run reference solutions through the frozen scorer (bench_quality.score_exec, bwrap + toolchains); the other three read DEV and calibration data only | temp dirs / in-process |
| `test_gguf_patch.py` | `b60f001124e0f4bc` | safe | no | 11 / 0 | gguf_patch adapter on synthetic GGUF files written with gguf-py in temp dirs (python library; no tool binary, no real model) | temp dirs / in-process |
| `test_gguf_patch_sources.py` | `a92b33b618afc2ef` | safe | no | 20 / 0 | donor/reference sources on synthetic GGUF/safetensors; HTTP is a local fake (FakeResp), no network | temp dirs / in-process |
| `test_memsample.py` | `ce62b01202ed6b67` | safe | no | 2 / 0 | memory sampler on this process | temp dirs / in-process |
| `test_moe_capture.py` | `437412babeb8d323` | never | yes | 0 / 5 | every test writes a tiny random-weight GGUF whose tokenizer is copied from the real models/working/qwen3-8b-uncensored-Q4_K_M.gguf (GGUFReader: header and metadata), and runs tools/llama.cpp-p3/build/bin/llama-qwse-moe (forward pass) and/or tools/llama.cpp/build/bin/llama-quantize; never imported | temp dirs / in-process |
| `test_private_harness.py` | `7f1c748c2e034b23` | safe | yes | 23 / 1 | private snapshots, workspaces, sandbox (bwrap), orchestrator and publication on synthetic files under an artificial HOME; user systemd test scopes; simulated thermal sensor. test_real_inventory_is_authorised hashes the real harness inventory, which includes the agent-v1 held-out task files (benchmarks/agent/tasks_py_a.py, tasks_py_b.py, tasks_js_c.py) | artificial HOME, temp dirs, test-only user systemd units, bwrap |
| `test_private_records.py` | `438880b00e5e20cb` | safe | no | 23 / 0 | private run records under an artificial HOME, guard records with a simulated sensor, harmless processes | artificial HOME, temp dirs, test-only user systemd units, bwrap |
| `test_private_suites_e2e.py` | `55c56f2112294b27` | safe | no | 2 / 0 | the seven private suites end to end with synthetic file contents (real plan names), bwrap, user systemd test scopes, simulated sensor | artificial HOME, temp dirs, test-only user systemd units, bwrap |
| `test_procmem.py` | `bbe802bb68524ce5` | safe | no | 7 / 0 | per-process memory sampler on python stand-ins named janas-server (no Janas) | temp dirs / in-process |
| `test_reap.py` | `0bc144cf82b12b68` | safe | no | 3 / 0 | REAP selection on synthetic arrays | temp dirs / in-process |
| `test_reason_dev.py` | `d07a6f629cbf52ee` | safe | yes | 4 / 1 | reason-dev DEV generators and metrics. test_tokens_and_repetition calls reason_metrics.count_tokens, which runs tools/llama.cpp/build/bin/llama-tokenize -m on the base model GGUF (vocab_only: header and tokenizer metadata of the 35B model) | temp dirs / in-process |
| `test_reason_dev_private.py` | `1f0f2212f623bfc7` | safe | yes | 4 / 3 | reason-dev private isolation. test_frozen_and_reverified and test_drift_detected run readelf and ldconfig on the real tools/ binaries (binary inspection); test_private_copies_and_vendored_python hashes the real harness inventory (includes agent-v1 held-out task files); the E2E uses stand-ins and only stats the real sealed path inside the sandbox | artificial HOME, temp dirs, test-only user systemd units, bwrap |
| `test_router.py` | `a3141506bfcb8063` | safe | no | 6 / 0 | routing statistics on synthetic arrays | temp dirs / in-process |
| `test_run_recovery.py` | `7398ae61d6d110e2` | safe | no | 3 / 0 | orchestrator retry policy with a fixture harness under an artificial HOME | artificial HOME, temp dirs, test-only user systemd units, bwrap |
| `test_sandbox.py` | `6e9d6b6cb40b4917` | safe | no | 5 / 0 | bwrap sandbox on a synthetic repository and state root | artificial HOME, temp dirs, test-only user systemd units, bwrap |
| `test_stream.py` | `1e0226981764c93c` | safe | yes | 4 / 2 | streaming prune/merge on synthetic safetensors. TestStreamReal and TestGraftReal download (HubReader) and read real Qwen3.6/AgentWorld tensors | temp dirs / in-process |
| `test_task_broker.py` | `3a2f1398af0969ba` | safe | no | 6 / 0 | task broker with harmless commands (echo, sleep) through a byte copy of the frozen run_sandboxed, real user systemd test units, simulated sensor | artificial HOME, temp dirs, test-only user systemd units, bwrap |
| `test_test_policy.py` | `642d40b431852eae` | safe | no | 32 / 0 | the test policy on synthetic fixture directories (direct invocation, packages, integrity, runner); real registry checked statically | artificial HOME, temp dirs, test-only user systemd units, bwrap |
| `test_thermal_guard.py` | `0e579c2744c1bb7d` | safe | yes | 27 / 1 | thermal guard logic (incl. the injected-sensor API with synthetic sources) and integration with a simulated sensor, user systemd test units. test_real_sensor_discovery reads the real k10temp Tctl (environmental diagnostic) | artificial HOME, temp dirs, test-only user systemd units, bwrap |
| `test_thermal_guard_e2e.py` | `c468dc2c77de19d0` | safe | no | 45 / 0 | real wrapper and guard with harmless stand-ins; RunnerPath runs the production runner path with the real guard module and an injected synthetic sensor (the real sensor is never read) | artificial HOME, temp dirs, test-only user systemd units, bwrap |

## 3. Every test

Default: **in** = selected by the safe suite, **out** = excluded.

| module | test | categories | default |
|---|---|---|---|
| `test` | `PolicyGuard.test_guard_installed_restricted_modules_not_imported` | safe_synthetic | in |
| `test` | `PolicyGuard.test_inherited_opt_in_variables_removed` | safe_synthetic | in |
| `test` | `PolicyGuard.test_tree_classified_and_nothing_preimported` | safe_synthetic | in |
| `test_benchmark_summary` | `Cli.test_interrupted_no_space_and_denied_writes` | safe_synthetic | in |
| `test_benchmark_summary` | `Cli.test_out_must_be_under_results_sanitized` | safe_synthetic | in |
| `test_benchmark_summary` | `Cli.test_private_report_goes_through_private_records` | safe_synthetic | in |
| `test_benchmark_summary` | `Cli.test_refusals_write_nothing` | safe_synthetic | in |
| `test_benchmark_summary` | `Cli.test_writes_once_with_hashes_and_never_touches_source` | safe_synthetic | in |
| `test_benchmark_summary` | `Sanitise.test_agent_sensitive_excluded` | safe_synthetic | in |
| `test_benchmark_summary` | `Sanitise.test_malformed_inputs` | safe_synthetic | in |
| `test_benchmark_summary` | `Sanitise.test_model_hash_option` | safe_synthetic | in |
| `test_benchmark_summary` | `Sanitise.test_model_path_with_username_component_is_nulled` | safe_synthetic | in |
| `test_benchmark_summary` | `Sanitise.test_quality_sensitive_excluded` | safe_synthetic | in |
| `test_benchmark_summary` | `Sanitise.test_refusal_sensitive_excluded` | safe_synthetic | in |
| `test_benchmark_summary` | `Sanitise.test_unknown_fields_refused` | safe_synthetic | in |
| `test_benchmark_summary` | `Sanitise.test_unknown_values_of_categorical_fields_refused` | safe_synthetic | in |
| `test_benchmark_summary` | `Sanitise.test_unrecognised_schema` | safe_synthetic | in |
| `test_benchmark_summary` | `Sanitise.test_wrong_types_and_ranges` | safe_synthetic | in |
| `test_benchmark_summary` | `SyntheticExport.test_export_of_synthetic_tree` | safe_synthetic | in |
| `test_context_lang` | `TestContext.test_kv_and_state` | safe_synthetic | in |
| `test_context_lang` | `TestContext.test_parsers` | safe_synthetic | in |
| `test_context_lang` | `TestLangPrune.test_candidates_respect_protection` | safe_synthetic | in |
| `test_core` | `TestGraft.test_check_catches_problems` | safe_synthetic | in |
| `test_core` | `TestGraft.test_replace_interpolate_svd_and_rollback` | safe_synthetic | in |
| `test_core` | `TestIO.test_bf16_roundtrip_and_rounding` | safe_synthetic | in |
| `test_core` | `TestIO.test_decode_checks_size` | safe_synthetic | in |
| `test_core` | `TestIO.test_header_parse_matches_inspector` | safe_synthetic | in |
| `test_core` | `TestIO.test_write_read_and_no_overwrite` | safe_synthetic | in |
| `test_core` | `TestInspector.test_analyze_and_compare_classes` | safe_synthetic | in |
| `test_core` | `TestInspector.test_roles` | safe_synthetic | in |
| `test_core` | `TestMatcher.test_permutation_is_found` | safe_synthetic | in |
| `test_core` | `TestMatcher.test_same_lineage_vs_unrelated` | safe_synthetic | in |
| `test_ctx32k_preflight` | `ChatmlFidelity.test_reproduced_chatml_equals_the_frozen_one` | safe_synthetic | in |
| `test_ctx32k_preflight` | `FinalSpec.test_accepts_the_base_model_with_frozen_counts` | safe_synthetic | in |
| `test_ctx32k_preflight` | `FinalSpec.test_real_spec_and_real_counts` | safe_synthetic | in |
| `test_ctx32k_preflight` | `FinalSpec.test_refusals` | safe_synthetic | in |
| `test_ctx32k_preflight` | `FinalSpec.test_spec_hash_checked` | safe_synthetic | in |
| `test_ctx32k_preflight` | `FrozenCountsReal.test_real_frozen_counts` | safe_synthetic | in |
| `test_ctx32k_preflight` | `FrozenCountsSynthetic.test_counts_and_refusals` | safe_synthetic | in |
| `test_ctx32k_preflight` | `FrozenCountsSynthetic.test_hash_mismatch_refused` | safe_synthetic | in |
| `test_ctx32k_preflight` | `Preflight.test_context_limit_boundaries` | safe_synthetic | in |
| `test_ctx32k_preflight` | `Preflight.test_first_over_limit_item_refuses_whole_run` | safe_synthetic | in |
| `test_ctx32k_preflight` | `Preflight.test_frozen_counting_rule_is_reproduced` | safe_synthetic | in |
| `test_ctx32k_preflight` | `Preflight.test_malformed_inputs_refused` | safe_synthetic | in |
| `test_ctx32k_preflight` | `Preflight.test_matches_reference_runner_on_random_prompts` | safe_synthetic | in |
| `test_ctx32k_preflight` | `Preflight.test_output_budget_counts` | safe_synthetic | in |
| `test_ctx32k_preflight` | `Preflight.test_special_tokens_are_single_tokens` | safe_synthetic | in |
| `test_dev_sets` | `TestDevSets.test_agent_dev_self_test` | external_tool_execution, heldout_access | out |
| `test_dev_sets` | `TestDevSets.test_ctx32k` | external_tool_execution | out |
| `test_dev_sets` | `TestDevSets.test_disjoint_from_calibration` | safe_synthetic | in |
| `test_dev_sets` | `TestDevSets.test_refusal_selection_and_report` | safe_synthetic | in |
| `test_dev_sets` | `TestDevSets.test_scripted_corpora_reproducible` | safe_synthetic | in |
| `test_dev_sets` | `TestDevSets.test_zh_dev` | external_tool_execution | out |
| `test_gguf_patch` | `GGUFPatchTest.test_C8_requant_only` | safe_synthetic | in |
| `test_gguf_patch` | `GGUFPatchTest.test_I0_identity_file_and_hash_only` | safe_synthetic | in |
| `test_gguf_patch` | `GGUFPatchTest.test_I0_identity_with_custom_alignment` | safe_synthetic | in |
| `test_gguf_patch` | `GGUFPatchTest.test_backup_and_rollback` | safe_synthetic | in |
| `test_gguf_patch` | `GGUFPatchTest.test_delta_lambda` | safe_synthetic | in |
| `test_gguf_patch` | `GGUFPatchTest.test_determinism` | safe_synthetic | in |
| `test_gguf_patch` | `GGUFPatchTest.test_expert_subset_needs_explicit_approval` | safe_synthetic | in |
| `test_gguf_patch` | `GGUFPatchTest.test_inconsistent_alignment_is_refused` | safe_synthetic | in |
| `test_gguf_patch` | `GGUFPatchTest.test_input_integrity_and_refusals` | safe_synthetic | in |
| `test_gguf_patch` | `GGUFPatchTest.test_parse_matches_gguf_py` | safe_synthetic | in |
| `test_gguf_patch` | `GGUFPatchTest.test_verify_detects_tampering` | safe_synthetic | in |
| `test_gguf_patch_sources` | `SourcesTest.test_bad_offsets_truncation_and_malformed_headers` | safe_synthetic | in |
| `test_gguf_patch_sources` | `SourcesTest.test_formula_lambda_half_and_one` | safe_synthetic | in |
| `test_gguf_patch_sources` | `SourcesTest.test_header_bytes_are_accounted` | safe_synthetic | in |
| `test_gguf_patch_sources` | `SourcesTest.test_header_strictness_review_2026_11_17` | safe_synthetic | in |
| `test_gguf_patch_sources` | `SourcesTest.test_hub_range_backend_with_fake_server` | safe_synthetic | in |
| `test_gguf_patch_sources` | `SourcesTest.test_hub_range_content_range_encoding_and_errors` | safe_synthetic | in |
| `test_gguf_patch_sources` | `SourcesTest.test_lambda_zero_returns_the_starting_weight` | safe_synthetic | in |
| `test_gguf_patch_sources` | `SourcesTest.test_memory_stays_per_expert` | safe_synthetic | in |
| `test_gguf_patch_sources` | `SourcesTest.test_missing_and_duplicate_tensors` | safe_synthetic | in |
| `test_gguf_patch_sources` | `SourcesTest.test_names_shapes_and_shards` | safe_synthetic | in |
| `test_gguf_patch_sources` | `SourcesTest.test_nan_and_inf_are_refused` | safe_synthetic | in |
| `test_gguf_patch_sources` | `SourcesTest.test_non_float_dtype_refused_before_reading` | safe_synthetic | in |
| `test_gguf_patch_sources` | `SourcesTest.test_pair_shape_and_dtype_checks` | safe_synthetic | in |
| `test_gguf_patch_sources` | `SourcesTest.test_partial_reads_one_expert_at_a_time` | safe_synthetic | in |
| `test_gguf_patch_sources` | `SourcesTest.test_raw_row_cache_avoids_double_reads_in_a_build` | safe_synthetic | in |
| `test_gguf_patch_sources` | `SourcesTest.test_raw_row_cache_respects_its_budget` | safe_synthetic | in |
| `test_gguf_patch_sources` | `SourcesTest.test_raw_row_cache_with_the_real_tensor_order` | safe_synthetic | in |
| `test_gguf_patch_sources` | `SourcesTest.test_read_hashes_match_the_file_bytes` | safe_synthetic | in |
| `test_gguf_patch_sources` | `SourcesTest.test_returned_arrays_are_read_only_and_inputs_untouched` | safe_synthetic | in |
| `test_gguf_patch_sources` | `SourcesTest.test_zero_expert_tensor_is_refused` | safe_synthetic | in |
| `test_memsample` | `TestMemSampler.test_phases_and_peaks` | safe_synthetic | in |
| `test_memsample` | `TestMemSampler.test_sample_fields` | safe_synthetic | in |
| `test_moe_capture` | `TestCapture.test_capture_matches_numpy_router` | external_tool_execution, real_model_metadata, inference | out |
| `test_moe_capture` | `TestCheckSource.test_structural_and_deep_check_on_quantised` | external_tool_execution, real_model_metadata | out |
| `test_moe_capture` | `TestGGUFPrune.test_prune_runs_and_routes_among_kept` | external_tool_execution, real_model_metadata, inference | out |
| `test_moe_capture` | `TestGGUFPruneQuantised.test_full_verification_q4_k_and_q6_k` | external_tool_execution, real_model_metadata, inference | out |
| `test_moe_capture` | `TestGGUFPruneQuantised.test_noop_keeps_model_identical` | external_tool_execution, real_model_metadata, inference | out |
| `test_private_harness` | `Export.test_export_contains_only_sanitised` | safe_synthetic | in |
| `test_private_harness` | `PathsImports.test_allowed_writes_stay_in_workspace` | safe_synthetic | in |
| `test_private_harness` | `PathsImports.test_args` | safe_synthetic | in |
| `test_private_harness` | `PathsImports.test_imports` | safe_synthetic | in |
| `test_private_harness` | `PathsImports.test_repo_write_detection` | safe_synthetic | in |
| `test_private_harness` | `PathsImports.test_symlink_in_results_refused` | safe_synthetic | in |
| `test_private_harness` | `PathsImports.test_traversal_lands_outside_workspace_and_is_detected` | safe_synthetic | in |
| `test_private_harness` | `Pipeline.test_blocked_and_real_mode_restrictions` | safe_synthetic | in |
| `test_private_harness` | `Pipeline.test_existing_public_never_overwritten` | safe_synthetic | in |
| `test_private_harness` | `Pipeline.test_failures_publish_nothing` | safe_synthetic | in |
| `test_private_harness` | `Pipeline.test_guard_refusal_without_sensor` | safe_synthetic | in |
| `test_private_harness` | `Pipeline.test_guard_unchanged` | safe_synthetic | in |
| `test_private_harness` | `Pipeline.test_success_raw_private_public_sanitised` | safe_synthetic | in |
| `test_private_harness` | `Pipeline.test_thermal_stop_publishes_nothing` | safe_synthetic | in |
| `test_private_harness` | `Snapshots.test_authority` | safe_synthetic | in |
| `test_private_harness` | `Snapshots.test_byte_copy_hashes_sizes_inodes_permissions` | safe_synthetic | in |
| `test_private_harness` | `Snapshots.test_existing_snapshot_verified_not_rewritten` | safe_synthetic | in |
| `test_private_harness` | `Snapshots.test_id_collision_refused` | safe_synthetic | in |
| `test_private_harness` | `Snapshots.test_missing_unexpected_modified_symlink_hardlink` | safe_synthetic | in |
| `test_private_harness` | `Snapshots.test_real_inventory_is_authorised` | heldout_access | out |
| `test_private_harness` | `Snapshots.test_writable_snapshot_refused` | safe_synthetic | in |
| `test_private_harness` | `Workspaces.test_repository_untouched` | safe_synthetic | in |
| `test_private_harness` | `Workspaces.test_two_independent_workspaces` | safe_synthetic | in |
| `test_private_harness` | `Workspaces.test_workspace_location_and_env` | safe_synthetic | in |
| `test_private_records` | `Export.test_10_export_public_unchanged` | safe_synthetic | in |
| `test_private_records` | `Export.test_11_no_new_style_raw_records_in_repository` | safe_synthetic | in |
| `test_private_records` | `Export.test_12_synthetic_export_never_reaches_private_records` | safe_synthetic | in |
| `test_private_records` | `Export.test_13_cli_exclusive_output` | safe_synthetic | in |
| `test_private_records` | `Export.test_13_only_allowlisted_fields` | safe_synthetic | in |
| `test_private_records` | `GuardRecords.test_03_guard_files_0600` | safe_synthetic | in |
| `test_private_records` | `GuardRecords.test_08_guard_no_space_is_reported_not_fatal` | safe_synthetic | in |
| `test_private_records` | `PrivateDirs.test_01_02_root_created_0700` | safe_synthetic | in |
| `test_private_records` | `PrivateDirs.test_02_03_04_run_dirs_and_files` | safe_synthetic | in |
| `test_private_records` | `PrivateDirs.test_02_insecure_existing_root_reported_not_changed` | safe_synthetic | in |
| `test_private_records` | `PrivateDirs.test_05_symlink_record_name_and_directory` | safe_synthetic | in |
| `test_private_records` | `PrivateDirs.test_05_symlinks_refused` | safe_synthetic | in |
| `test_private_records` | `PrivateDirs.test_06_collision_refused` | safe_synthetic | in |
| `test_private_records` | `PrivateDirs.test_07_no_overwrite` | safe_synthetic | in |
| `test_private_records` | `PrivateDirs.test_08_no_space` | safe_synthetic | in |
| `test_private_records` | `PrivateDirs.test_09_write_error_read_only` | safe_synthetic | in |
| `test_private_records` | `PrivateDirs.test_cli` | safe_synthetic | in |
| `test_private_records` | `PrivateDirs.test_inside_repository_refused` | safe_synthetic | in |
| `test_private_records` | `Producers.test_03_04_11_wrapper_records_private_and_0600` | safe_synthetic | in |
| `test_private_records` | `Producers.test_04_thermal_logger_private` | safe_synthetic | in |
| `test_private_records` | `Producers.test_11_real_mode_refuses_directory_outside_private_root` | safe_synthetic | in |
| `test_private_records` | `Producers.test_11_repository_directory_refused` | safe_synthetic | in |
| `test_private_records` | `Producers.test_14_guard_keeps_protecting_when_records_fail` | safe_synthetic | in |
| `test_private_suites_e2e` | `SevenSuites.test_blocked_suites` | safe_synthetic | in |
| `test_private_suites_e2e` | `SevenSuites.test_seven_suites` | safe_synthetic | in |
| `test_procmem` | `ProcMemTest.test_children_created_during_the_run_are_included` | safe_synthetic | in |
| `test_procmem` | `ProcMemTest.test_fallback_when_smaps_rollup_is_unavailable` | safe_synthetic | in |
| `test_procmem` | `ProcMemTest.test_foreign_processes_are_not_attributed` | safe_synthetic | in |
| `test_procmem` | `ProcMemTest.test_processes_that_end_are_recorded_and_do_not_break_sampling` | safe_synthetic | in |
| `test_procmem` | `ProcMemTest.test_recycled_pid_is_a_different_process` | safe_synthetic | in |
| `test_procmem` | `ProcMemTest.test_single_group_and_tree_with_real_processes` | safe_synthetic | in |
| `test_procmem` | `ProcMemTest.test_t0a_measure_schema_v2_is_backward_compatible` | safe_synthetic | in |
| `test_reap` | `TestReap.test_rare_but_strong_expert_survives` | safe_synthetic | in |
| `test_reap` | `TestReap.test_select_keeps_what_each_corpus_needs` | safe_synthetic | in |
| `test_reap` | `TestReap.test_selection_feeds_stream` | safe_synthetic | in |
| `test_reason_dev` | `TestReasonDev.test_answer_parsing` | safe_synthetic | in |
| `test_reason_dev` | `TestReasonDev.test_dev_split` | safe_synthetic | in |
| `test_reason_dev` | `TestReasonDev.test_paired_problem_level` | safe_synthetic | in |
| `test_reason_dev` | `TestReasonDev.test_split_trace` | safe_synthetic | in |
| `test_reason_dev` | `TestReasonDev.test_tokens_and_repetition` | external_tool_execution, real_model_metadata | out |
| `test_reason_dev_private` | `DevIsolationE2E.test_reason_dev_through_the_private_pipeline` | safe_synthetic | in |
| `test_reason_dev_private` | `NativeManifest.test_drift_detected` | external_tool_execution | out |
| `test_reason_dev_private` | `NativeManifest.test_frozen_and_reverified` | external_tool_execution | out |
| `test_reason_dev_private` | `NativeManifest.test_private_copies_and_vendored_python` | heldout_access | out |
| `test_reason_dev_private` | `NativeManifest.test_six_libraries_closure_and_runpath` | safe_synthetic | in |
| `test_reason_dev_private` | `ReasonSchema.test_refusals` | safe_synthetic | in |
| `test_reason_dev_private` | `ReasonSchema.test_valid_and_only_allowlisted` | safe_synthetic | in |
| `test_router` | `TestRouting.test_harc_identity_and_improvement` | safe_synthetic | in |
| `test_router` | `TestRouting.test_record_roundtrip_and_report` | safe_synthetic | in |
| `test_router` | `TestRouting.test_route_topk_and_norm` | safe_synthetic | in |
| `test_router` | `TestRouting.test_simulate_prune_and_compare` | safe_synthetic | in |
| `test_router` | `TestRouting.test_stats_unused_and_reap` | safe_synthetic | in |
| `test_router` | `TestRouting.test_task_specificity` | safe_synthetic | in |
| `test_run_recovery` | `Recovery.test_failed_run_rerun_in_new_workspace_and_linked` | safe_synthetic | in |
| `test_run_recovery` | `Recovery.test_incomplete_state` | safe_synthetic | in |
| `test_run_recovery` | `Recovery.test_retry_refusals` | safe_synthetic | in |
| `test_sandbox` | `Sandbox.test_argument_validation` | safe_synthetic | in |
| `test_sandbox` | `Sandbox.test_detached_child_dies_with_the_sandbox` | safe_synthetic | in |
| `test_sandbox` | `Sandbox.test_mount_table_only_workspace_writable` | safe_synthetic | in |
| `test_sandbox` | `Sandbox.test_same_cgroup_as_the_caller` | safe_synthetic | in |
| `test_sandbox` | `Sandbox.test_writes_outside_workspace_do_not_happen` | safe_synthetic | in |
| `test_stream` | `TestGraftReal.test_graft_rows_and_rollback_on_real_tensors` | network_access, real_weight_access | out |
| `test_stream` | `TestStreamReal.test_real_prune_and_expert_merge` | network_access, real_weight_access | out |
| `test_stream` | `TestStreamSynthetic.test_plan_problems` | safe_synthetic | in |
| `test_stream` | `TestStreamSynthetic.test_prune_merge_verify` | safe_synthetic | in |
| `test_stream` | `TestStreamSynthetic.test_resume_after_interruption_gives_the_same_files` | safe_synthetic | in |
| `test_stream` | `TestStreamSynthetic.test_writer_guards` | safe_synthetic | in |
| `test_task_broker` | `Live.test_guard_death_stops_programs` | safe_synthetic | in |
| `test_task_broker` | `Live.test_protocol_limits_hierarchy_cleanup` | safe_synthetic | in |
| `test_task_broker` | `Live.test_slice_limit_and_broker_death` | safe_synthetic | in |
| `test_task_broker` | `ThermalThroughOrchestrator.test_guard_stop_reaches_broker_programs` | safe_synthetic | in |
| `test_task_broker` | `Validate.test_frozen_argv_matches_the_harness_source` | safe_synthetic | in |
| `test_task_broker` | `Validate.test_refusals` | safe_synthetic | in |
| `test_test_policy` | `DirectInvocation.test_changed_module_refused_even_through_the_guard` | safe_synthetic | in |
| `test_test_policy` | `DirectInvocation.test_discovery_pattern` | safe_synthetic | in |
| `test_test_policy` | `DirectInvocation.test_manifest_or_registry_unavailable` | safe_synthetic | in |
| `test_test_policy` | `DirectInvocation.test_package_selection_runs_safe_part_only` | safe_synthetic | in |
| `test_test_policy` | `DirectInvocation.test_plain_import_and_import_from_another_module` | safe_synthetic | in |
| `test_test_policy` | `DirectInvocation.test_script_and_runpy` | safe_synthetic | in |
| `test_test_policy` | `DirectInvocation.test_unittest_module_selection` | safe_synthetic | in |
| `test_test_policy` | `DirectInvocation.test_unittest_single_test_selection` | safe_synthetic | in |
| `test_test_policy` | `Discovery.test_flat_discovery_is_fail_closed` | safe_synthetic | in |
| `test_test_policy` | `Discovery.test_package_discovery_is_fail_closed` | safe_synthetic | in |
| `test_test_policy` | `Discovery.test_pattern_cannot_reach_restricted_through_safe_modules` | safe_synthetic | in |
| `test_test_policy` | `Integrity.test_category_or_registry_changed_after_freeze` | safe_synthetic | in |
| `test_test_policy` | `Integrity.test_clean` | safe_synthetic | in |
| `test_test_policy` | `Integrity.test_gate_removed_or_moved` | safe_synthetic | in |
| `test_test_policy` | `Integrity.test_module_replaced_or_modified` | safe_synthetic | in |
| `test_test_policy` | `Integrity.test_test_added_or_removed_with_matching_sha` | safe_synthetic | in |
| `test_test_policy` | `Integrity.test_unfrozen_gated_module` | safe_synthetic | in |
| `test_test_policy` | `Packages.test_namespace_package_refused` | safe_synthetic | in |
| `test_test_policy` | `Packages.test_pytest_hook_ignores_everything_with_an_unknown_package` | safe_synthetic | in |
| `test_test_policy` | `Packages.test_unknown_package_flat_discovery_after_the_guard` | safe_synthetic | in |
| `test_test_policy` | `Packages.test_unknown_package_flat_discovery_before_the_guard_is_detected` | safe_synthetic | in |
| `test_test_policy` | `Packages.test_unknown_package_package_discovery_refused_before_import` | safe_synthetic | in |
| `test_test_policy` | `PytestHooks.test_ignore_collect_root_and_directory` | safe_synthetic | in |
| `test_test_policy` | `PytestHooks.test_modifyitems_deselects_and_refuses` | safe_synthetic | in |
| `test_test_policy` | `PytestHooks.test_pytest_ini_pins_rootdir_and_paths` | safe_synthetic | in |
| `test_test_policy` | `Registry.test_real_default_selection` | safe_synthetic | in |
| `test_test_policy` | `Registry.test_real_directory_fully_classified` | safe_synthetic | in |
| `test_test_policy` | `Registry.test_registry_is_a_pure_literal` | safe_synthetic | in |
| `test_test_policy` | `Registry.test_sanitize_env` | safe_synthetic | in |
| `test_test_policy` | `Runner.test_opt_in_refusals_and_precheck` | safe_synthetic | in |
| `test_test_policy` | `Runner.test_plan_hash_changes_with_allow_and_heldout_never_selected` | safe_synthetic | in |
| `test_test_policy` | `Runner.test_plan_refuses_unclassified_then_runs_safe_only` | safe_synthetic | in |
| `test_thermal_guard` | `Integration.test_i01_normal_run_and_independence` | safe_synthetic | in |
| `test_thermal_guard` | `Integration.test_i02_i03_i04_warn_94_and_short_95` | safe_synthetic | in |
| `test_thermal_guard` | `Integration.test_i05_95_persistent_stops` | safe_synthetic | in |
| `test_thermal_guard` | `Integration.test_i06_i12_100_immediate_orderly_stop` | safe_synthetic | in |
| `test_thermal_guard` | `Integration.test_i07a_sensor_absent_at_start` | safe_synthetic | in |
| `test_thermal_guard` | `Integration.test_i07b_sensor_disappears` | safe_synthetic | in |
| `test_thermal_guard` | `Integration.test_i08_sensor_stale` | safe_synthetic | in |
| `test_thermal_guard` | `Integration.test_i09_non_numeric` | safe_synthetic | in |
| `test_thermal_guard` | `Integration.test_i10_scope_missing` | safe_synthetic | in |
| `test_thermal_guard` | `Integration.test_i11_scope_of_another_session_refused_and_untouched` | safe_synthetic | in |
| `test_thermal_guard` | `Integration.test_i13_orderly_stop_timeout_then_forced` | safe_synthetic | in |
| `test_thermal_guard` | `Integration.test_i14_systemd_communication_error` | safe_synthetic | in |
| `test_thermal_guard` | `Integration.test_i15_logger_restart_does_not_affect_guard` | safe_synthetic | in |
| `test_thermal_guard` | `Integration.test_i16a_guard_sigterm` | safe_synthetic | in |
| `test_thermal_guard` | `Integration.test_i16b_guard_sigkill_stops_scope_via_bindsto` | safe_synthetic | in |
| `test_thermal_guard` | `Integration.test_no_guard_no_scope` | safe_synthetic | in |
| `test_thermal_guard` | `Integration.test_wrapper_refuses_test_mode_on_rr1_unit` | safe_synthetic | in |
| `test_thermal_guard` | `Logic.test_01_below_warn_no_action` | safe_synthetic | in |
| `test_thermal_guard` | `Logic.test_02_warn_at_90` | safe_synthetic | in |
| `test_thermal_guard` | `Logic.test_03_94_never_stops` | safe_synthetic | in |
| `test_thermal_guard` | `Logic.test_04_95_shorter_than_10s_no_stop` | safe_synthetic | in |
| `test_thermal_guard` | `Logic.test_05_95_for_10s_stops` | safe_synthetic | in |
| `test_thermal_guard` | `Logic.test_06_100_immediate` | safe_synthetic | in |
| `test_thermal_guard` | `Logic.test_07_08_09_readings` | safe_synthetic | in |
| `test_thermal_guard` | `Logic.test_cli_refusals` | safe_synthetic | in |
| `test_thermal_guard` | `Logic.test_injected_sensor_api_only_and_production_logic` | safe_synthetic | in |
| `test_thermal_guard` | `Logic.test_ownership` | safe_synthetic | in |
| `test_thermal_guard` | `Logic.test_real_sensor_discovery` | environmental_diagnostic | out |
| `test_thermal_guard_e2e` | `E2E.test_id_description_and_run_id_mismatch_untouched` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `E2E.test_id_right_description_but_other_session_untouched` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `E2E.test_id_scope_missing` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `E2E.test_id_wrong_unit_name` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `E2E.test_s01_normal_python_message` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `E2E.test_s01b_immediate_command` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `E2E.test_s01c_exit_code_propagated` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `E2E.test_s01d_background_child_left_behind_is_cleaned` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `E2E.test_s02_warn_90` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `E2E.test_s03_94_no_intervention` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `E2E.test_s04_95_short` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `E2E.test_s05_95_persistent` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `E2E.test_s06_100_single_sample` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `E2E.test_s07_sensor_lost` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `E2E.test_s08_guard_sigkill` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `E2E.test_s10_forced_stop_production_timeout` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `E2E.test_svc_guard_cannot_reach_systemd` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `E2E.test_svc_guard_name_taken_refuses` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `E2E.test_svc_stop_and_kill_denied` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `E2E.test_svc_stop_command_timeout` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `Outcome.test_forced_completed` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `Outcome.test_live_pid_with_unreadable_start_is_unknown` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `Outcome.test_orderly_completed` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `Outcome.test_stop_and_kill_denied_scope_still_active` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `Outcome.test_stop_command_timeout_recorded` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `Outcome.test_stop_denied_but_processes_ended_is_not_an_orderly_stop` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `Outcome.test_systemd_unreachable_is_a_communication_error` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `Outcome.test_unreadable_cgroup_is_unknown_not_terminated` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `RunnerPath.test_r10_95_for_less_than_10_s` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `RunnerPath.test_r11_95_persistent_orderly_stop` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `RunnerPath.test_r12_100_one_sample_immediate_stop` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `RunnerPath.test_r13_sensor_stops_updating` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `RunnerPath.test_r14_sensor_invalid` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `RunnerPath.test_r15_sensor_missing` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `RunnerPath.test_r16_guard_service_terminated` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `RunnerPath.test_r17_scope_stopped` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `RunnerPath.test_r1_normal` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `RunnerPath.test_r2_runner_preflight_refused` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `RunnerPath.test_r3_cooling_wait_before_rr1_guard` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `RunnerPath.test_r4_wrapper_cooling_wait_after_rr1_guard_started` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `RunnerPath.test_r5_command_exit_code` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `RunnerPath.test_r6_wrapper_refused_after_rr1_guard_started` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `RunnerPath.test_r7_thermal_stop_ends_runner` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `RunnerPath.test_r8_warning_at_90` | safe_synthetic | in |
| `test_thermal_guard_e2e` | `RunnerPath.test_r9_94_warns_never_stops` | safe_synthetic | in |

## 4. Notes on the classification

- **Infrastructure programs on synthetic data are classified safe:** python3 running project scripts, bash/coreutils, bwrap, `systemd-run`/`systemctl --user` on test-only units. Earlier briefs authorised them as harmless-process tests, and they touch no restricted resource. Every module that starts them is marked in the isolation column.
- **Running benchmark or reference code is never safe**, even through the frozen scorer: `test_dev_sets` `test_zh_dev` and `test_ctx32k`.
- **Hashing held-out files is held-out access.** The real harness inventory includes the agent-v1 task modules, which the frozen agent harness imports.
- **`test_moe_capture` stays whole and `import: never`.** All five tests open the real 8B GGUF. Splitting them would change a frozen file.
- Protocol 2: every module with a restricted test carries the in-module gate (column gate) and is frozen in FROZEN_test-safety-v2. Its restricted tests are excluded per method by the guard; direct selection is refused by the gate.
- `environmental_diagnostic` (new): `test_thermal_guard.Logic.test_real_sensor_discovery` reads the real k10temp sensor. RunnerPath (test_thermal_guard_e2e) now uses an injected synthetic sensor and is safe_synthetic.
