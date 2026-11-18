# Phase 4 — audit of published commit 6f05112 (2026-11-18)

- **Owner's request (priority A):** establish exactly what commit `6f05112` published, since it also contained the
  smoke-test script and its result file by mistake.
- **Inspected:** `git show --stat --summary`, `git diff-tree`, `git ls-tree`, `git cat-file -t/-s/-p` on the
  repository's own blobs. The content was analysed programmatically; no tensor value was printed or copied here.
- **Repository:** `~/Progetti/qwse-public`, branch `main`, remote `origin = https://github.com/Gabbotampo/qwse.git`
  (private, export of QWSE); clean; `origin/main` = `18529cb` at the start of this audit.

## 1. Files in the commit

`6f0511214a10ae15887fb4e43917b2c3a0fd5612`, 2026-11-17 22:38:58 +0100:

| path | change | blob | size (bytes) | sha256 of the published content | content |
|---|---|---|---:|---|---|
| `analysis/phase4/t1_adapter_real_smoke.py` | added | `ebb4f975…` | 10 067 | `5f6dcd63…` | test script (Python source) |
| `analysis/phase4/t1_adapter_smoke/report.json` | added | `d4e5bff8…` | 8 200 | `02098d7a…` | smoke-test result: metadata and hashes |
| `docs/phase4/PHASE4_GGUF_PATCH_ADAPTER.md` | modified | `e17c9216…` → `51339b58…` | — | — | documentation (intended) |
| `phase4/qwse_p4/gguf_patch_sources.py` | modified | `af887f1e…` → `6881cf03…` | — | — | adapter code (intended) |
| `phase4/tests/test_gguf_patch_sources.py` | modified | `e4e82c4e…` → `003019f9…` | — | — | synthetic tests (intended) |

- The published sha256 values differ from the local files: script `14044e6c…`, report `5da0f4cb…`. The export step
  replaces local paths and the user name with placeholders (`$QWSE_DATA`), and nothing else.
- `analysis/phase4/t1_adapter_smoke/SELECTION.md` was **not** published by any commit: the export allowlist
  excludes it.

## 2. What `report.json` contains

Every leaf value was walked by a script:
- **types:** 82 strings, 78 integers, 31 booleans, 1 float;
- **numeric lists:** only pairs. These are byte ranges (`[start, end]` of the rows read) and matrix shapes such as
  `[512, 2048]`. There is no list longer than 2;
- **the one float:** `seconds` (run time);
- **integers:** HTTP statuses, byte counts, file sizes, memory figures, layer and expert indices;
- **strings:** 29 sha256 digests (raw-row hashes, decoded-array hashes, LFS oids), file and tensor names, revision
  ids, HTTP `Content-Range` and `Content-Length` values, CDN host names, dates;
- one local path, already replaced by `$QWSE_DATA/…`; the user name occurs 0 times;
- **credential-like content:** none. A search for token, authorization, bearer, `hf_…`, signature, `x-amz`,
  `expires=` and `key=` found nothing. No URL is stored: only host names, without query strings.
- **Tensor data:** none. No weight value, no decoded number and no raw byte sequence. The only reference to the
  weights is the sha256 of rows and of decoded arrays. A hash cannot be inverted into the weights.

The script `t1_adapter_real_smoke.py` is Python source: paths, revision ids, URLs of the public Hub `resolve`
endpoint without credentials, and checks. A search for credential patterns found none, and the user name occurs
0 times.

## 3. Classification

| category | present? |
|---|---|
| **A — code and metadata only, no weight values** | **yes**: both files |
| B — derived statistics or numbers, without reconstructible tensor parts | no. The report holds sizes and timings of the run, not statistics of the weights |
| C — tensor parts, or data from which weights can be rebuilt | **no** |
| D — credentials, tokens, confidential information | **no** |

- The weights concerned (Qwen3.6-35B-A3B and Qwen-AgentWorld-35B-A3B) are themselves public under Apache-2.0. Even
  so, no part of them is in the commit.

## 4. Consequences and actions

- **No exposure problem.** The mistake is organisational: the result file belongs to the next commit (`d08bdf7`),
  which published the report document. Content was not affected.
- Normal authorised publication can continue, as the owner's rule provides for categories A and B.
- No action on the remote is needed. History was not rewritten, and nothing was deleted or force-pushed.
- **Would need a separate authorisation** (not recommended, since nothing sensitive is present): removing or
  rewriting the commit in history.
