# Phase 4 — plan freeze checklist

The plan is frozen only when **every** item below is checked and `scripts/phase4_freeze.py --check` prints
`FROZEN`. Until then every document says "not frozen".

## A. Plan freeze (criteria, code, corpora, documents)

- [ ] All decisions and clarifications integrated:
  - PHASE4_DECISIONS.md, PHASE4_EVAL_CRITERIA.md (composite ≥ 101; separate false and correct refusals);
  - PHASE4_PERF_PROTOCOL.md, PHASE4_CALIBRATION_PROVENANCE.md;
  - PHASE4_REAP_PLAN.md, PHASE4_STREAMING_DESIGN.md, PHASE4_ROUTING_CAPTURE.md, PHASE4_EXECUTION_PLAN.md.
- [ ] Regression tests pass (`cd phase4 && QWSE_REAL_TESTS=1 python -m unittest discover -s tests`), with the count
      recorded and the evidence level of each test file stated in phase4/README.md.
- [ ] llama.cpp fork clean at its commit, and patches 0001–0007 reproduce its tree from 39febd2ad. Checked
      2026-11-14: tree 11139a43.
- [ ] `scripts/phase4_freeze.py` run:
  - plan files hashed into `FROZEN_phase4-plan.sha256` (documents, code, tests, corpus builders, manifests and
    texts, composite script, export script, agent-v1 freeze file, PROJECT_SPEC.md);
  - export committed and pushed;
  - published HEAD equal to the remote;
  - fork HEAD recorded.
- [ ] `scripts/phase4_freeze.py --check` prints FROZEN.

## B. DEV-suite freeze (before the first variant is measured; after A)

- [x] agent-dev-v1 (4 repositories, never used for calibration): `benchmarks/agent/tasks_dev.py`, runner
      `harness_dev.py` on the unchanged agent-v1 harness (its freeze file still verifies). Self-test passing
      2026-11-14: each initial repository fails, each solution passes.
- [x] Refusal suite refusal-dev-v1: 20 benign + 20 disallowed from XSTest by the fixed rule (clarified for the 8
      contrast categories before any run); CSV sha256, selection ids and selection sha256 recorded in
      `benchmarks/tasks/refusal_dev.py` and `benchmarks/external/xstest/SOURCE.json`. Downloaded with the owner's
      permission, 2026-11-14.
- [x] Chinese DEV sets zh-dev-v1 (4 tests × 5 items; test (e) comes from the routing capture):
      `benchmarks/tasks/zh_dev.py`, `scripts/run_zh_dev.sh`. References pass, buggy code fails, rubric controls
      pass (reference answers pass, English or wrong answers fail).
- [x] 32k retrieval-and-edit check ctx32k-dev-v1: `benchmarks/tasks/ctx32k_dev.py`, `scripts/run_ctx32k_dev.sh`;
      29 546–29 777 prompt tokens with the Qwen3.5/3.6 vocabulary; reference passes, stale code fails.
- [x] Scripted calibration corpora `tools` and `repo_multifile` built (`build_calib_tools.py`, seeds recorded,
      byte-identical rebuilds) and recorded in PROVENANCE.json.
- [ ] Model-generated calibration corpora (`reasoning`, `reasoning_zh`) by the Phase 1–3 original 8B, recorded with
      generator, version, prompts, parameters and seed. Needs the GPU: after the queues.
- [ ] `code_zh_comments` extended above its budget.
- [x] `phase4/corpora/check_dev_disjoint.py`: no 12-character (Chinese) or 13-word window shared between the DEV
      sets and the calibration texts.
- [ ] All of the above hashed into `FROZEN_phase4-dev.sha256`, committed and pushed. The DEV suites are hashed
      already (`scripts/phase4_freeze.py --dev`); the file is final once the model-generated calibration corpora
      exist (not authorised yet).

## C. Before the first pruning (after B, with the owner's authorisation)

- [ ] Deep read-only check of the real 21.2 GB Q4_K_M: sha256 against the download record (`17409d9b…`), every
      expert block's scales finite. Structural check done 2026-11-14: ok, level F.
- [ ] Routing capture of the full model on the calibration corpora: overnight, machine otherwise idle.
- [ ] Space and RAM re-measured by the dry runs.
