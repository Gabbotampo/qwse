# Phase 4 — Test safety v3: notes for the public copy (2026-11-21)

These notes accompany the public copy of test safety v3. PHASE4_TEST_SAFETY_V3 and
PHASE4_TEST_SAFETY_V3_FINAL_VERIFICATION are not modified.

## 1. Raw metadata kept private

**Not part of the public copy:** the raw Hub and GitHub metadata collected for the lineage audits.
- `analysis/phase4/agentworld_lineage/hub_metadata/` (2026-11-17);
- `analysis/phase4/agentworld_lineage/hub_metadata_20261121/`;
- `analysis/phase4/agentworld_lineage/channels_20261121/`.

These are API dumps, model-card copies, commit lists and discussion listings. They contain user and author names
that the documentation does not need. They are kept unchanged in the private tree with their `SHA256SUMS`.

**Corrections and changes for the public copy:**
- PHASE4_TEST_SAFETY_V3_FINAL_VERIFICATION §1 says the exporter would publish these JSON files. **For this public
  copy they are excluded.**
- PHASE4_AGENTWORLD_LINEAGE_AUDIT_V2 cites them as its sources. The facts drawn from them are stated in that report
  itself.
- The 2026-11-17 directory was published earlier. It is no longer part of the public tree from this copy on.

## 2. Test-safety manifest v3

`FROZEN_test-safety-v3.sha256` sits at the root of the private tree. The exporter does not publish root manifests,
so its content is reproduced here (sha256 of the manifest file
`489aa54bf49cc3d51d95a349fb8fdad7891abb28d1ea146bd21cb3f36daf5c0a`):

```
# FROZEN test-safety-v3 — QWSE Phase 4 test safety, protocol 2, registry version 3
# created 2026-11-21; docs/phase4/PHASE4_TEST_SAFETY_V3.md. Earlier manifests unchanged (FROZEN_test-safety-v2 kept as is; superseded here):
# FROZEN_phase4-plan (test_moe_capture, test_stream, test_dev_sets v1) and FROZEN_reason-dev-v1 (test_reason_dev v1)
# are superseded for those test files by this manifest. Check: grep -v '^#' FROZEN_test-safety-v3.sha256 | sha256sum -c
# phase4/tests/test_dev_sets.py: category=protected test module (in-module gate); restricted: external_tool_execution, heldout_access; import safe; protocol=2; registry=3
# phase4/tests/test_moe_capture.py: category=protected test module (in-module gate); restricted: external_tool_execution, inference, real_model_metadata; import never; protocol=2; registry=3
# phase4/tests/test_private_harness.py: category=protected test module (in-module gate); restricted: heldout_access; import safe; protocol=2; registry=3
# phase4/tests/test_reason_dev.py: category=protected test module (in-module gate); restricted: external_tool_execution, real_model_metadata; import safe; protocol=2; registry=3
# phase4/tests/test_reason_dev_private.py: category=protected test module (in-module gate); restricted: external_tool_execution, heldout_access; import safe; protocol=2; registry=3
# phase4/tests/test_stream.py: category=protected test module (in-module gate); restricted: network_access, real_weight_access; import safe; protocol=2; registry=3
# phase4/tests/test_thermal_guard.py: category=protected test module (in-module gate); restricted: environmental_diagnostic; import safe; protocol=2; registry=3
# phase4/tests/_test_registry.py: category=registry; protocol=2; registry=3
# phase4/tests/_qwse_test_policy.py: category=policy and guard; protocol=2; registry=3
# phase4/tests/test.py: category=entry point: flat unittest discovery; protocol=2; registry=3
# phase4/tests/__init__.py: category=entry point: package unittest discovery; protocol=2; registry=3
# phase4/tests/conftest.py: category=entry point: pytest (directory); protocol=2; registry=3
# conftest.py: category=entry point: pytest (root); protocol=2; registry=3
# pytest.ini: category=entry point: pytest rootdir; protocol=2; registry=3
# scripts/run_safe_tests.sh: category=entry point: official command (python3 -I); protocol=2; registry=3
# phase4/tests/test_test_policy.py: category=selector, package and integrity tests (safe_synthetic); protocol=2; registry=3
# phase4/tests/test_thermal_guard_e2e.py: category=RunnerPath with injected synthetic sensor (safe_synthetic); protocol=2; registry=3
# scripts/thermal_guard.py: category=thermal guard with the API-only injectable sensor (thresholds unchanged); protocol=2; registry=3
7a0f4d826ce298ce8f413d1a9114a6318f689b1dfae65b8eaeb7cfb947f12386  phase4/tests/test_dev_sets.py
437412babeb8d323b47b0fa48d8bdda79399455830a6d9a0892ea4df5ed3a6aa  phase4/tests/test_moe_capture.py
7f1c748c2e034b23bead161453105e7714a76162d04a4145cc4fde30df4cfa93  phase4/tests/test_private_harness.py
d07a6f629cbf52ee9b11b2294623be217113a60712b7b05bfaf69ab04639902d  phase4/tests/test_reason_dev.py
1f0f2212f623bfc79f4796a3f57ff83aacc5fc7fd4e6e23d368effeb55983d51  phase4/tests/test_reason_dev_private.py
1e0226981764c93c3bf9b09f45aba6f58911a1f580995c2b9745f7ace0299ee2  phase4/tests/test_stream.py
0e579c2744c1bb7da8af45b945f32003430d94c5036ef70e4798559bdf77d88f  phase4/tests/test_thermal_guard.py
2b6073ad9b88f3a6678cdecb2e8def444c2de2e6251a0beb316b126774a5b984  phase4/tests/_test_registry.py
3dbcf772363c583554e7591a3600cc9a865a56133466f1d21c11a14109b0f6ce  phase4/tests/_qwse_test_policy.py
4f6521f0aae15ab781abd3b58a8f5642f05debec1c3f565b2f5e80f056b490fb  phase4/tests/test.py
631e916ed52e53dfdf6fddb5065c00910e689a117f46638a157caaed079580cf  phase4/tests/__init__.py
0b4b1f0a37f499e09abfb3b170d905361b32cf3d10ae169b930c3524580a1742  phase4/tests/conftest.py
1e818622bcfced37ba56357a872daf69d2f5dcaee6cce3e3495fcefea836d7b1  conftest.py
8014b1c5c4f1b06a74d0b312adb70ab9220879ac821eb44f41fd9189cfc4ea3c  pytest.ini
7212d4c77e00aacb36710fd3943769706d0cc5e7915784e2bf65ffaa2e2e2232  scripts/run_safe_tests.sh
6b5d95727822e8e3a092bd0a53566a0e76a4130f72d4cde8a2acf46e8fe0af07  phase4/tests/test_test_policy.py
c468dc2c77de19d036ca830a6bfc4a814a80a201b3974c82cb1e800eb633b2ba  phase4/tests/test_thermal_guard_e2e.py
c1ba00a7b1d6785dad3b90d790fcd2c0f43b6e4a37d115ee1c277f39f5b7c6fc  scripts/thermal_guard.py
```

**Without this file at the repository root, the policy refuses (fail-closed).**
- `scripts/run_safe_tests.sh` and the seven protected test modules refuse to run with "safety manifest unavailable".
- To run the safe suite from the public copy, save the block above as `FROZEN_test-safety-v3.sha256` at the root.
  Then check it with `grep -v '^#' FROZEN_test-safety-v3.sha256 | sha256sum -c`.

## 3. Lineage requests

The drafted questions to the Qwen team and to the Qwen-AgentWorld authors are not part of the public copy. They
have not been sent.
