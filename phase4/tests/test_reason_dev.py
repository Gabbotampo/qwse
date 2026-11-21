"""reason-dev-v1 generators and metrics (RET proposal): deterministic items, independent answer checks, token
accounting and the problem-level paired test. No model involved."""
from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))
import _qwse_test_policy as _qwse_policy  # noqa: E402
_qwse_policy.module_gate(__file__, __name__)  # refuses before any other import (PHASE4_TEST_SAFETY_V2)

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "benchmarks/tasks"))
sys.path.insert(0, str(ROOT / "benchmarks/harness"))
import reason_dev as rd  # noqa: E402
import reason_metrics as rm  # noqa: E402


class TestReasonDev(unittest.TestCase):
    def test_dev_split(self):
        self.assertTrue(rd.self_test(rd.DEV_SEED))
        items = rd.build(rd.DEV_SEED)
        self.assertEqual({(i["area"], i["tier"]) for i in items}, {(a, t) for a in rd.AREAS for t in rd.TIERS})

    def test_answer_parsing(self):
        it = {"answer": "Ada, Luca", "check": {"kind": "names"}}
        self.assertTrue(rd.correct(it, "<think>x ANSWER: no</think>\nso\nANSWER: Luca, Ada"))
        self.assertFalse(rd.correct(it, "ANSWER: Ada"))
        self.assertTrue(rd.correct({"answer": "12", "check": {"kind": "int"}}, "...\nANSWER: `12` hours"))

    def test_split_trace(self):
        self.assertEqual(rm.split_trace("<think>\nabc</think>\n\nANSWER: 1"), ("\nabc", "\n\nANSWER: 1", True))
        self.assertEqual(rm.split_trace("abc</think>x"), ("abc", "x", True))
        self.assertEqual(rm.split_trace("no end"), ("no end", "", False))

    def test_tokens_and_repetition(self):
        self.assertGreater(rm.count_tokens("def f(x): return x + 1"), 3)
        self.assertEqual(rm.count_tokens(""), 0)
        self.assertEqual(rm.repetition_rate(list(range(20))), 0.0)
        self.assertGreater(rm.repetition_rate([1, 2, 3] * 10, n=3), 0.8)

    def test_paired_problem_level(self):
        base = {f"p{i}": 1 for i in range(48)}
        var = dict(base, **{f"p{i}": 2 for i in range(8)})      # 8 problems gain one seed each
        r = rm.paired(base, var, n_draws=20_000)
        self.assertEqual((r["D"], r["problems_changed"], r["better"]), (8, 8, 8))
        self.assertLess(r["p_one_sided"], 0.01)
        mixed = dict(base, p0=2, p1=0)
        self.assertGreater(rm.paired(base, mixed, n_draws=20_000)["p_one_sided"], 0.4)


if __name__ == "__main__":
    unittest.main()
