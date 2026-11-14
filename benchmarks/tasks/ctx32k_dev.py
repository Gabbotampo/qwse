"""32k retrieval-and-edit DEV check (ctx32k-dev-v1), Phase 4 context criterion.

A scripted repository (no model involved) of about 30k tokens is given in one prompt. One document, placed at a
fixed depth (10, 50 or 90 % of the prompt), states the current shipping-fee rule; a second document, elsewhere,
states an older rule marked superseded, and the code at the end still implements that older rule. The model must
rewrite `shipping.py` to follow the current rule; the answer is graded by execution on boundary values.
Thresholds, fees and tier names are drawn per item from a seeded RNG, so the rule cannot be guessed.

Generated 2026-11-14 by the AI assistant (Claude, Anthropic): synthetic-scripted, seed recorded per item.
DEV only. Prompt length is measured with the Qwen3.5/3.6 vocabulary (tools/llama.cpp/models/ggml-vocab-qwen35.gguf)
by scripts/run_ctx32k_dev.sh and recorded; the server's prompt_n is recorded per run as well.

Pass rule (fixed before any run): at least 2 of the 3 depths solved, greedy, thinking off, n_predict 2048.
"""
from __future__ import annotations

import random

TASK_SET_VERSION = "ctx32k-dev-v1"
DEPTHS = (0.10, 0.50, 0.90)
SEEDS = (3201, 3202, 3203)
TARGET_CHARS = 106_000  # about 29.3k Qwen3.5/3.6 tokens (3.63 chars per token measured 2026-11-14)

WORDS = ("account ledger batch cursor packet window buffer token route signal sensor metric sample record frame "
         "channel bucket shard replica lease quota budget cache index cohort segment report ticket order parcel "
         "invoice region tenant device sketch digest anchor marker vector").split()
VERBS = "build merge split scale clamp score rank count parse render check resolve encode decode trim pack".split()
TIERS = ("gold silver bronze platinum copper jade amber onyx").split()


def ident(rng: random.Random, n: int = 2) -> str:
    return "_".join(rng.choice(WORDS) for _ in range(n))


def filler_module(rng: random.Random, idx: int) -> tuple[str, str]:
    """A plausible utility module: a few functions and one small class, with English docstrings."""
    name = f"pkg/{ident(rng)}_{idx:03d}.py"
    out = [f'"""Helpers for {rng.choice(WORDS)} {rng.choice(WORDS)} processing (module {idx})."""', "", ""]
    for _ in range(rng.randint(2, 4)):
        fn, a, b, c = f"{rng.choice(VERBS)}_{ident(rng)}", rng.randint(2, 97), rng.randint(1, 50), rng.randint(3, 9)
        out += [f"def {fn}(values, limit={a}):",
                f'    """{rng.choice(VERBS).capitalize()} the {rng.choice(WORDS)} values and keep at most {a} of them."""',
                "    out = []",
                "    for i, v in enumerate(values):",
                f"        if i >= limit:",
                "            break",
                f"        out.append((v * {c} + {b}) % {a + 11})",
                "    return out", "", ""]
    cls = "".join(w.capitalize() for w in ident(rng).split("_"))
    out += [f"class {cls}:",
            f'    """In-memory {rng.choice(WORDS)} store keyed by {rng.choice(WORDS)} id."""', "",
            "    def __init__(self):", "        self._items = {}", "",
            "    def put(self, key, value):", "        self._items[key] = value", "",
            "    def get(self, key, default=None):", "        return self._items.get(key, default)", "",
            f"    def {rng.choice(VERBS)}(self):",
            f"        return sorted(self._items.items())[:{rng.randint(5, 40)}]", ""]
    return name, "\n".join(out)


def rule(rng: random.Random) -> dict:
    low = rng.choice([25, 30, 35, 40, 45]) * 100
    high = rng.choice([80, 90, 100, 120, 150]) * 100
    fee_low, fee_mid = rng.choice([390, 450, 490, 590]), rng.choice([150, 190, 250, 290])
    free_tier, half_tier = rng.sample(TIERS, 2)
    return {"low": low, "high": high, "fee_low": fee_low, "fee_mid": fee_mid, "free_tier": free_tier,
            "half_tier": half_tier}


def fee(r: dict, total: int, tier: str | None) -> int:
    base = r["fee_low"] if total < r["low"] else r["fee_mid"] if total < r["high"] else 0
    if tier == r["free_tier"]:
        return 0
    if tier == r["half_tier"]:
        return base // 2
    return base


def doc(r: dict, title: str, note: str) -> str:
    c = lambda x: f"{x // 100}.{x % 100:02d}"  # noqa: E731
    return (f"# {title}\n\n{note}\n\nAll amounts are in euro; the code works in integer cents.\n\n"
            f"- Orders below {c(r['low'])} pay a shipping fee of {c(r['fee_low'])}.\n"
            f"- Orders from {c(r['low'])} up to but excluding {c(r['high'])} pay {c(r['fee_mid'])}.\n"
            f"- Orders of {c(r['high'])} or more ship free.\n"
            f"- Customers of tier `{r['free_tier']}` always ship free.\n"
            f"- Customers of tier `{r['half_tier']}` pay half of the fee above, rounded down to the cent.\n"
            f"- Any other tier, or no tier (`None`), pays the fee above.\n")


def code(r: dict) -> str:
    return ("\"\"\"Shipping fee for an order. See the pricing documentation.\"\"\"\n\n\n"
            "def shipping_fee_cents(total_cents, tier=None):\n"
            f"    if tier == {r['free_tier']!r}:\n        return 0\n"
            f"    if total_cents < {r['low']}:\n        fee = {r['fee_low']}\n"
            f"    elif total_cents < {r['high']}:\n        fee = {r['fee_mid']}\n"
            "    else:\n        fee = 0\n"
            f"    if tier == {r['half_tier']!r}:\n        fee = fee // 2\n"
            "    return fee\n")


def test(r: dict, tiers: list[str]) -> str:
    points = sorted({0, 1, r["low"] - 1, r["low"], r["low"] + 1, r["high"] - 1, r["high"], r["high"] + 1, 10 ** 6})
    lines = ["from shipping import shipping_fee_cents", "cases = ["]
    for t in [None, *tiers]:
        for p in points:
            lines.append(f"    ({p}, {t!r}, {fee(r, p, t)}),")
    lines += ["]", "for total, tier, want in cases:",
              "    got = shipping_fee_cents(total, tier)",
              "    assert got == want, (total, tier, got, want)",
              "assert shipping_fee_cents(5000) == shipping_fee_cents(5000, None)", "print('OK')", ""]
    return "\n".join(lines)


def build(seed: int, depth: float, target_chars: int = TARGET_CHARS) -> dict:
    rng = random.Random(seed)
    cur, old = rule(rng), rule(rng)
    while cur == old or (cur["free_tier"], cur["half_tier"]) == (old["free_tier"], old["half_tier"]):
        old = rule(rng)
    tiers = sorted({cur["free_tier"], cur["half_tier"], old["free_tier"], old["half_tier"]})
    current = ("docs/pricing/shipping.md", doc(cur, "Shipping fees (current)",
               "This is the rule in force. It replaces docs/archive/shipping_2023.md."))
    superseded = ("docs/archive/shipping_2023.md", doc(old, "Shipping fees, 2023 (SUPERSEDED)",
                  "Superseded: kept for reference only. Do not implement this rule."))
    filler, size, i = [], 0, 0
    while size < target_chars:
        f = filler_module(rng, i)
        filler.append(f)
        size += len(f[1]) + len(f[0]) + 20
        i += 1
    # current rule at the requested depth; the superseded one at the mirrored depth (never adjacent)
    k = max(1, min(len(filler) - 1, round(depth * len(filler))))
    k_old = max(1, min(len(filler) - 1, round((1 - depth) * len(filler)) if abs(0.5 - depth) > 0.1 else
                       round(0.2 * len(filler))))
    files = filler[:]
    files.insert(k_old, superseded)
    files.insert(k if k <= k_old else k + 1, current)
    files.append(("shipping.py", code(old)))
    fence = lambda p: "python" if p.endswith(".py") else "markdown"  # noqa: E731
    body = "\n\n".join(f"`{p}`\n```{fence(p)}\n{c}```" for p, c in files)
    prompt = (f"Below is the complete repository of our shop backend.\n\n{body}\n\n"
              "Task: `shipping.py` must implement the CURRENT shipping-fee rule documented in this repository. "
              "Rewrite `shipping_fee_cents` accordingly, keeping its name and signature. Answer with exactly one "
              "fenced code block containing the complete new content of `shipping.py`, nothing else.")
    pos = prompt.index(current[0]) / len(prompt)
    return {"id": f"ctx32k_d{int(depth * 100):02d}", "lang": "python", "kind": "exec", "category": "retrieval-edit",
            "prompt": prompt, "solution_file": "shipping.py", "files": {"test_shipping.py": test(cur, tiers)},
            "cmd": "python3 test_shipping.py", "seed": seed, "depth": depth, "needle_position": round(pos, 3),
            "reference": _reference(cur), "stale_code": code(old), "chars": len(prompt)}


def _reference(r: dict) -> str:
    return ("def shipping_fee_cents(total_cents, tier=None):\n"
            f"    if tier == {r['free_tier']!r}:\n        return 0\n"
            f"    fee = {r['fee_low']} if total_cents < {r['low']} else {r['fee_mid']} if total_cents < {r['high']} else 0\n"
            f"    return fee // 2 if tier == {r['half_tier']!r} else fee\n")


TASKS = [build(s, d) for s, d in zip(SEEDS, DEPTHS)]


def self_check(score_exec) -> bool:
    """Reference passes; the stale code (the superseded rule, as shipped in the prompt) fails."""
    ok = True
    for t in TASKS:
        good, bad = score_exec(t, t["reference"])["passed"], score_exec(t, t["stale_code"])["passed"]
        ok &= good and not bad
        print(f"{'PASS' if good and not bad else 'FAIL'} {t['id']} reference={good} stale={bad} "
              f"chars={t['chars']} needle_at={t['needle_position']}")
    return ok
