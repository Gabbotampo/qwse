"""Tests of qwse_p4.gguf_patch on tiny SYNTHETIC GGUF files only (level S; no real checkpoint is read or written).

  cd phase4 && python -m unittest tests.test_gguf_patch -v
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from qwse_p4 import gguf_patch as gp  # noqa: E402
from gguf import GGUFReader, GGUFWriter  # noqa: E402  (gguf-py of the llama.cpp fork, path set by gguf_patch)
from gguf.constants import GGMLQuantizationType as T  # noqa: E402

E, F, H = 4, 256, 256           # experts, expert width, hidden size (K-quants need rows of 256)
Q = gp.Quantiser()


class Src:
    """A synthetic donor or reference: matrix(layer, expert, m) in the GGUF row orientation."""

    def __init__(self, mats: dict):
        self.m = mats

    def matrix(self, L, e, m):
        return self.m[(L, e, m)]


def make(d: Path, name: str = "base.gguf", alignment: int | None = None, seed: int = 0):
    """Two MoE layers: layer 0 gate/up Q4_K, down Q6_K; layer 1 all Q4_K; plus F32 router, embeddings, norm.
    The stored base is the quantised 'official' weights, as for the real base. Returns path, sha256 and the
    float reference weights."""
    rng = np.random.default_rng(seed)
    w = GGUFWriter(str(d / name), "qwen35moe")
    w.add_string("general.name", "synthetic")
    w.add_uint32("qwen35moe.expert_count", E)
    if alignment:
        w.add_custom_alignment(alignment)
    w.add_tensor("token_embd.weight", rng.standard_normal((16, H)).astype(np.float32))
    ref = {}
    for L, down_t in ((0, T.Q6_K), (1, T.Q4_K)):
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
    p = d / name
    return p, gp.sha256_file(p), ref


def deq(path: Path, name: str, e: int) -> np.ndarray:
    lay = gp.parse(path)
    t = next(x for x in lay.tensors if x.name == name)
    raw = np.memmap(path, dtype=np.uint8, mode="r")[lay.data_start + t.offset: lay.data_start + t.offset + t.nbytes]
    per = t.nbytes // t.dims[-1]
    return gp.decode(np.asarray(raw[e * per:(e + 1) * per]), t.type, t.dims[1], t.dims[0])


def cos(a, b):
    a, b = a.ravel().astype(np.float64), b.ravel().astype(np.float64)
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


class GGUFPatchTest(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp(prefix="qwse_patch_"))
        self.base, self.sha, self.ref = make(self.d)
        rng = np.random.default_rng(1)
        self.donor = Src({k: v + 0.065 * np.linalg.norm(v) / np.sqrt(v.size) * rng.standard_normal(v.shape).astype(np.float32)
                          for k, v in self.ref.items()})            # a 6.5 % change, like AgentWorld's
        self.reference = Src(self.ref)

    def tearDown(self):
        shutil.rmtree(self.d)

    def spec(self, ops):
        return {"base": str(self.base), "base_sha256": self.sha, "ops": ops,
                "sources": {"donor": "synthetic", "reference": "synthetic"}}

    def test_parse_matches_gguf_py(self):
        lay, r = gp.parse(self.base), GGUFReader(self.base, "r")
        self.assertEqual([t.name for t in lay.tensors], [t.name for t in r.tensors])
        for a, b in zip(lay.tensors, r.tensors):
            self.assertEqual(a.type, int(b.tensor_type))
            self.assertEqual(lay.data_start + a.offset, int(b.data_offset))
            self.assertEqual(a.nbytes, int(b.n_bytes))

    def test_I0_identity_file_and_hash_only(self):
        m = gp.build(self.spec([]), self.d / "i0.gguf")
        self.assertTrue(m["identical_to_base"])
        self.assertEqual(gp.sha256_file(self.d / "i0.gguf"), self.sha)
        h = gp.build(self.spec([]), None)                       # I0 on a large file: hash only, no disk
        self.assertEqual(h["output_sha256"], self.sha)
        self.assertFalse((self.d / "None").exists())

    def test_I0_identity_with_custom_alignment(self):
        base, sha, _ = make(self.d, "b64.gguf", alignment=64)
        m = gp.build({"base": str(base), "base_sha256": sha, "ops": []}, None)
        self.assertEqual(m["output_sha256"], sha)

    def test_inconsistent_alignment_is_refused(self):
        # a file whose metadata says 64 but whose data are laid out at 32: identity cannot be guaranteed
        rng = np.random.default_rng(3)
        w = GGUFWriter(str(self.d / "odd.gguf"), "qwen35moe")
        w.add_uint32("general.alignment", 64)
        w.add_tensor("a.weight", rng.standard_normal(40).astype(np.float32))
        w.add_tensor("b.weight", rng.standard_normal(16).astype(np.float32))
        w.write_header_to_file()
        w.write_kv_data_to_file()
        w.write_tensors_to_file()
        w.close()
        p = self.d / "odd.gguf"
        with self.assertRaises(gp.PatchError):
            gp.build({"base": str(p), "base_sha256": gp.sha256_file(p), "ops": []}, None)

    def test_input_integrity_and_refusals(self):
        bad = self.spec([])
        bad["base_sha256"] = "0" * 64
        with self.assertRaises(gp.PatchError):
            gp.build(bad, self.d / "x.gguf")
        gp.build(self.spec([]), self.d / "y.gguf")
        with self.assertRaises(gp.PatchError):                  # never overwrite
            gp.build(self.spec([]), self.d / "y.gguf")
        old = gp.REAL_LIMIT
        try:
            gp.REAL_LIMIT = 1000                                # a "real" checkpoint is refused without allow_real
            with self.assertRaises(gp.PatchError):
                gp.build(self.spec([]), None)
        finally:
            gp.REAL_LIMIT = old
        with self.assertRaises(gp.PatchError):
            gp.build(self.spec([{"layer": 0, "mode": "bogus", "target_type": "Q8_0"}]), None)
        with self.assertRaises(gp.PatchError):                  # C8 is all experts or nothing
            gp.build(self.spec([{"layer": 0, "mode": "requant", "target_type": "Q8_0", "experts": [0]}]), None)
        with self.assertRaises(gp.PatchError):                  # delta needs both sources
            gp.build(self.spec([{"layer": 0, "mode": "delta", "lam": 1.0, "target_type": "Q8_0"}]), None)

    def test_C8_requant_only(self):
        out = self.d / "c8.gguf"
        m = gp.build(self.spec([{"layer": 1, "mode": "requant", "target_type": "Q8_0"}]), out)
        self.assertTrue(gp.verify(self.base, out, m)["ok"])
        r = {t.name: t for t in GGUFReader(out, "r").tensors}  # llama.cpp's reader opens it
        for mm in ("gate", "up", "down"):
            self.assertEqual(r[f"blk.1.{gp.MATRIX[mm]}.weight"].tensor_type, T.Q8_0)
            self.assertEqual(r[f"blk.0.{gp.MATRIX[mm]}.weight"].tensor_type,
                             T.Q6_K if mm == "down" else T.Q4_K)
            for e in range(E):
                a, b = deq(self.base, f"blk.1.{gp.MATRIX[mm]}.weight", e), deq(out, f"blk.1.{gp.MATRIX[mm]}.weight", e)
                self.assertLess(np.linalg.norm(b - a) / np.linalg.norm(a), 0.01)
        ch = [t for t in m["tensors"] if t["changed"]]
        self.assertEqual(len(ch), 3)
        self.assertFalse(m["identical_to_base"])

    def test_delta_lambda(self):
        for lam in (0.5, 1.0):
            out = self.d / f"d{lam}.gguf"
            m = gp.build(self.spec([{"layer": 0, "mode": "delta", "lam": lam, "target_type": "Q8_0"}]), out,
                         donor=self.donor, reference=self.reference)
            self.assertTrue(gp.verify(self.base, out, m)["ok"], lam)
            for mm in ("gate", "up", "down"):
                n = f"blk.0.{gp.MATRIX[mm]}.weight"
                for e in range(E):
                    wb = deq(self.base, n, e)
                    want = lam * (self.donor.matrix(0, e, mm) - self.reference.matrix(0, e, mm))
                    landed = deq(out, n, e) - gp.decode(np.frombuffer(Q.encode(wb, int(T.Q8_0)), np.uint8),
                                                        int(T.Q8_0), *wb.shape)
                    self.assertGreater(cos(landed, want), 0.9, (lam, mm, e))
                    ret = float(landed.ravel() @ want.ravel() / (want.ravel() @ want.ravel()))
                    self.assertAlmostEqual(ret, 1.0, delta=0.05)
            self.assertTrue(all(not t["changed"] for t in m["tensors"] if t["name"].startswith("blk.1.")))

    def test_expert_subset_needs_explicit_approval(self):
        op = {"layer": 0, "mode": "delta", "lam": 1.0, "target_type": "Q8_0", "experts": [1, 3]}
        with self.assertRaises(gp.PatchError):
            gp.build(self.spec([op]), None, donor=self.donor, reference=self.reference)
        out = self.d / "sub.gguf"
        m = gp.build(self.spec([{**op, "allow_reencode_unmodified": True}]), out,
                     donor=self.donor, reference=self.reference)
        t = next(x for x in m["tensors"] if x["name"] == "blk.0.ffn_gate_exps.weight")
        self.assertEqual([x["selected"] for x in t["experts"]], [False, True, False, True])
        wb = deq(self.base, "blk.0.ffn_gate_exps.weight", 0)
        self.assertLess(np.linalg.norm(deq(out, "blk.0.ffn_gate_exps.weight", 0) - wb) / np.linalg.norm(wb), 0.01)

    def test_determinism(self):
        op = [{"layer": 0, "mode": "delta", "lam": 0.5, "target_type": "Q8_0"}]
        a = gp.build(self.spec(op), None, donor=self.donor, reference=self.reference)
        b = gp.build(self.spec(op), None, donor=self.donor, reference=self.reference)
        self.assertEqual(a["output_sha256"], b["output_sha256"])

    def test_backup_and_rollback(self):
        out = self.d / "v.gguf"
        m = gp.build(self.spec([{"layer": 0, "mode": "delta", "lam": 1.0, "target_type": "Q8_0"}]), out,
                     donor=self.donor, reference=self.reference, backup_dir=self.d / "backup")
        self.assertEqual(len(m["backup"]["files"]), 3)
        rb = gp.rollback(m, self.d / "restored.gguf")
        self.assertTrue(rb["rollback_matches_base"])
        self.assertEqual(gp.sha256_file(self.d / "restored.gguf"), self.sha)
        p = self.d / "backup" / "blk.0.ffn_up_exps.weight.bin"
        b = bytearray(p.read_bytes())
        b[10] ^= 1
        p.write_bytes(bytes(b))
        with self.assertRaises(gp.PatchError):
            gp.rollback(m, None)

    def test_verify_detects_tampering(self):
        out = self.d / "c8.gguf"
        m = gp.build(self.spec([{"layer": 1, "mode": "requant", "target_type": "Q8_0"}]), out)
        bad = self.d / "bad.gguf"
        shutil.copy(out, bad)
        lay = gp.parse(bad)
        t = next(x for x in lay.tensors if x.name == "token_embd.weight")
        with open(bad, "r+b") as fh:
            fh.seek(lay.data_start + t.offset + 5)
            c = fh.read(1)
            fh.seek(-1, 1)
            fh.write(bytes([c[0] ^ 0xFF]))
        v = gp.verify(self.base, bad, m)
        self.assertFalse(v["ok"])
        self.assertTrue(any("token_embd" in p for p in v["problems"]))
        self.assertTrue(json.loads((self.d / "c8.gguf.patch.json").read_text())["output_sha256"])


if __name__ == "__main__":
    unittest.main()
