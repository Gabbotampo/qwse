"""End-to-end test of the routing capture tool (llama-qwse-moe) on a tiny random qwen3moe GGUF with a real
tokenizer: the captured expert ids and gate weights must equal a numpy router applied to the captured FFN-input
states, and the captured output norms must equal the norms of the numpy experts. CPU only (-ngl 0), a few seconds.
Skipped when the tool is not built or the tokenizer source GGUF is missing."""
from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))
import _qwse_test_policy as _qwse_policy  # noqa: E402
_qwse_policy.module_gate(__file__, __name__)  # refuses before any other import (PHASE4_TEST_SAFETY_V2)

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
            self.assertEqual([info["experts_before"], info["experts_after"]], [8, 4])
            self.assertTrue(gguf_prune.verify(td / "full.gguf", td / "pruned.gguf", keep)["ok"])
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


def _env():
    return {k: v for k, v in os.environ.items() if k != "LD_LIBRARY_PATH"}


def _quantised_tiny(td: Path) -> Path:
    """3-layer tiny qwen3moe quantised to Q4_K_M with ffn_down_exps forced to Q6_K: both block types are exercised."""
    moe_capture.write_tiny_qwen3moe(td / "f32.gguf", TOK, n_layer=3, n_embd=256, ffn=256, heads=4, kv=2, head_dim=64)
    q = subprocess.run([str(QUANT), "--tensor-type", "ffn_down_exps=q6_k", "--tensor-type", "ffn_gate_exps=q4_k",
                        "--tensor-type", "ffn_up_exps=q4_k", str(td / "f32.gguf"), str(td / "q.gguf"), "Q4_K_M", "2"],
                       env=_env(), capture_output=True, text=True, timeout=600)
    if q.returncode != 0:
        raise RuntimeError(q.stderr[-1500:])
    return td / "q.gguf"


@unittest.skipUnless(moe_capture.TOOL.is_file() and TOK.is_file() and QUANT.is_file(), "tools missing")
class TestGGUFPruneQuantised(unittest.TestCase):
    def test_full_verification_q4_k_and_q6_k(self):
        from qwse_p4 import gguf_prune
        with tempfile.TemporaryDirectory() as tdn:
            td = Path(tdn)
            q = _quantised_tiny(td)
            keep = {"0": [0, 2, 4, 6], "1": [1, 3, 5, 7], "2": [0, 1, 6, 7]}
            info = gguf_prune.prune(q, keep, td / "qp.gguf")
            self.assertEqual(info["removed"]["2"], [2, 3, 4, 5])
            self.assertTrue((td / "qp.gguf.prune.json").is_file())
            v = gguf_prune.verify(q, td / "qp.gguf", keep)
            self.assertTrue(v["ok"], v["problems"])
            self.assertIn("Q4_K", v["expert_tensor_types"])
            self.assertIn("Q6_K", v["expert_tensor_types"])
            self.assertEqual(sum(v["expert_tensor_types"].values()), 3 * 4)   # gate, up, down, router per layer
            r = subprocess.run([str(moe_capture.TOOL), "-m", str(td / "qp.gguf"), "-ngl", "0", "-c", "512", "-b", "64",
                                "-ub", "64", "-t", "2", "-f", str(_txt(td)),
                                "-o", str(td / "p.moe")], env=_env(), capture_output=True, text=True, timeout=300)
            self.assertEqual(r.returncode, 0, r.stderr[-1500:])
            for rec in moe_capture.read_capture(td / "p.moe")["layers"].values():
                self.assertTrue(((rec["ids"] >= 0) & (rec["ids"] < 4)).all())
            # a corrupted keep-list or a tampered output is detected
            self.assertFalse(gguf_prune.verify(q, td / "qp.gguf", {"0": [0, 2, 4, 7], "1": [1, 3, 5, 7], "2": [0, 1, 6, 7]})["ok"])
            with self.assertRaises(FileExistsError):
                gguf_prune.prune(q, keep, td / "qp.gguf")

    def test_noop_keeps_model_identical(self):
        from qwse_p4 import gguf_prune
        sys.path.insert(0, str(ROOT / "tools/llama.cpp-p3/gguf-py"))
        from gguf import GGUFReader
        with tempfile.TemporaryDirectory() as tdn:
            td = Path(tdn)
            q = _quantised_tiny(td)
            keep = {str(L): list(range(8)) for L in range(3)}
            info = gguf_prune.prune(q, keep, td / "same.gguf")
            self.assertEqual(info["removed_fraction"], 0.0)
            v = gguf_prune.verify(q, td / "same.gguf", keep)
            self.assertTrue(v["ok"], v["problems"])
            a, b = GGUFReader(q, "r"), GGUFReader(td / "same.gguf", "r")
            for x, y in zip(a.tensors, b.tensors):
                self.assertEqual((x.name, x.tensor_type, x.n_bytes), (y.name, y.tensor_type, y.n_bytes))
                self.assertTrue(np.array_equal(np.asarray(x.data).view(np.uint8), np.asarray(y.data).view(np.uint8)))
            extra = set(b.fields) - set(a.fields)
            self.assertEqual({k for k in extra if not k.startswith("GGUF.")}, {"qwse.pruned_from", "qwse.keep_sha256"})
            # identical next-token logits: same capture on both files
            outs = []
            for m in (q, td / "same.gguf"):
                r = subprocess.run([str(moe_capture.TOOL), "-m", str(m), "-ngl", "0", "-c", "512", "-b", "64", "-ub", "64",
                                    "-t", "2", "-f", str(_txt(td)), "-o", str(td / (m.name + ".moe"))], env=_env(),
                                   capture_output=True, text=True, timeout=300)
                self.assertEqual(r.returncode, 0, r.stderr[-800:])
                outs.append(moe_capture.read_capture(td / (m.name + ".moe")))
            for L in outs[0]["layers"]:
                self.assertTrue(np.array_equal(outs[0]["layers"][L]["ids"], outs[1]["layers"][L]["ids"]))
                self.assertTrue(np.array_equal(outs[0]["layers"][L]["w"], outs[1]["layers"][L]["w"]))


def _txt(td: Path) -> Path:
    p = td / "in.txt"
    if not p.exists():
        p.write_text("x = [i * i for i in range(20)]\nprint(sum(x))\n" * 8)
    return p


@unittest.skipUnless(moe_capture.TOOL.is_file() and TOK.is_file() and QUANT.is_file(), "tools missing")
class TestCheckSource(unittest.TestCase):
    def test_structural_and_deep_check_on_quantised(self):
        from qwse_p4 import gguf_prune
        with tempfile.TemporaryDirectory() as tdn:
            q = _quantised_tiny(Path(tdn))
            c = gguf_prune.check_source(q)
            self.assertTrue(c["ok"], c["problems"])
            self.assertEqual(c["moe_layers"], 3)
            d = gguf_prune.check_source(q, deep=True, expected_sha256=gguf_prune._sha256(q))
            self.assertTrue(d["ok"], d["problems"])
            self.assertEqual(d["nonfinite_block_scales"], 0)
            self.assertFalse(gguf_prune.check_source(q, deep=True, expected_sha256="0" * 64)["ok"])
