#!/usr/bin/env python3
"""ctx32k-dev-v2 token preflight, separated from the benchmark run (Phase 4, 2026-11-21; DESIGN, equivalence with
the frozen runner NOT demonstrated: docs/phase4/PHASE4_CTX32K_TOKEN_PREFLIGHT_DESIGN.md).

The frozen scripts/run_ctx32k_dev_v2.sh, before running bench_quality, does for every item t of ctx32k_dev_v2.TASKS:
    n = <commas + 1 on the last stdout line of> llama-tokenize -m <base GGUF> -f <chatml(t["prompt"])> --ids --no-bos
    assert n + 2048 <= 32768
    out[t["id"]] = {"tokens_with_template": n, "chars", "needle_position", "seed"}   -> ctx32k_v2_tokens.json
That needs the weights file (the tokenizer is read from the GGUF). This module reproduces exactly that logic with
an injectable token counter, so the decision can be taken outside the sandboxed harness:

  * preflight(items, serialize, count)           the frozen decision and record, for any counter
  * count_from_tokenize_stdout(stdout)           the frozen script's own counting rule (bug-compatible)
  * FrozenCounts                                 a counter backed by the frozen official counts
                                                 (results/ctx32k_v2_token_counts_official.json, hash-checked against
                                                 FROZEN_ctx32k-dev-v2.sha256): valid only for the frozen item ids and
                                                 only if the tokenizer is the one those counts came from - the reason
                                                 equivalence is not claimed.
Never reads a model file. Malformed input is refused, never estimated.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

CTX_MAX = 32768          # frozen
BUDGET = 2048            # frozen (n_predict reserved)
REPO = Path(__file__).resolve().parents[1]
FROZEN_LIST = REPO / "FROZEN_ctx32k-dev-v2.sha256"
OFFICIAL = "results/ctx32k_v2_token_counts_official.json"


class PreflightError(Exception):
    pass


class PreflightRefused(PreflightError):
    """The frozen runner's assertion n + 2048 <= 32768 would fail: the run must not start."""


def count_from_tokenize_stdout(stdout: str) -> int:
    """The frozen script's rule: last non-empty line, number of commas + 1 (an empty list therefore counts 1)."""
    if not isinstance(stdout, str) or not stdout.strip():
        raise PreflightError("tokenizer output empty")
    return stdout.strip().splitlines()[-1].count(",") + 1


def preflight(items, serialize, count, ctx_max: int = CTX_MAX, budget: int = BUDGET) -> dict:
    """Frozen decision for every item, in order; the first item over the limit refuses the whole run (like the
    frozen assert, which stops at the first failure). Returns the record the frozen script writes."""
    if not isinstance(ctx_max, int) or not isinstance(budget, int) or ctx_max <= 0 or budget < 0:
        raise PreflightError("bad limits")
    out, seen = {}, set()
    if not isinstance(items, (list, tuple)) or not items:
        raise PreflightError("no items")
    for t in items:
        if not isinstance(t, dict):
            raise PreflightError("item is not an object")
        for k in ("id", "prompt", "chars", "needle_position", "seed"):
            if k not in t:
                raise PreflightError(f"item lacks {k!r}")
        if not isinstance(t["id"], str) or not t["id"] or t["id"] in seen:
            raise PreflightError("bad or duplicate item id")
        if not isinstance(t["prompt"], str):
            raise PreflightError(f"{t['id']}: prompt is not text")
        seen.add(t["id"])
        n = count(t["id"], serialize(t["prompt"]))
        if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
            raise PreflightError(f"{t['id']}: invalid token count")
        if not n + budget <= ctx_max:
            raise PreflightRefused(f"{t['id']}: {n} + {budget} > {ctx_max}")
        out[t["id"]] = {"tokens_with_template": n, "chars": t["chars"], "needle_position": t["needle_position"],
                        "seed": t["seed"]}
    return out


class FrozenCounts:
    """Counter from the frozen official counts. Refuses unless the counts file matches its frozen hash, the item is
    recorded with identical_string true and sent_tokens == official_template_tokens."""

    def __init__(self, path: Path | None = None, frozen_list: Path | None = None, rel: str = OFFICIAL):
        path = path or REPO / rel
        frozen_list = frozen_list or FROZEN_LIST
        want = None
        for line in frozen_list.read_text().splitlines():
            parts = line.split(None, 1)
            if len(parts) == 2 and parts[1].strip() == rel:
                want = parts[0]
        raw = path.read_bytes()
        if want is None or hashlib.sha256(raw).hexdigest() != want:
            raise PreflightError("official counts file does not match its frozen hash")
        try:
            self.d = json.loads(raw)
        except ValueError:
            raise PreflightError("official counts file is not JSON") from None

    def __call__(self, item_id: str, serialized: str) -> int:
        r = self.d.get(item_id)
        if not isinstance(r, dict) or r.get("identical_string") is not True:
            raise PreflightError(f"{item_id}: no frozen count for an identical serialisation")
        n, m = r.get("sent_tokens"), r.get("official_template_tokens")
        if not isinstance(n, int) or isinstance(n, bool) or n != m:
            raise PreflightError(f"{item_id}: frozen counts inconsistent")
        return n
