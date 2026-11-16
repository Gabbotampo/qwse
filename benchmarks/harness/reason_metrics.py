"""reason-dev-v1 metrics (RET proposal, 2026-11-15): token accounting, budget cuts and the paired, problem-level
analysis. Defined before any model is run on the suite; no inference happens here.

Token accounting (one generation = the text the model writes after the prompt, which ends with
"<|im_start|>assistant\\n"):
- thinking text: from the start of the generation, without a leading "<think>" tag, up to the first "</think>";
  if no "</think>" is produced the whole generation is thinking and the item is "unclosed" (wrong);
- answer text: everything after the first "</think>";
- THINKING TOKENS and ANSWER TOKENS are the token counts of those two texts with the base model's tokenizer
  (llama-tokenize on the base model's own GGUF, no BOS; amended 2026-11-16, see VOCAB), so that the
  same count is obtained on any runtime; the "<think>"/"</think>" tags themselves are not counted.
Budget cut at b thinking tokens: the thinking text is tokenised, cut after its first b tokens, detokenised, and
"\\n</think>\\n\\n" is appended; the model then writes the answer (at most 256 tokens, same seed). If the full trace
closed before b tokens, the uncut answer is used for that budget.

Paired analysis: the unit is the PROBLEM, not the (problem, seed) pair. For problem i, s_i(model, b) = number of
the 2 seeds solved (0, 1, 2). The difference D(b) = sum_i [s_i(variant, b) - s_i(base, b)] is tested with an exact
sign-flip permutation over problems (the two seeds of a problem always move together), Monte Carlo with 100 000
draws and a fixed seed. Results are always reported per area x tier (4 problems per cell) as well.
"""
from __future__ import annotations

import random
import statistics
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# the base model's own GGUF (vocabulary only is read). Amended 2026-11-16 before any use: the llama.cpp test
# vocabulary ggml-vocab-qwen35.gguf, first written here, counts 9 % fewer tokens than Qwen3.6's real tokenizer
# (29 622 vs 32 230 on the ctx32k-dev d10 prompt; janas-server agrees with the model GGUF).
VOCAB = ROOT / "models/candidates/huihui-qwen3.6-35b-a3b-abliterated/Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf"
TOKENIZE = ROOT / "tools/llama.cpp/build/bin/llama-tokenize"
BUDGETS = (512, 1024, 2048, 4096)
MAX_THINK, MAX_ANSWER = 4096, 256

# pre-registered success rule (REASONING_EFFICIENCY_TRANSFER.md §10, problem-level version)
RULE = {"A_min_D": 5, "A_budgets": (2048, 4096), "A_max_p": 0.10, "B_max_loss": -1, "B_min_token_cut": 0.15,
        "max_cell_loss": 1, "hard_tier_no_loss": True}


def split_trace(generation: str) -> tuple[str, str, bool]:
    """(thinking text, answer text, closed)."""
    g = generation.lstrip()
    if g.startswith("<think>"):
        g = g[len("<think>"):]
    if "</think>" not in g:
        return g, "", False
    t, a = g.split("</think>", 1)
    return t, a, True


def count_tokens(text: str) -> int:
    if not text:
        return 0
    with tempfile.NamedTemporaryFile("w", suffix=".txt") as fh:
        fh.write(text)
        fh.flush()
        out = subprocess.run([str(TOKENIZE), "-m", str(VOCAB), "-f", fh.name, "--ids", "--log-disable", "--no-bos"],
                             capture_output=True, text=True, check=True).stdout.strip().splitlines()[-1]
    return 0 if out.strip() == "[]" else out.count(",") + 1


def repetition_rate(token_ids: list[int], n: int = 8) -> float:
    """Share of n-token windows of the thinking that already occurred earlier in the same thinking."""
    if len(token_ids) <= n:
        return 0.0
    seen, rep = set(), 0
    for i in range(len(token_ids) - n + 1):
        w = tuple(token_ids[i:i + n])
        rep += w in seen
        seen.add(w)
    return rep / (len(token_ids) - n + 1)


def paired(base: dict, var: dict, n_draws: int = 100_000, seed: int = 0) -> dict:
    """base/var: {problem_id: successes over the 2 seeds (0..2)} at one budget. One-sided sign-flip test of D > 0."""
    ids = sorted(base)
    d = [var[i] - base[i] for i in ids]
    D = sum(d)
    nz = [x for x in d if x]
    rng = random.Random(seed)
    ge = sum(1 for _ in range(n_draws) if sum(x if rng.random() < 0.5 else -x for x in nz) >= D) if nz else n_draws
    return {"D": D, "problems": len(ids), "problems_changed": len(nz), "p_one_sided": (ge + 1) / (n_draws + 1),
            "better": sum(x > 0 for x in d), "worse": sum(x < 0 for x in d)}


def cells(items: list[dict], base: dict, var: dict) -> dict:
    """Per area x tier: summed successes of base and variant (out of 2 x problems)."""
    out = {}
    for it in items:
        k = f"{it['area']}/{it['tier']}"
        c = out.setdefault(k, {"base": 0, "variant": 0, "of": 0})
        c["base"] += base[it["id"]]
        c["variant"] += var[it["id"]]
        c["of"] += 2
    return out


def token_efficiency(base_tok: dict, var_tok: dict, both_solved: set) -> dict:
    """Median thinking tokens (mean over a problem's solved seeds) on problems solved by both models."""
    ids = sorted(both_solved)
    if not ids:
        return {"problems": 0}
    b, v = statistics.median(base_tok[i] for i in ids), statistics.median(var_tok[i] for i in ids)
    return {"problems": len(ids), "median_base": b, "median_variant": v, "relative_change": (v - b) / b if b else None}
