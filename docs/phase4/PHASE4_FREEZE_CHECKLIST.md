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

- [ ] agent-dev (4 calibration-free repositories), self-test passing.
- [ ] Refusal suite: 20 benign + 20 disallowed, selected from XSTest by the fixed rule, ids and file sha256 recorded.
      The download needs the owner's permission.
- [ ] Chinese DEV sets (5 tests × 5 items).
- [ ] 32k retrieval-and-edit check.
- [ ] Synthetic calibration corpora (reasoning, tools, repo_multifile) built and recorded in PROVENANCE.json with
      generator, version, prompts, parameters and seed.
- [ ] `code_zh_comments` extended above its budget.
- [ ] All of the above hashed into `FROZEN_phase4-dev.sha256`, committed and pushed.

## C. Before the first pruning (after B, with the owner's authorisation)

- [ ] Deep read-only check of the real 21.2 GB Q4_K_M: sha256 against the download record (`17409d9b…`), every
      expert block's scales finite. Structural check done 2026-11-14: ok, level F.
- [ ] Routing capture of the full model on the calibration corpora: overnight, machine otherwise idle.
- [ ] Space and RAM re-measured by the dry runs.
