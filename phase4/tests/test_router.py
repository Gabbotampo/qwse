from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from qwse_p4 import router  # noqa: E402


class TestRouting(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(0)
        self.E, self.H, self.k = 16, 24, 4

    def test_route_topk_and_norm(self):
        x = self.rng.standard_normal((50, self.H))
        w = self.rng.standard_normal((self.E, self.H))
        ids, wt, p = router.route(x, w, self.k)
        self.assertEqual(ids.shape, (50, self.k))
        self.assertTrue(np.allclose(wt.sum(1), 1, atol=1e-6))
        self.assertTrue(np.all(np.diff(np.take_along_axis(p, ids.astype(int), 1), axis=1) <= 1e-12))

    def test_stats_unused_and_reap(self):
        ids = np.array([[0, 1], [0, 2], [1, 2]], np.int16)
        w = np.array([[0.7, 0.3], [0.6, 0.4], [0.5, 0.5]], np.float32)
        nrm = np.ones_like(w) * 2
        st = router.layer_stats(ids, w, 4, nrm)
        self.assertEqual(st.unused, [3])
        self.assertAlmostEqual(st.freq[0], 2 / 3)
        self.assertAlmostEqual(st.mean_w[0], 0.65, places=6)
        self.assertAlmostEqual(st.reap[0], 1.3, places=6)
        self.assertEqual(router.prune_candidates(st, budget=2), [3, 1])

    def test_task_specificity(self):
        ids = np.array([[0, 1]] * 10 + [[2, 3]] * 10, np.int16)
        task = np.array([0] * 10 + [1] * 10, np.int16)
        sp = router.task_specificity(ids, task, 4, 2)
        self.assertGreater(sp["kl_vs_all"][0], 0.6)
        self.assertAlmostEqual(sp["task_share"][0, 0], 1.0)
        self.assertAlmostEqual(sp["task_share"][1, 2], 1.0)

    def test_simulate_prune_and_compare(self):
        ids = np.array([[0, 1], [2, 3], [0, 3]], np.int16)
        w = np.array([[0.5, 0.5], [0.9, 0.1], [0.2, 0.8]], np.float32)
        s = router.simulate_prune(ids, w, [0])
        self.assertAlmostEqual(s["tokens_affected"], 2 / 3)
        self.assertAlmostEqual(s["mass_lost"], (0.5 + 0.2) / 3, places=6)
        c = router.compare_routers(ids, ids[:, ::-1].copy())
        self.assertEqual(c["same_set"], 1.0)
        self.assertEqual(c["top1"], 0.0)

    def test_harc_identity_and_improvement(self):
        E, H = 8, 12
        W1 = self.rng.standard_normal((E, H))
        X = self.rng.standard_normal((400, H))
        W, info = router.harc_calibrate([(W1, X)], np.zeros_like(W1), iters=500)
        # a single source: the calibrated router reproduces its distribution (W is determined up to a shift
        # along the all-ones direction of the logits, which softmax ignores)
        self.assertLess(router.routing_kl([(W1, X)], W), 1e-6)
        W2 = W1 + 0.8 * self.rng.standard_normal((E, H))
        X2 = self.rng.standard_normal((400, H)) + 0.5
        src = [(W1, X), (W2, X2)]
        avg = (W1 + W2) / 2
        Wh, _ = router.harc_calibrate(src, avg, iters=500)
        self.assertLess(router.routing_kl(src, Wh), router.routing_kl(src, avg))

    def test_record_roundtrip_and_report(self):
        E, H, k = 8, 12, 2
        gates = {0: self.rng.standard_normal((E, H)), 5: self.rng.standard_normal((E, H))}
        states = {L: self.rng.standard_normal((30, H)) for L in gates}
        task = np.array([0] * 15 + [1] * 15)
        rec = router.route_states(states, gates, k, task, ["code", "prose"], {"model": "synthetic"},
                                  expert_fn=lambda L, e, x: x * (e + 1))
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "r.npz"
            router.save_record(p, rec)
            back = router.load_record(p)
        rep = router.report(back, E)
        self.assertEqual(set(rep["layers"]), {"0", "5"})
        self.assertEqual(rep["meta"]["model"], "synthetic")
        self.assertIn("code", rep["layers"]["0"]["top_experts_by_task"])
        json.dumps(rep)


if __name__ == "__main__":
    unittest.main()
