# Phase 4 — Run recovery policy (2026-11-21)

**Rule: an interrupted or failed run is never resumed by changing its workspace.** It is kept whole, and a **full
re-run from a new workspace** of the same verified snapshot is linked to it. Nothing is merged and nothing deleted.

## 1. Native resume in the harnesses (static analysis)

| harness | native resume | per-item atomic writes | verdict |
|---|---|---|---|
| bench_quality | none: `summary.json` is written once at the end | no | full re-run only |
| bench_refusal | none | no | full re-run only |
| agent harness (agent-dev-24) | writes `summary.json` after every task (`write_json` = `Path.write_text`, not atomic). A separate `benchmarks/agent/resume.py` (agent-v1, not in FROZEN_agent-dev-24-v1) appends missing tasks to an existing summary **in the same results directory**. | no | not adopted: it would reuse the earlier workspace and merge partial results |
| reason-dev runner v2 | resumes from an existing `reason_dev.json`, skipping done (id, seed); rewrites the whole file with `write_text` after each attempt (not atomic) | no | not adopted, same reasons |

**Per-item resume** would need every condition below. Two fail for every harness: atomic per-item writes, and
resuming without touching the earlier workspace. **It is not implemented.**
- each item's result written atomically;
- the input identified by hash;
- the seed verifiable;
- the same budget and configuration;
- the same model and runner;
- verifiable output;
- a resume that changes neither scoring nor dataset;
- no possible double count.

## 2. Run states (`scripts/qwse_run_status.py RUN_ID`, read-only)

| state | meaning |
|---|---|
| `published` | pipeline exit 0: sanitised and published |
| `failed` | harness, sanitisation, isolation or usage error (exit 2, 20, 21, 23, 26–29) |
| `interrupted` | the thermal guard intervened or the run did not end cleanly (exit 24) |
| `refused` | the guard refused before the scope started (22), or the suite is blocked (30) |
| `records_incomplete` | a required record could not be written (25) |
| `incomplete` | private records exist but no final pipeline record: the orchestrator itself stopped |
| `unknown` | no records at all |

Each state carries `superseded_by` when a later run declared itself a retry of it.

**Lifecycle terms:**
- *completed*: the harness ended with 0;
- *sanitized*: the public document was validated;
- *published*: it was written. Only `published` carries a public summary.

An incomplete, failed or interrupted run never has a valid public summary: the orchestrator writes one only at the
end of a fully successful run.

## 3. Re-run procedure

1. Leave the earlier run as it is. Its workspace, raw files and private records are kept byte for byte, and never
   deleted automatically.
2. Run `rr1_private_suite.py <suite> <new run id> <tag> --retry-of=<earlier run id> -- <the same harness arguments>`.
   - Same dataset, seeds, configuration and model.
   - A **new workspace** from the same verified snapshot.
   - The thermal guard as always.
3. The orchestrator refuses a retry when the earlier run:
   - does not exist;
   - is already `published`;
   - is already superseded (a retry must name the latest attempt);
   - has the same id as the new run.
4. On acceptance it writes **one new record** in the earlier run's private directory,
   `<earlier>.superseded_by.json` (exclusive, never overwritten). The new run's `pipeline.json` carries
   `retry_of`. Nothing else of the earlier run changes.
5. The new run is complete in itself. Its public summary comes only from its own raw files: the input hash in its
   record is its own raw file's.

## 4. Tests (`phase4/tests/test_run_recovery.py`, synthetic, 3 tests)

- **Failed run, then re-run:**
  - the failed run (exit 23) is `failed` and has no public summary;
  - the retry (exit 0) is `published` with `retry_of`, while the earlier run becomes `failed` + `superseded_by`;
  - the earlier workspace is byte-identical, and its record directory differs only by the new link record;
  - different workspaces; the public summary's input hash is the new raw file's, which carries the new attempt's
    marker; one public summary only (no merge).
- **Refusals:** retry of a published run; of an unknown run; of an already superseded run; of itself.
- **States:** records without a final pipeline record → `incomplete`; no records → `unknown`.
