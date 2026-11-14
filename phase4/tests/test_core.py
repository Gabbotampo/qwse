"""Tests of the Phase 4 prototypes on synthetic tensors and tiny synthetic checkpoints (no real model).

  cd phase4 && python -m unittest discover -s tests -v
"""
from __future__ import annotations

import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from qwse_p4 import graft, inspector, matcher  # noqa: E402
from qwse_p4 import safetensors_io as sio  # noqa: E402
from qwse_p4.tensorio import LocalReader, bf16_to_f32, decode, header_local  # noqa: E402

E, F, H, LAYERS = 8, 16, 32, 2


def tiny_moe(d: Path, seed: int, base: dict | None = None, delta: float = 0.0) -> dict:
    """A 2-layer fused-expert checkpoint in the Qwen3.5-MoE layout. With base, = base + delta * noise."""
    rng = np.random.default_rng(seed)
    t = {}
    for L in range(LAYERS):
        p = f"model.language_model.layers.{L}.mlp."
        for name, shape in [("experts.gate_up_proj", (E, 2 * F, H)), ("experts.down_proj", (E, H, F)),
                            ("gate.weight", (E, H))]:
            x = rng.standard_normal(shape).astype(np.float32) * 0.05
            if base is not None:
                x = base[p + name] + delta * x
            t[p + name] = x
        t[f"model.language_model.layers.{L}.input_layernorm.weight"] = np.ones(H, np.float32)
    t["model.language_model.embed_tokens.weight"] = rng.standard_normal((50, H)).astype(np.float32)
    d.mkdir(parents=True, exist_ok=True)
    names = sorted(t)
    half = len(names) // 2
    for i, chunk in enumerate([names[:half], names[half:]]):
        sio.write(d / f"model-0000{i + 1}-of-00002.safetensors",
                  {k: ("BF16", list(t[k].shape), sio.encode(t[k], "BF16")) for k in chunk})
    (d / "config.json").write_text(json.dumps({"architectures": ["Qwen3_5MoeForConditionalGeneration"],
                                               "text_config": {"model_type": "qwen3_5_moe_text", "hidden_size": H,
                                                               "num_hidden_layers": LAYERS, "num_experts": E,
                                                               "num_experts_per_tok": 2, "moe_intermediate_size": F,
                                                               "vocab_size": 50}}))
    return {k: bf16_to_f32(np.frombuffer(sio.encode(v, "BF16"), np.uint16)).reshape(v.shape) for k, v in t.items()}


class TestIO(unittest.TestCase):
    def test_bf16_roundtrip_and_rounding(self):
        x = np.array([1.0, -2.5, 3.14159, 1e-30, 65504.0, np.inf, -np.inf], np.float32)
        y = bf16_to_f32(sio.f32_to_bf16(x))
        self.assertTrue(np.allclose(y[:5], x[:5], rtol=1 / 128))
        self.assertTrue(np.isinf(y[5]) and np.isinf(y[6]))
        self.assertTrue(np.isnan(bf16_to_f32(sio.f32_to_bf16(np.array([np.nan], np.float32))))[0])
        # round to nearest even: 1 + 2^-8 is a tie between 1 and 1 + 2^-7 -> 1
        self.assertEqual(bf16_to_f32(sio.f32_to_bf16(np.array([1 + 2 ** -8], np.float32)))[0], 1.0)

    def test_write_read_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "a.safetensors"
            a = np.arange(12, dtype=np.float32).reshape(3, 4)
            sio.write(p, {"x": ("F32", [3, 4], a.tobytes()), "y": ("BF16", [3, 4], sio.encode(a, "BF16"))})
            r = LocalReader(Path(td))
            self.assertTrue(np.array_equal(r.tensor("x"), a))
            self.assertTrue(np.array_equal(r.rows("y", 1, 2), a[1:3]))
            with self.assertRaises(FileExistsError):
                sio.write(p, {"x": ("F32", [1], b"\0" * 4)})
            with self.assertRaises(IndexError):
                r.rows("x", 3)

    def test_header_parse_matches_inspector(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "a.safetensors"
            sio.write(p, {"w": ("F16", [2, 2], np.ones(4, np.float16).tobytes())})
            raw = p.read_bytes()
            h = inspector.parse_safetensors_header(raw)
            self.assertEqual(h["w"]["shape"], [2, 2])
            self.assertEqual(h["w"]["offsets"], [header_local(p)["w"].start, header_local(p)["w"].end])
            with self.assertRaises(ValueError):
                inspector.parse_safetensors_header(struct.pack("<Q", 10 ** 9))

    def test_decode_checks_size(self):
        with self.assertRaises(ValueError):
            decode(np.zeros(3, np.uint16).tobytes(), "BF16", [2, 2])


class TestInspector(unittest.TestCase):
    def test_analyze_and_compare_classes(self):
        with tempfile.TemporaryDirectory() as td:
            tiny_moe(Path(td) / "a", 1)
            d = inspector.from_local_safetensors(Path(td) / "a")
            s = inspector.analyze(d)
            self.assertEqual(s["experts"], E)
            self.assertEqual(s["moe_layers"], [0, 1])
            self.assertEqual(s["tensor_count_by_role"]["router"], LAYERS)
            d["summary"] = s
            same = inspector.compare(d, d)
            self.assertEqual(same["dimensional_class"], 1)
            other = json.loads(json.dumps(d))
            other["summary"]["experts"] = 16
            self.assertEqual(inspector.compare(d, other)["dimensional_class"], 2)
            other["summary"]["hidden_size"] = 64
            self.assertEqual(inspector.compare(d, other)["dimensional_class"], 3)

    def test_roles(self):
        self.assertEqual(inspector.role_of("model.layers.3.mlp.gate.weight"), "router")
        self.assertEqual(inspector.role_of("blk.3.ffn_gate_inp.weight"), "router")
        self.assertEqual(inspector.role_of("model.layers.3.mlp.experts.gate_up_proj"), "expert")
        self.assertEqual(inspector.role_of("blk.3.ffn_down_exps.weight"), "expert")
        self.assertEqual(inspector.role_of("model.layers.3.mlp.shared_expert.up_proj.weight"), "shared_expert")
        self.assertEqual(inspector.role_of("model.layers.0.linear_attn.in_proj_qkv.weight"), "linear_attention")
        self.assertIsNone(inspector.layer_of("mtp.layers.0.mlp.gate.weight"))


class TestMatcher(unittest.TestCase):
    def test_same_lineage_vs_unrelated(self):
        with tempfile.TemporaryDirectory() as td:
            base = tiny_moe(Path(td) / "p", 1)
            tiny_moe(Path(td) / "a", 2, base, 0.1)
            tiny_moe(Path(td) / "u", 3)
            P, A, U = (matcher.ExpertSource(LocalReader(Path(td) / x)) for x in "pau")
            self.assertTrue(P.fused)
            probe = np.random.default_rng(0).standard_normal((32, H)).astype(np.float32)
            r = matcher.compare_experts(P.expert(0, 1), A.expert(0, 1), probe)
            self.assertGreater(r["weight_cos"], 0.98)
            self.assertGreater(r["output_cos"], 0.9)
            self.assertLess(r["output_norm_rel_err_mean"], 0.2)
            same = matcher.compare_experts(P.expert(0, 1), P.expert(0, 1), probe)
            self.assertEqual(same["output_norm_rel_err_max"], 0.0)
            al = matcher.index_alignment([P.expert(1, e) for e in range(E)], [A.expert(1, e) for e in range(E)], probe)
            self.assertEqual(al["same_index_fraction"], 1.0)
            un = matcher.index_alignment([P.expert(1, e) for e in range(E)], [U.expert(1, e) for e in range(E)], probe)
            self.assertLess(abs(un["diag_mean"]), 0.3)
            tv = matcher.compare_experts(A.expert(0, 2), A.expert(0, 2), probe, P.expert(0, 2))
            self.assertAlmostEqual(tv["tv_cos"], 1.0, places=5)

    def test_permutation_is_found(self):
        rng = np.random.default_rng(5)
        ex = [matcher.Expert(rng.standard_normal((F, H)), rng.standard_normal((F, H)), rng.standard_normal((H, F)))
              for _ in range(6)]
        perm = [3, 0, 5, 1, 4, 2]
        al = matcher.index_alignment(ex, [ex[i] for i in perm], rng.standard_normal((16, H)))
        self.assertEqual(al["best_match"], [perm.index(i) for i in range(6)])


class TestGraft(unittest.TestCase):
    def _plan(self, td, ops):
        return {"target": str(td / "t"), "output": str(td / "out"), "sources": {"donor": str(td / "d"),
                "parent": str(td / "p")}, "ops": ops}

    def test_replace_interpolate_svd_and_rollback(self):
        with tempfile.TemporaryDirectory() as tdn:
            td = Path(tdn)
            p = tiny_moe(td / "p", 1)
            t = tiny_moe(td / "t", 2, p, 0.1)
            d = tiny_moe(td / "d", 3, p, 0.1)
            gu = "model.language_model.layers.1.mlp.experts.gate_up_proj"
            dn = "model.language_model.layers.0.mlp.experts.down_proj"
            ops = [{"tensor": gu, "rows": [2, 5], "from": "donor", "transform": {"kind": "replace"}},
                   {"tensor": dn, "rows": [1], "from": "donor", "transform": {"kind": "interpolate", "lam": 0.5,
                                                                              "parent": "parent"}},
                   {"tensor": dn, "rows": [3], "from": "donor", "transform": {"kind": "svd", "rank": 4}}]
            plan = self._plan(td, ops)
            self.assertEqual(graft.check(plan), [])
            rep = graft.apply(plan)
            g = LocalReader(td / "out")
            bf = lambda x: bf16_to_f32(sio.f32_to_bf16(x))  # noqa: E731
            self.assertTrue(np.array_equal(g.rows(gu, 2)[0], d[gu][2]))
            self.assertTrue(np.array_equal(g.rows(gu, 0)[0], t[gu][0]))       # untouched row
            exp = bf(t[dn][1] + 0.5 * (d[dn][1] - p[dn][1]))
            self.assertTrue(np.allclose(g.rows(dn, 1)[0], exp, atol=1e-6))
            self.assertLessEqual(np.linalg.matrix_rank(g.rows(dn, 3)[0].astype(np.float64), tol=1e-2), 4)
            # every untouched tensor is bit-identical
            T = LocalReader(td / "t")
            for name in T.refs:
                if name not in (gu, dn):
                    self.assertTrue(np.array_equal(T.tensor(name), g.tensor(name)), name)
            self.assertTrue(all(o["before_sha256"] != o["after_sha256"] for o in rep["ops"]))
            # rollback reproduces the original bytes of the changed tensors
            graft.rollback(td / "out", td / "restored")
            R = LocalReader(td / "restored")
            for name in T.refs:
                self.assertTrue(np.array_equal(T.tensor(name), R.tensor(name)), name)

    def test_check_catches_problems(self):
        with tempfile.TemporaryDirectory() as tdn:
            td = Path(tdn)
            p = tiny_moe(td / "p", 1)
            tiny_moe(td / "t", 2, p, 0.1)
            tiny_moe(td / "d", 3, p, 0.1)
            gu = "model.language_model.layers.1.mlp.experts.gate_up_proj"
            dn = "model.language_model.layers.1.mlp.experts.down_proj"
            bad = self._plan(td, [{"tensor": gu, "rows": [99], "from": "donor"},
                                  {"tensor": gu, "rows": [1], "from": "nobody"},
                                  {"tensor": gu, "rows": [1], "from": "donor", "from_tensor": dn},
                                  {"tensor": "missing", "rows": [1], "from": "donor"}])
            probs = graft.check(bad)
            self.assertEqual(len(probs), 4, probs)
            with self.assertRaises(graft.GraftError):
                graft.apply(bad)
            self.assertFalse((td / "out").exists())


if __name__ == "__main__":
    unittest.main()
