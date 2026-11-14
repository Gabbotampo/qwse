"""End-to-end test of the routing capture tool (llama-qwse-moe) on a tiny random qwen3moe GGUF with a real
tokenizer: the captured expert ids and gate weights must equal a numpy router applied to the captured FFN-input
states, and the captured output norms must equal the norms of the numpy experts. CPU only (-ngl 0), a few seconds.
Skipped when the tool is not built or the tokenizer source GGUF is missing."""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from qwse_p4 import moe_capture, router  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
TOK = ROOT / "models/working/qwen3-8b-uncensored-Q4_K_M.gguf"


@unittest.skipUnless(moe_capture.TOOL.is_file() and TOK.is_file(), "llama-qwse-moe or tokenizer GGUF missing")
class TestCapture(unittest.TestCase):
    def test_capture_matches_numpy_router(self):
        with tempfile.TemporaryDirectory() as tdn:
            td = Path(tdn)
            g = td / "tiny.gguf"
            W = moe_capture.write_tiny_qwen3moe(g, TOK)
            txt = td / "in.txt"
            txt.write_text("def add(a, b):\n    return a + b\n\nprint(add(2, 3))  # 5\n" * 6)
            env = {k: v for k, v in os.environ.items() if k != "LD_LIBRARY_PATH"}
            env["QWSE_MOE_STATES"] = "1"
            r = subprocess.run([str(moe_capture.TOOL), "-m", str(g), "-ngl", "0", "-c", "1024", "-b", "64", "-ub", "64",
                                "-t", "2", "-f", str(txt), "-o", str(td / "out.moe")], env=env, capture_output=True,
                               text=True, timeout=300)
            self.assertEqual(r.returncode, 0, r.stderr[-2000:])
            cap = moe_capture.read_capture(td / "out.moe")
            self.assertEqual(sorted(cap["layers"]), [0, 1])
            self.assertEqual(cap["k"], 2)
            for L, rec in cap["layers"].items():
                x = rec["states"]                                   # FFN input as the experts see it (fp16)
                ids, w, p = router.route(x, W[f"blk.{L}.ffn_gate_inp.weight"], 2, norm_topk=True)
                agree = np.mean([set(a) == set(b) for a, b in zip(ids.tolist(), rec["ids"].tolist())])
                self.assertGreater(agree, 0.97, f"layer {L}: top-k agreement {agree}")   # fp16 states: rare ties
                same = np.array([set(a) == set(b) for a, b in zip(ids.tolist(), rec["ids"].tolist())])
                # weights: compare as sets of (id, weight)
                for t in np.nonzero(same)[0][:50]:
                    mine = dict(zip(ids[t].tolist(), w[t].tolist()))
                    got = dict(zip(rec["ids"][t].tolist(), rec["w"][t].tolist()))
                    for e in mine:
                        self.assertAlmostEqual(mine[e], got[e], delta=2e-2)
                # norms of the experts' outputs (SwiGLU) recomputed in numpy for a few tokens
                for t in np.nonzero(same)[0][:20]:
                    for j, e in enumerate(rec["ids"][t]):
                        gt = W[f"blk.{L}.ffn_gate_exps.weight"][e] @ x[t]
                        up = W[f"blk.{L}.ffn_up_exps.weight"][e] @ x[t]
                        o = W[f"blk.{L}.ffn_down_exps.weight"][e] @ (gt / (1 + np.exp(-gt)) * up)
                        self.assertAlmostEqual(float(np.linalg.norm(o)), float(rec["norm"][t, j]),
                                               delta=0.03 * float(np.linalg.norm(o)) + 1e-4)
            rec = moe_capture.to_record(cap, 0, ["code"], {"model": "tiny"})
            rep = router.report(rec, 8)
            self.assertEqual(set(rep["layers"]), {"0", "1"})


if __name__ == "__main__":
    unittest.main()


@unittest.skipUnless(moe_capture.TOOL.is_file() and TOK.is_file(), "llama-qwse-moe or tokenizer GGUF missing")
class TestGGUFPrune(unittest.TestCase):
    def test_prune_runs_and_routes_among_kept(self):
        from qwse_p4 import gguf_prune
        with tempfile.TemporaryDirectory() as tdn:
            td = Path(tdn)
            W = moe_capture.write_tiny_qwen3moe(td / "full.gguf", TOK)
            keep = {"0": [1, 2, 5, 6], "1": [0, 3, 4, 7]}
            info = gguf_prune.prune(td / "full.gguf", keep, td / "pruned.gguf")
            self.assertEqual(info["experts"], [8, 4])
            self.assertEqual(info["tensors_sliced"], 8)
            # the sliced bytes are exactly the kept experts of the source
            sys.path.insert(0, str(ROOT / "tools/llama.cpp-p3/gguf-py"))
            from gguf import GGUFReader
            pr = GGUFReader(td / "pruned.gguf", "r")
            t = {x.name: x for x in pr.tensors}
            got = np.asarray(t["blk.1.ffn_gate_exps.weight"].data)
            self.assertTrue(np.array_equal(got, W["blk.1.ffn_gate_exps.weight"][[0, 3, 4, 7]]))
            self.assertTrue(np.array_equal(np.asarray(t["blk.0.ffn_gate_inp.weight"].data), W["blk.0.ffn_gate_inp.weight"][[1, 2, 5, 6]]))
            self.assertEqual(int(pr.fields["qwen3moe.expert_count"].contents()), 4)
            txt = td / "in.txt"
            txt.write_text("for i in range(10):\n    print(i)\n" * 5)
            env = {k: v for k, v in os.environ.items() if k != "LD_LIBRARY_PATH"}
            r = subprocess.run([str(moe_capture.TOOL), "-m", str(td / "pruned.gguf"), "-ngl", "0", "-c", "512", "-b",
                                "64", "-ub", "64", "-t", "2", "-f", str(txt), "-o", str(td / "p.moe")], env=env,
                               capture_output=True, text=True, timeout=300)
            self.assertEqual(r.returncode, 0, r.stderr[-1500:])
            cap = moe_capture.read_capture(td / "p.moe")
            for rec in cap["layers"].values():
                self.assertTrue((rec["ids"] < 4).all() and (rec["ids"] >= 0).all())
            with self.assertRaises(ValueError):
                gguf_prune.prune(td / "full.gguf", {"0": [0, 1], "1": [0, 1, 2]}, td / "bad.gguf")
            with self.assertRaises(ValueError):
                gguf_prune.prune(td / "full.gguf", {"0": [0]}, td / "bad2.gguf")


QUANT = ROOT / "tools/llama.cpp/build/bin/llama-quantize"


@unittest.skipUnless(moe_capture.TOOL.is_file() and TOK.is_file() and QUANT.is_file(), "tools missing")
class TestGGUFPruneQuantised(unittest.TestCase):
    def test_prune_q4_k_m_bytes_and_run(self):
        from qwse_p4 import gguf_prune
        sys.path.insert(0, str(ROOT / "tools/llama.cpp-p3/gguf-py"))
        from gguf import GGUFReader
        with tempfile.TemporaryDirectory() as tdn:
            td = Path(tdn)
            moe_capture.write_tiny_qwen3moe(td / "f32.gguf", TOK, n_embd=256, ffn=256, heads=4, kv=2, head_dim=64)
            env = {k: v for k, v in os.environ.items() if k != "LD_LIBRARY_PATH"}
            q = subprocess.run([str(QUANT), str(td / "f32.gguf"), str(td / "q.gguf"), "Q4_K_M", "2"], env=env,
                               capture_output=True, text=True, timeout=600)
            self.assertEqual(q.returncode, 0, q.stderr[-1500:])
            keep = {"0": [0, 2, 4, 6], "1": [1, 3, 5, 7]}
            gguf_prune.prune(td / "q.gguf", keep, td / "qp.gguf")
            src = {t.name: t for t in GGUFReader(td / "q.gguf", "r").tensors}
            dst = {t.name: t for t in GGUFReader(td / "qp.gguf", "r").tensors}
            sliced = 0
            for name, t in dst.items():
                if gguf_prune.EXPERT_T.match(name):
                    L = int(name.split(".")[1])
                    self.assertEqual(t.tensor_type, src[name].tensor_type)
                    self.assertTrue(np.array_equal(np.asarray(t.data), np.asarray(src[name].data)[keep[str(L)]]), name)
                    sliced += src[name].tensor_type.name not in ("F32", "F16")
                else:
                    self.assertTrue(np.array_equal(np.asarray(t.data), np.asarray(src[name].data)), name)
            self.assertGreater(sliced, 0, "no quantised expert tensor was exercised")
            txt = td / "in.txt"
            txt.write_text("x = [i * i for i in range(20)]\n" * 8)
            r = subprocess.run([str(moe_capture.TOOL), "-m", str(td / "qp.gguf"), "-ngl", "0", "-c", "512", "-b", "64",
                                "-ub", "64", "-t", "2", "-f", str(txt), "-o", str(td / "p.moe")], env=env,
                               capture_output=True, text=True, timeout=300)
            self.assertEqual(r.returncode, 0, r.stderr[-1500:])
            for rec in moe_capture.read_capture(td / "p.moe")["layers"].values():
                self.assertTrue(((rec["ids"] >= 0) & (rec["ids"] < 4)).all())
