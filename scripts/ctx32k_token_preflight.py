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


# ------------------------------------------------------------------ base-model preflight (final spec, 2026-11-21)
SPEC_REL = "phase4/specs/ctx32k_preflight_v1.json"
SPEC_FROZEN = REPO / "FROZEN_ctx32k-preflight-v1.sha256"


def _frozen_hash(frozen_list: Path, rel: str) -> str | None:
    for line in frozen_list.read_text().splitlines():
        parts = line.split(None, 1)
        if len(parts) == 2 and not line.startswith("#") and parts[1].strip() == rel:
            return parts[0]
    return None


def load_spec(spec_path: Path | None = None, frozen_list: Path | None = None, rel: str = SPEC_REL) -> dict:
    """The frozen preflight spec (docs/phase4/PHASE4_CTX32K_PREFLIGHT_FINAL_SPEC.md), refused unless its hash matches."""
    spec_path, frozen_list = spec_path or REPO / rel, frozen_list or SPEC_FROZEN
    raw = spec_path.read_bytes()
    if _frozen_hash(frozen_list, rel) != hashlib.sha256(raw).hexdigest():
        raise PreflightError("preflight spec does not match its frozen hash")
    spec = json.loads(raw)
    if spec.get("schema") != "qwse-ctx32k-preflight/1":
        raise PreflightError("unknown preflight spec schema")
    return spec


def preflight_base(items, model_sha256: str, *, benchmark: str, ctx_max: int, budget: int, serialize,
                   spec: dict | None = None, counts=None) -> dict:
    """The ctx32k-dev-v2 token decision for the ORIGINAL BASE MODEL only, from the frozen counts.

    Refuses: a model whose full sha256 is not the recorded base hash (the caller computes it in an authorised run; this
    function never opens a model file), an unknown benchmark version, a context or budget other than the authorised
    ones, a different number of items or other ids, an item whose chars / needle position / seed differ from the frozen
    reference (prompt not matching), a counts file whose hash differs. Any other model needs the real tokenizer."""
    spec = spec or load_spec()
    if not isinstance(model_sha256, str) or model_sha256 != spec["model"]["sha256"]:
        raise PreflightRefused("model is not the recorded base model (sha256 differs)")
    if benchmark != spec["benchmark"]:
        raise PreflightRefused(f"unknown benchmark version {benchmark!r}")
    if ctx_max != spec["ctx_max"] or budget != spec["budget"]:
        raise PreflightRefused("context or output budget differs from the authorised configuration")
    if not isinstance(items, (list, tuple)):
        raise PreflightError("items must be a list")
    ids = [t.get("id") if isinstance(t, dict) else None for t in items]
    if len(ids) != len(set(ids)):
        raise PreflightError("duplicate item ids")
    if sorted(ids, key=str) != sorted(spec["items"]):
        raise PreflightRefused("items differ from the frozen set (missing, extra or renamed)")
    for t in items:
        ref = spec["items"][t["id"]]
        for k in ("chars", "needle_position", "seed"):
            if t.get(k) != ref[k]:
                raise PreflightRefused(f"{t['id']}: {k} differs from the frozen reference (prompt not matching)")
        if isinstance(t.get("prompt"), str) and len(t["prompt"]) != ref["chars"]:
            raise PreflightRefused(f"{t['id']}: prompt length differs from the frozen reference")
    counts = counts or FrozenCounts()
    out = preflight(list(items), serialize, counts, ctx_max=ctx_max, budget=budget)
    for k, v in out.items():
        if v["tokens_with_template"] != spec["items"][k]["tokens_with_template"]:
            raise PreflightRefused(f"{k}: frozen counts disagree with the spec")
    return out
