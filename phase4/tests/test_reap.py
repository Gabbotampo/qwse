from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from qwse_p4 import reap, router, stream  # noqa: E402
from qwse_p4.tensorio import LocalReader  # noqa: E402
from test_core import E, H, tiny_moe  # noqa: E402


def synth_record(rng, favoured: list[int], T=400, k=2, n_exp=E, layers=(0, 1)):
    rec = {"task": np.zeros(T, np.int16), "task_names": np.array(["x"]), "meta": "{}"}
    for L in layers:
        p = np.full(n_exp, 1.0)
        p[favoured] = 30.0
        p /= p.sum()
        ids = np.stack([rng.choice(n_exp, size=k, replace=False, p=p) for _ in range(T)]).astype(np.int16)
        rec[f"layer{L}_ids"] = ids
        rec[f"layer{L}_w"] = np.full((T, k), 1 / k, np.float32)
        rec[f"layer{L}_norm"] = np.ones((T, k), np.float32)
    return rec


class TestReap(unittest.TestCase):
    def test_select_keeps_what_each_corpus_needs(self):
        rng = np.random.default_rng(0)
        recs = {"code": synth_record(rng, [0, 1]), "it": synth_record(rng, [6]), "zh": synth_record(rng, [7])}
        sc = reap.corpus_scores(recs, E)
        sel = reap.select(sc, 0.5, protect=["it", "zh"], protect_top=1)
        for L in ("0", "1"):
            self.assertEqual(len(sel["keep"][L]), 4)
            self.assertTrue({0, 1, 6, 7} <= set(sel["keep"][L]), sel["keep"][L])
        self.assertEqual(sel["removed_fraction"], 0.5)
        self.assertEqual(len(sel["scores"]["0"]["combined"]), E)
        self.assertEqual(sorted(sel["report"]["0"]["removed_ids"] + sel["keep"]["0"]), list(range(E)))
        other = reap.select(sc, 0.25)
        cmp = reap.compare(sel, other)
        self.assertTrue(0 < cmp["mean_jaccard"] <= 1)
        with self.assertRaises(ValueError):
            reap.select(sc, 0.5, protect=["missing"])
        with self.assertRaises(ValueError):
            reap.select(sc, 0.9, protect=["code", "it", "zh"], protect_top=3)

    def test_rare_but_strong_expert_survives(self):
        rng = np.random.default_rng(1)
        rec = synth_record(rng, [0, 1, 2, 3], layers=(0,))
        rows = np.nonzero((rec["layer0_ids"] == 5).any(1))[0]
        rec["layer0_norm"][rec["layer0_ids"] == 5] = 50.0          # rare expert 5 with a large contribution
        sc = reap.corpus_scores({"code": rec}, E)
        self.assertIn(5, reap.select(sc, 0.5)["keep"]["0"])
        self.assertGreater(len(rows), 0)

    def test_selection_feeds_stream(self):
        rng = np.random.default_rng(2)
        sc = reap.corpus_scores({"code": synth_record(rng, [1, 2])}, E)
        sel = reap.select(sc, 0.5)
        with tempfile.TemporaryDirectory() as tdn:
            td = Path(tdn)
            p = tiny_moe(td / "t", 3)
            spec = reap.stream_spec(sel, str(td / "t"), str(td / "o"))
            stream.run(spec)
            self.assertTrue(stream.verify(spec)["ok"])
            o = LocalReader(td / "o")
            g = "model.language_model.layers.0.mlp.experts.gate_up_proj"
            self.assertEqual(o.tensor(g).shape[0], 4)
            self.assertTrue(np.array_equal(o.tensor(g)[0], p[g][sel["keep"]["0"][0]]))
            # the pruned router routes only among the kept experts, in the compact numbering
            x = rng.standard_normal((50, H))
            ids, _, _ = router.route(x, o.tensor("model.language_model.layers.0.mlp.gate.weight"), 2)
            self.assertTrue((ids < 4).all())


if __name__ == "__main__":
    unittest.main()
