from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from qwse_p4 import context, langprune  # noqa: E402

ARCH = {"repo": "synthetic-hybrid", "summary": {
    "layers": 40, "kv_heads": 2, "head_dim": 256, "attention_layers": list(range(3, 40, 4)),
    "linear_attention_layers": [i for i in range(40) if i % 4 != 3],
    "config_subset": {"linear_num_value_heads": 32, "linear_num_key_heads": 16, "linear_key_head_dim": 128,
                      "linear_value_head_dim": 128}}}


class TestContext(unittest.TestCase):
    def test_kv_and_state(self):
        kv = context.kv_bytes_per_token(ARCH["summary"], "f16")
        self.assertEqual(kv, 2 * 10 * 2 * 256 * 2)            # 10 full-attention layers only
        rec = context.recurrent_state_bytes(ARCH["summary"]["config_subset"], 30)
        self.assertGreater(rec, 30 * 32 * 128 * 128 * 4)      # state, plus conv window
        p = context.plan(ARCH, 21.2, "q8_0")
        r32 = next(r for r in p["rows"] if r["ctx"] == 32768)
        self.assertLess(r32["kv_gib"], 0.4)                    # hybrid attention: small KV at 32k
        self.assertFalse(r32["fits_gtt_all_on_gpu"])           # 21 GB of weights cannot sit in 7.5 GiB of GTT

    def test_parsers(self):
        with tempfile.TemporaryDirectory() as td:
            j = Path(td) / "b.jsonl"
            j.write_text('{"n_prompt":0,"n_gen":128,"n_depth":32000,"avg_ts":3.54,"stddev_ts":0.02,'
                         '"n_threads":8,"n_gpu_layers":99,"type_k":"q8_0"}\nnot json\n')
            r = context.parse_llama_bench(j)
            self.assertEqual(r[0]["kind"], "decode")
            self.assertEqual(r[0]["depth"], 32000)
            t = Path(td) / "j.txt"
            t.write_text("configuration prefill decode\n16 threads + GPU   45.1 tok/s    6.5 tok/s"
                         "     13.0 tok/s     11.2 tok/s     87.0%\n8 threads 30.0 tok/s 5.0 tok/s - - 80.5%\n")
            r = context.parse_janas_bench(t)
            self.assertEqual(r[0]["devices"], "GPU")
            self.assertEqual(r[0]["mtp_sampled_tok_s"], 11.2)
            self.assertEqual(r[1]["devices"], "cpu")
            self.assertEqual(r[1]["expert_cache_hit_pct"], 80.5)


class TestLangPrune(unittest.TestCase):
    def test_candidates_respect_protection(self):
        rng = np.random.default_rng(0)
        names = ["code", "reasoning", "en", "ja"]
        S = rng.uniform(0.5, 1.5, (4, 100))
        S[3, :10] *= 20          # ja-specific units
        S[0, 5] *= 30            # unit 5 is also important for code: must be protected
        r = langprune.candidates(S, names, "ja", ["code", "reasoning", "en"], min_share=0.6, protect_ratio=1.5)
        self.assertTrue(set(r["candidates"]) <= set(range(10)))
        self.assertNotIn(5, r["candidates"])
        self.assertGreaterEqual(r["n_candidates"], 6)
        with self.assertRaises(ValueError):
            langprune.candidates(S, names, "code", ["code"])
        self.assertEqual(langprune.agree([1, 2, 3], [2, 3, 4], [3, 2]), [2, 3])
        with self.assertRaises(ValueError):
            langprune.normalise(-S)


if __name__ == "__main__":
    unittest.main()
