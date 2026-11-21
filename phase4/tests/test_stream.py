"""Tests of qwse_p4.stream: synthetic checkpoints always; a mini checkpoint made of REAL Qwen3.6-35B-A3B and
Qwen-AgentWorld-35B-A3B tensors (layer 0, 16 experts, fetched by byte range and cached) when
QWSE_REAL_TESTS=1 (network needed the first time, ~200 MB)."""
from __future__ import annotations

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))
import _qwse_test_policy as _qwse_policy  # noqa: E402
_qwse_policy.module_gate(__file__, __name__)  # refuses before any other import (PHASE4_TEST_SAFETY_V2)

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from qwse_p4 import safetensors_io as sio  # noqa: E402
from qwse_p4 import stream  # noqa: E402
from qwse_p4.tensorio import HubReader, LocalReader, bf16_to_f32  # noqa: E402
from test_core import E, tiny_moe  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
FIX = ROOT / "checkpoints/phase4_fixtures"
GU, DN, RT = ("model.language_model.layers.{L}.mlp.experts.gate_up_proj",
              "model.language_model.layers.{L}.mlp.experts.down_proj", "model.language_model.layers.{L}.mlp.gate.weight")


def bf(x):
    return bf16_to_f32(sio.f32_to_bf16(x))


class TestStreamSynthetic(unittest.TestCase):
    def test_resume_after_interruption_gives_the_same_files(self):
        with tempfile.TemporaryDirectory() as tdn:
            td = Path(tdn)
            p = tiny_moe(td / "t", 1)
            tiny_moe(td / "d", 2, p, 0.2)
            base = {"target": str(td / "t"), "donor": str(td / "d"), "keep": {"0": [0, 2, 4, 6], "1": [1, 3, 5, 7]},
                    "lam_expert": 0.3, "lam_router": 0.3}
            ref = stream.run({**base, "output": str(td / "ref")})
            spec = {**base, "output": str(td / "o")}
            calls = {"n": 0}
            orig = stream.write_item
            def flaky(*a, **k):
                calls["n"] += 1
                if calls["n"] == 9:              # inside the second shard
                    raise KeyboardInterrupt("simulated power cut")
                return orig(*a, **k)
            stream.write_item = flaky
            try:
                with self.assertRaises(KeyboardInterrupt):
                    stream.run(spec)
            finally:
                stream.write_item = orig
            self.assertTrue((td / "o/FAILED").exists())
            with self.assertRaises(stream.StreamError):
                stream.run(spec)                         # no silent overwrite without resume
            with self.assertRaises(stream.StreamError):
                stream.run({**spec, "keep": {"0": [0, 1, 2, 3], "1": [0, 1, 2, 3]}, "resume": True})  # other spec
            man = stream.run({**spec, "resume": True})
            self.assertEqual(man["files_sha256"], ref["files_sha256"])
            self.assertTrue(stream.verify(spec)["ok"])
            self.assertEqual(man["removed"]["0"], [1, 3, 5, 7])
            self.assertEqual(len(man["sources_sha256"]), 4)

    def test_prune_merge_verify(self):
        with tempfile.TemporaryDirectory() as tdn:
            td = Path(tdn)
            p = tiny_moe(td / "t", 1)
            d = tiny_moe(td / "d", 2, p, 0.2)
            keep = {"0": [1, 3, 4, 6], "1": [0, 2, 5, 7]}
            spec = {"target": str(td / "t"), "donor": str(td / "d"), "output": str(td / "o"), "keep": keep,
                    "lam_expert": {"0": {"3": 0.5}, "1": {"7": 1.0}}, "lam_router": 0.25, "lam_shared": 0.0}
            info = stream.describe(stream.make_plan(spec))
            self.assertEqual(info["problems"], [])
            self.assertTrue(info["space_ok"])
            self.assertEqual(info["n_experts_out"], 4)
            stream.run(spec)
            o = LocalReader(td / "o")
            g0 = o.tensor(GU.format(L=0))
            self.assertEqual(g0.shape[0], 4)
            self.assertTrue(np.array_equal(g0[0], p[GU.format(L=0)][1]))                  # pruned + copied
            self.assertTrue(np.allclose(g0[1], bf(p[GU.format(L=0)][3] + 0.5 * (d[GU.format(L=0)][3] - p[GU.format(L=0)][3])), atol=1e-6))
            self.assertTrue(np.array_equal(o.tensor(GU.format(L=1))[3], d[GU.format(L=1)][7]))  # lam 1 = donor
            r1 = o.tensor(RT.format(L=1))
            self.assertTrue(np.allclose(r1[0], bf(p[RT.format(L=1)][0] + 0.25 * (d[RT.format(L=1)][0] - p[RT.format(L=1)][0])), atol=1e-6))
            emb = "model.language_model.embed_tokens.weight"
            self.assertTrue(np.array_equal(o.tensor(emb), p[emb]))
            self.assertEqual(json.loads((td / "o/config.json").read_text())["text_config"]["num_experts"], 4)
            self.assertTrue(stream.verify(spec)["ok"])
            # tamper with one byte: verify must notice
            f = sorted((td / "o").glob("*.safetensors"))[0]
            b = bytearray(f.read_bytes()); b[-1] ^= 0xFF; f.chmod(0o644); f.write_bytes(bytes(b))
            self.assertFalse(stream.verify(spec)["ok"])
            with self.assertRaises(stream.StreamError):
                stream.run(spec)                                                           # output exists

    def test_plan_problems(self):
        with tempfile.TemporaryDirectory() as tdn:
            td = Path(tdn)
            tiny_moe(td / "t", 1)
            spec = {"target": str(td / "t"), "output": str(td / "o"), "keep": {"0": [0, 1], "1": [0, 1, 2]}}
            probs = stream.describe(stream.make_plan(spec))["problems"]
            self.assertTrue(any("non-uniform" in x for x in probs))
            spec["keep"] = {"0": [0, E + 3], "1": [0, 1]}
            self.assertTrue(any(">=" in x for x in stream.describe(stream.make_plan(spec))["problems"]))
            spec["keep"] = {"0": [0, 1]}
            self.assertTrue(any("no keep list" in x for x in stream.describe(stream.make_plan(spec))["problems"]))

    def test_writer_guards(self):
        with tempfile.TemporaryDirectory() as tdn:
            w = stream.StreamWriter(Path(tdn) / "x.safetensors", [("a", "F32", [2]), ("b", "F32", [1])])
            with self.assertRaises(stream.StreamError):
                w.begin("b")                       # wrong order
            w.begin("a")
            with self.assertRaises(stream.StreamError):
                w.write(b"\0" * 12)                # too many bytes
            with self.assertRaises(stream.StreamError):
                w.close()
            w.abort()
            self.assertTrue((Path(tdn) / "x.safetensors.partial").exists())


def build_real_fixture() -> tuple[Path, Path]:
    """Layer 0 of Qwen3.6-35B-A3B and AgentWorld: experts 0-15 of the fused tensors, router rows 0-15, norm."""
    A = ROOT / "analysis/phase4/architectures"
    out = {}
    for tag, arch in (("qwen36", "Qwen__Qwen3.6-35B-A3B"), ("agentworld", "Qwen__Qwen-AgentWorld-35B-A3B")):
        d = FIX / tag
        out[tag] = d
        if (d / "done").is_file():
            continue
        d.mkdir(parents=True, exist_ok=True)
        r = HubReader(A / f"{arch}.arch.json")
        L = 0
        t = {GU.format(L=L): r.rows(GU.format(L=L), 0, 16), DN.format(L=L): r.rows(DN.format(L=L), 0, 16),
             RT.format(L=L): r.rows(RT.format(L=L), 0, 16),
             f"model.language_model.layers.{L}.post_attention_layernorm.weight":
                 r.tensor(f"model.language_model.layers.{L}.post_attention_layernorm.weight")}
        sio.write(d / "model-00001-of-00001.safetensors",
                  {k: ("BF16", list(v.shape), sio.encode(v, "BF16")) for k, v in t.items()})
        (d / "config.json").write_text(json.dumps({"text_config": {"num_experts": 16, "num_experts_per_tok": 8},
                                                   "source": arch, "fixture": "layer 0, experts 0-15"}))
        (d / "done").write_text(json.dumps({"bytes": r.bytes_read, "revision": r.rev}))
    return out["qwen36"], out["agentworld"]


@unittest.skipUnless(os.environ.get("QWSE_REAL_TESTS") == "1", "set QWSE_REAL_TESTS=1 (network, ~200 MB once)")
class TestStreamReal(unittest.TestCase):
    def test_real_prune_and_expert_merge(self):
        q, a = build_real_fixture()
        with tempfile.TemporaryDirectory() as tdn:
            out = Path(tdn) / "o"
            keep = {"0": [0, 2, 5, 7, 8, 11, 12, 15]}
            lam = {"0": {str(e): 0.3 for e in keep["0"]}}
            spec = {"target": str(q), "donor": str(a), "output": str(out), "keep": keep, "lam_expert": lam,
                    "lam_router": 0.3}
            self.assertEqual(stream.describe(stream.make_plan(spec))["problems"], [])
            stream.run(spec)
            self.assertTrue(stream.verify(spec, samples=8)["ok"])
            Q, D, O = LocalReader(q), LocalReader(a), LocalReader(out)
            for j, e in enumerate(keep["0"]):
                want = bf(Q.rows(GU.format(L=0), e)[0] + 0.3 * (D.rows(GU.format(L=0), e)[0] - Q.rows(GU.format(L=0), e)[0]))
                self.assertTrue(np.array_equal(O.rows(GU.format(L=0), j)[0], want), e)
            # the merged expert stays functionally close to both parents on the same inputs (real weights)
            from qwse_p4.matcher import Expert, cos
            x = np.random.default_rng(0).standard_normal((32, 2048)).astype(np.float32)
            def ex(R, i):
                gu = R.rows(GU.format(L=0), i)[0]
                return Expert(gu[:512], gu[512:], R.rows(DN.format(L=0), i)[0])
            m, t, d = ex(O, 1), ex(Q, 2), ex(D, 2)
            self.assertGreater(np.mean([cos(u, v) for u, v in zip(m(x), t(x))]), 0.99)
            self.assertGreater(np.mean([cos(u, v) for u, v in zip(m(x), d(x))]), 0.99)


if __name__ == "__main__":
    unittest.main()


@unittest.skipUnless(os.environ.get("QWSE_REAL_TESTS") == "1", "set QWSE_REAL_TESTS=1")
class TestGraftReal(unittest.TestCase):
    def test_graft_rows_and_rollback_on_real_tensors(self):
        from qwse_p4 import graft
        q, a = build_real_fixture()
        with tempfile.TemporaryDirectory() as tdn:
            td = Path(tdn)
            plan = {"target": str(q), "output": str(td / "g"), "sources": {"donor": str(a), "parent": str(q)},
                    "ops": [{"tensor": GU.format(L=0), "rows": [3, 9], "from": "donor",
                             "transform": {"kind": "interpolate", "lam": 0.5, "parent": "parent"}},
                            {"tensor": DN.format(L=0), "rows": [3, 9], "from": "donor",
                             "transform": {"kind": "interpolate", "lam": 0.5, "parent": "parent"}}]}
            self.assertEqual(graft.check(plan), [])
            graft.apply(plan)
            Q, D, G = LocalReader(q), LocalReader(a), LocalReader(td / "g")
            for e in (3, 9):
                want = bf(Q.rows(GU.format(L=0), e)[0] + 0.5 * (D.rows(GU.format(L=0), e)[0] - Q.rows(GU.format(L=0), e)[0]))
                self.assertTrue(np.array_equal(G.rows(GU.format(L=0), e)[0], want))
            self.assertTrue(np.array_equal(G.rows(GU.format(L=0), 4)[0], Q.rows(GU.format(L=0), 4)[0]))
            graft.rollback(td / "g", td / "r")
            R = LocalReader(td / "r")
            for n in Q.refs:
                self.assertTrue(np.array_equal(Q.tensor(n), R.tensor(n)), n)
