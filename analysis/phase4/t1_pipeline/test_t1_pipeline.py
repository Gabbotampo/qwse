"""Synthetic tests of t1_pipeline.py: tiny GGUF files written with gguf-py (level S). No real checkpoint is read or
written; the frozen gguf_patch.py does the builds. The fixture generator follows phase4/tests/test_gguf_patch.py
`make` (copied here so that the guarded phase4/tests package is not imported).

  python -I -B test_t1_pipeline.py -v
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1_pipeline as tp  # noqa: E402

gp = tp.gp
from gguf import GGUFWriter  # noqa: E402  (gguf-py of the llama.cpp fork; path set by gguf_patch)
from gguf.constants import GGMLQuantizationType as T  # noqa: E402

E, F, H = 4, 256, 256
Q = gp.Quantiser()
LAYERS = (30, 31)                        # the band's first two layer numbers, so the sampling formula is exercised


class Src:
    def __init__(self, mats):
        self.m = mats

    def matrix(self, L, e, m):
        return self.m[(L, e, m)]


def make(d: Path, seed=0):
    """Two MoE layers (30: gate/up Q4_K, down Q6_K; 31: all Q4_K), F32 routers, embeddings and a norm."""
    rng = np.random.default_rng(seed)
    w = GGUFWriter(str(d / "base.gguf"), "qwen35moe")
    w.add_string("general.name", "synthetic")
    w.add_uint32("qwen35moe.expert_count", E)
    w.add_tensor("token_embd.weight", rng.standard_normal((16, H)).astype(np.float32))
    ref = {}
    for L, down_t in ((30, T.Q6_K), (31, T.Q4_K)):
        w.add_tensor(f"blk.{L}.ffn_gate_inp.weight", rng.standard_normal((E, H)).astype(np.float32))
        for m, shape, ty in (("gate", (F, H), T.Q4_K), ("up", (F, H), T.Q4_K), ("down", (H, F), down_t)):
            rows = []
            for e in range(E):
                x = (rng.standard_normal(shape) * 0.02).astype(np.float32)
                ref[(L, e, m)] = x
                rows.append(np.frombuffer(Q.encode(x, int(ty)), dtype=np.uint8).reshape(shape[0], -1))
            w.add_tensor(f"blk.{L}.{gp.MATRIX[m]}.weight", np.stack(rows), raw_dtype=ty)
    w.add_tensor("output_norm.weight", np.ones(H, dtype=np.float32))
    w.write_header_to_file()
    w.write_kv_data_to_file()
    w.write_tensors_to_file()
    w.close()
    p = d / "base.gguf"
    return p, gp.sha256_file(p), ref


def identity_of(path):
    """A base_identity-style record of a GGUF: name, type, sha256 per tensor."""
    lay = gp.parse(path)
    mm = np.memmap(path, dtype=np.uint8, mode="r")
    return [{"name": t.name, "type": gp.GGMLQuantizationType(t.type).name,
             "sha256": hashlib.sha256(bytes(mm[lay.data_start + t.offset: lay.data_start + t.offset + t.nbytes])).hexdigest()}
            for t in lay.tensors]


def ops(mode, lam=None):
    o = []
    for L in LAYERS:
        x = {"layer": L, "mode": mode, "target_type": "Q8_0", "matrices": ["gate", "up", "down"], "experts": "all"}
        if lam is not None:
            x["lam"] = lam
        o.append(x)
    return o


class T1PipelineTests(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp(prefix="qwse_t1p_"))
        self.base, self.sha, self.ref = make(self.d)
        rng = np.random.default_rng(1)
        self.donor = Src({k: v + 0.065 * np.linalg.norm(v) / np.sqrt(v.size) * rng.standard_normal(v.shape).astype(np.float32)
                          for k, v in self.ref.items()})            # a 6.5 % change, like AgentWorld's
        self.reference = Src(self.ref)
        self.identity = identity_of(self.base)

    def tearDown(self):
        shutil.rmtree(self.d)

    def spec(self, o):
        return {"base": str(self.base), "base_sha256": self.sha, "ops": o, "sources": {"donor": "synthetic", "reference": "synthetic"}}

    # -- the frozen inputs
    def test_01_frozen_spec_and_tool(self):
        spec = tp.load_spec()
        self.assertEqual(spec["version"], "t1a-spec-v2")
        self.assertEqual(tp.check_tool(spec), spec["tools"]["patch"]["sha256"])
        self.assertEqual(set(spec["configs"]), {"I0", "C8", "T1a_lam0.5", "T1a_lam1.0"})
        bad = self.d / "spec.json"
        bad.write_text(json.dumps(spec))                                  # a copy is not the frozen file
        with self.assertRaises(Exception):
            tp.load_spec(bad)

    def test_02_sampling_formula(self):
        self.assertEqual(tp.sampled(30, 256), [(37 * 30 + 16 * k) % 256 for k in range(16)])
        self.assertEqual(len(set(tp.sampled(39, 256))), 16)
        self.assertEqual(tp.sampled(30, E), [(37 * 30) % E])               # deduplicated on 4 experts

    # -- plan (header only) against a real build
    def test_03_plan_predicts_the_build_exactly(self):
        for o in (ops("requant"), ops("delta", 0.5)):
            with self.subTest(mode=o[0]["mode"]):
                p = tp.plan(self.base, self.spec(o))
                out = self.d / f"plan_{o[0]['mode']}.gguf"
                man = gp.build(self.spec(o), out, donor=self.donor, reference=self.reference)
                self.assertEqual(p["expected_output_bytes"], out.stat().st_size)
                self.assertEqual(p["unchanged"], p["tensors_total"] - 6)
                self.assertEqual({r["type_out"] for r in p["rewritten"]}, {"Q8_0"})
                self.assertEqual(len(p["rewritten"]), 6)
                self.assertEqual(man["output_bytes"], out.stat().st_size)

    # -- C8
    def test_04_C8_accepted(self):
        o = ops("requant")
        exp = tp.plan(self.base, self.spec(o))["expected_output_bytes"]
        man, rep = tp.build_and_accept("C8", self.spec(o), self.d / "c8.gguf", self.identity, exp)
        self.assertTrue(rep["ok"], rep["items"])
        self.assertTrue(all(r["drift"] <= tp.DRIFT_MAX for r in rep["matrices"]))
        self.assertEqual(rep["unchanged_checked"], len(self.identity) - 6)
        self.assertTrue((self.d / "c8.gguf.acceptance.json").exists())

    # -- T1-a, both lambdas of the spec
    def test_05_T1a_lam_05_and_10_accepted(self):
        for lam in (0.5, 1.0):
            with self.subTest(lam=lam):
                o = ops("delta", lam)
                exp = tp.plan(self.base, self.spec(o))["expected_output_bytes"]
                man, rep = tp.build_and_accept("T1a", self.spec(o), self.d / f"t1a_{lam}.gguf", self.identity, exp,
                                               self.donor, self.reference, lam)
                self.assertTrue(rep["ok"], (rep["items"], rep["matrices"][:2]))
                self.assertTrue(all(r["recomputed_equal"] for r in rep["matrices"]))
                self.assertTrue(all(0.99 <= r["retention"] <= 1.01 for r in rep["matrices"]))
                self.assertTrue(all(r["cos"] >= tp.COS_MIN[lam] for r in rep["matrices"]))

    def test_06_lambda_zero_equals_the_C8_control(self):
        a = gp.build(self.spec(ops("delta", 0.0)), self.d / "lam0.gguf", donor=self.donor, reference=self.reference)
        b = gp.build(self.spec(ops("requant")), self.d / "c8b.gguf")
        self.assertEqual(a["output_sha256"], b["output_sha256"])          # lam 0 = C8 bit for bit (Q8_0 of deq(base))

    def test_07_reproducible(self):
        h = [gp.build(self.spec(ops("delta", 0.5)), self.d / f"r{i}.gguf", donor=self.donor,
                      reference=self.reference)["output_sha256"] for i in range(2)]
        self.assertEqual(h[0], h[1])

    # -- the acceptance must fail when it should
    def test_08_acceptance_detects_problems(self):
        o = ops("delta", 0.5)
        exp = tp.plan(self.base, self.spec(o))["expected_output_bytes"]
        out = self.d / "t.gguf"
        man = gp.build(self.spec(o), out, donor=self.donor, reference=self.reference)
        good = tp.accept("T1a", self.base, out, man, self.identity, exp, self.donor, self.reference, 0.5)
        self.assertTrue(good["ok"])
        cases = {
            "wrong expected bytes": dict(expected_bytes=exp + 32),
            "wrong lambda": dict(lam=1.0),
            "another donor": dict(donor=Src({k: v * 1.1 for k, v in self.donor.m.items()})),
        }
        for label, kw in cases.items():
            with self.subTest(case=label):
                args = dict(kind="T1a", base=self.base, out=out, man=man, identity=self.identity, expected_bytes=exp,
                            donor=self.donor, reference=self.reference, lam=0.5) | kw
                self.assertFalse(tp.accept(**args)["ok"])
        ident = [dict(r) for r in self.identity]
        ident[0]["sha256"] = "0" * 64                                     # identity record disagrees
        self.assertFalse(tp.accept("T1a", self.base, out, man, ident, exp, self.donor, self.reference, 0.5)["ok"])
        lay = gp.parse(out)                                               # tamper with an unchanged tensor's bytes
        t = next(x for x in lay.tensors if x.name == "output_norm.weight")
        b = bytearray(out.read_bytes())
        b[lay.data_start + t.offset] ^= 1
        out.write_bytes(bytes(b))
        bad = tp.accept("T1a", self.base, out, man, self.identity, exp, self.donor, self.reference, 0.5)
        self.assertFalse(bad["items"]["gguf_patch.verify"])
        self.assertFalse(bad["items"]["unchanged == base_identity"])

    def test_09_C8_drift_bound_fails_on_a_wrong_base(self):
        o = ops("requant")
        exp = tp.plan(self.base, self.spec(o))["expected_output_bytes"]
        out = self.d / "c8.gguf"
        man = gp.build(self.spec(o), out)
        od = self.d / "other"
        od.mkdir()
        other, _, _ = make(od, seed=7)
        rep = tp.accept("C8", other, out, man, self.identity, exp)
        self.assertFalse(rep["ok"])

    def test_10_real_bases_refused_without_authorisation(self):
        spec = tp.load_spec()
        cfg = spec["configs"]["C8"]["gguf_patch_spec"]
        base = tp.ROOT / cfg["base"]
        if not base.exists():
            self.skipTest("real base not present")
        with self.assertRaises(gp.PatchError):                            # refused before any hash or read of data
            gp.build(cfg | {"base": str(base)}, None, allow_real=False)


if __name__ == "__main__":
    unittest.main()
