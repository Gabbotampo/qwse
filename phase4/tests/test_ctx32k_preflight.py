"""Tests of scripts/ctx32k_token_preflight.py with ARTIFICIAL tokenizers (known vocabulary, merge rules, special
tokens) and a synthetic reference runner that replays the frozen run_ctx32k_dev_v2.sh token block line by line.
No model file, no real tokenizer, no benchmark prompt. Equivalence with the real runner is NOT shown by these tests.

  cd phase4 && python -m unittest tests.test_ctx32k_preflight -v
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import random
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


pf = load("ctx32k_token_preflight_t", ROOT / "scripts" / "ctx32k_token_preflight.py")


def chatml(user: str) -> str:
    """The frozen common.chatml(user) with think=False (read from benchmarks/harness/common.py, reproduced)."""
    return f"<|im_start|>user\n{user}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"


class ToyBPE:
    """Artificial byte-pair tokenizer: special tokens are single tokens; other text starts as characters and the
    merges are applied in rank order."""

    def __init__(self, merges, specials):
        self.merges = {tuple(m): i for i, m in enumerate(merges)}
        self.specials = sorted(specials, key=len, reverse=True)

    def _bpe(self, word: str) -> list[str]:
        toks = list(word)
        while len(toks) > 1:
            pairs = [(self.merges.get((a, b), 1 << 30), i) for i, (a, b) in enumerate(zip(toks, toks[1:]))]
            rank, i = min(pairs)
            if rank == 1 << 30:
                break
            toks[i:i + 2] = [toks[i] + toks[i + 1]]
        return toks

    def encode(self, text: str) -> list[str]:
        out, i, buf = [], 0, ""
        while i < len(text):
            sp = next((s for s in self.specials if text.startswith(s, i)), None)
            if sp:
                if buf:
                    out += self._bpe(buf)
                    buf = ""
                out.append(sp)
                i += len(sp)
            else:
                buf += text[i]
                i += 1
        if buf:
            out += self._bpe(buf)
        return out

    def tokenize_stdout(self, text: str) -> str:
        """What a llama-tokenize style tool prints with --ids: log lines, then the id list on the last line."""
        ids = [hash(t) % 151643 for t in self.encode(text)]
        return "loading vocab...\nsome log line\n[" + ", ".join(str(x) for x in ids) + "]\n"


SPECIALS = ["<|im_start|>", "<|im_end|>", "<think>", "</think>"]
TOK = ToyBPE([("t", "h"), ("th", "e"), ("e", " "), ("a", "b"), ("ab", "c"), ("\n", "\n")], SPECIALS)


def reference_runner(items, tok, ctx=32768, budget=2048):
    """The frozen block, replayed: tokenize chatml(prompt), count commas + 1 on the last line, assert, record."""
    out = {}
    for t in items:
        stdout = tok.tokenize_stdout(chatml(t["prompt"]))
        n = stdout.strip().splitlines()[-1].count(",") + 1
        assert n + budget <= ctx, (t["id"], n)
        out[t["id"]] = {"tokens_with_template": n, "chars": t["chars"], "needle_position": t["needle_position"],
                        "seed": t["seed"]}
    return out


def items(prompts):
    return [{"id": f"syn_{i}", "prompt": p, "chars": len(p), "needle_position": 0.5, "seed": 3200 + i}
            for i, p in enumerate(prompts)]


def toy_count(item_id, text):
    return pf.count_from_tokenize_stdout(TOK.tokenize_stdout(text))


class Preflight(unittest.TestCase):
    def test_matches_reference_runner_on_random_prompts(self):
        rng = random.Random(7)
        alphabet = "the abc xyz\n\t éè中文 <>|"
        for _ in range(30):
            ps = ["".join(rng.choice(alphabet) for _ in range(rng.randint(0, 400))) for _ in range(rng.randint(1, 4))]
            self.assertEqual(pf.preflight(items(ps), chatml, toy_count), reference_runner(items(ps), TOK))

    def test_special_tokens_are_single_tokens(self):
        n = toy_count("x", chatml(""))
        # <|im_start|> "user" "\n" <|im_end|> "\n" <|im_start|> "assistant" "\n" <think> "\n\n" </think> "\n\n"
        self.assertEqual(TOK.encode(chatml(""))[:1], ["<|im_start|>"])
        self.assertEqual(n, len(TOK.encode(chatml(""))))
        self.assertEqual(toy_count("x", "<|im_end|>"), 1)

    def test_context_limit_boundaries(self):
        base = toy_count("x", chatml(""))
        fill = 100 - base
        exact = items(["q" * fill])                      # each 'q' is one token (no merge)
        self.assertEqual(pf.preflight(exact, chatml, toy_count, ctx_max=100 + 2048)["syn_0"]["tokens_with_template"], 100)
        with self.assertRaises(pf.PreflightRefused):
            pf.preflight(exact, chatml, toy_count, ctx_max=99 + 2048)
        with self.assertRaises(AssertionError):           # the reference runner refuses at the same point
            reference_runner(exact, TOK, ctx=99 + 2048)
        self.assertEqual(pf.preflight(exact, chatml, toy_count, ctx_max=100, budget=0)["syn_0"]["tokens_with_template"], 100)

    def test_output_budget_counts(self):
        ok = items(["q" * 10])
        n = toy_count("x", chatml("q" * 10))
        pf.preflight(ok, chatml, toy_count, ctx_max=n + 500, budget=500)
        with self.assertRaises(pf.PreflightRefused):
            pf.preflight(ok, chatml, toy_count, ctx_max=n + 500, budget=501)

    def test_first_over_limit_item_refuses_whole_run(self):
        its = items(["a", "q" * 5000, "b"])
        with self.assertRaisesRegex(pf.PreflightRefused, "syn_1"):
            pf.preflight(its, chatml, toy_count, ctx_max=3000, budget=0)

    def test_frozen_counting_rule_is_reproduced(self):
        self.assertEqual(pf.count_from_tokenize_stdout("log\n[1, 2, 3]\n"), 3)
        self.assertEqual(pf.count_from_tokenize_stdout("[]"), 1)          # the frozen rule's quirk, kept
        with self.assertRaises(pf.PreflightError):
            pf.count_from_tokenize_stdout("")

    def test_malformed_inputs_refused(self):
        good = items(["x"])
        bad = [[], "notalist", [1], [{**good[0], "prompt": 5}], [{k: v for k, v in good[0].items() if k != "seed"}],
               good + good]
        for b in bad:
            with self.assertRaises(pf.PreflightError, msg=repr(b)[:40]):
                pf.preflight(b, chatml, toy_count)
        for n in (0, -1, True, 1.5, "3"):
            with self.assertRaises(pf.PreflightError, msg=repr(n)):
                pf.preflight(good, chatml, lambda i, t, n=n: n)
        with self.assertRaises(pf.PreflightError):
            pf.preflight(good, chatml, toy_count, ctx_max=0)


class ChatmlFidelity(unittest.TestCase):
    def test_reproduced_chatml_equals_the_frozen_one(self):
        common = load("common_frozen_ro", ROOT / "benchmarks" / "harness" / "common.py")   # read-only import
        for u in ("", "hello", "a\nb <|im_end|>", "中文 " * 50):
            self.assertEqual(chatml(u), common.chatml(u))


class FrozenCountsSynthetic(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp(prefix="ctxpf-"))
        self.counts = {"syn_0": {"sent_tokens": 120, "official_template_tokens": 120, "identical_string": True},
                       "syn_1": {"sent_tokens": 9, "official_template_tokens": 9, "identical_string": False},
                       "syn_2": {"sent_tokens": 5, "official_template_tokens": 6, "identical_string": True}}
        self.f = self.d / "counts.json"
        self.f.write_text(json.dumps(self.counts))
        self.lst = self.d / "FROZEN.sha256"
        self.lst.write_text(f"{hashlib.sha256(self.f.read_bytes()).hexdigest()}  rel/counts.json\n")

    def test_counts_and_refusals(self):
        fc = pf.FrozenCounts(self.f, self.lst, rel="rel/counts.json")
        self.assertEqual(fc("syn_0", "ignored"), 120)
        for bad in ("syn_1", "syn_2", "missing"):
            with self.assertRaises(pf.PreflightError, msg=bad):
                fc(bad, "x")

    def test_hash_mismatch_refused(self):
        self.f.write_text(json.dumps({**self.counts, "syn_0": {**self.counts["syn_0"], "sent_tokens": 1}}))
        with self.assertRaisesRegex(pf.PreflightError, "frozen hash"):
            pf.FrozenCounts(self.f, self.lst, rel="rel/counts.json")


class FrozenCountsReal(unittest.TestCase):
    """The real frozen counts file (a frozen DEV record, not a model file): hash-checked against
    FROZEN_ctx32k-dev-v2.sha256 and readable; no tokenizer or model is involved."""

    def test_real_frozen_counts(self):
        fc = pf.FrozenCounts()
        self.assertEqual([fc(k, "") for k in ("ctx32k2_d10", "ctx32k2_d50", "ctx32k2_d90")], [29743, 29816, 29607])
        for k in ("ctx32k2_d10", "ctx32k2_d50", "ctx32k2_d90"):
            self.assertLessEqual(fc(k, "") + pf.BUDGET, pf.CTX_MAX)


if __name__ == "__main__":
    unittest.main()
