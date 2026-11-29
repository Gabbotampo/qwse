"""Synthetic tests of streaming_merger.py: artificial arrays only, no real weights, no network.

  QWSE_TEST_TMP=<scratch dir> python -I -B test_streaming_merger.py -v
"""
from __future__ import annotations

import hashlib
import json
import os
import socket
import struct
import sys
import tempfile
import tracemalloc
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import streaming_merger as sm  # noqa: E402

TMP = os.environ.get("QWSE_TEST_TMP") or None
E, F2, H, F = 8, 16, 12, 8          # experts, 2*ffn, hidden, ffn (small stand-ins for 256, 1024, 2048, 512)
LAYERS = 2


def write_st(path, tensors: dict):
    """tensors: name -> (dtype, shape, raw bytes)."""
    header, off = {}, 0
    for n, (dt, sh, raw) in tensors.items():
        header[n] = {"dtype": dt, "shape": list(sh), "data_offsets": [off, off + len(raw)]}
        off += len(raw)
    hb = json.dumps(header).encode()
    hb += b" " * (-len(hb) % 8)
    with open(path, "wb") as f:
        f.write(struct.pack("<Q", len(hb)) + hb)
        for n, (dt, sh, raw) in tensors.items():
            f.write(raw)


def synth(seed, unfused=False, scale=1.0):
    rng = np.random.default_rng(seed)
    t, arrays = {}, {}
    for L in range(LAYERS):
        p = f"model.language_model.layers.{L}"
        gu = (rng.standard_normal((E, F2, H)) * 0.02 * scale).astype(np.float32)
        dn = (rng.standard_normal((E, H, F)) * 0.02 * scale).astype(np.float32)
        arrays[(L, "gate_up_proj")], arrays[(L, "down_proj")] = gu, dn
        if unfused:
            for e in range(E):
                t[f"{p}.mlp.experts.{e}.gate_proj.weight"] = ("BF16", (F2 // 2, H), sm.f32_to_bf16(gu[e, :F2 // 2]))
                t[f"{p}.mlp.experts.{e}.up_proj.weight"] = ("BF16", (F2 // 2, H), sm.f32_to_bf16(gu[e, F2 // 2:]))
                t[f"{p}.mlp.experts.{e}.down_proj.weight"] = ("BF16", (H, F), sm.f32_to_bf16(dn[e]))
        else:
            t[f"{p}.mlp.experts.gate_up_proj"] = ("BF16", (E, F2, H), sm.f32_to_bf16(gu))
            t[f"{p}.mlp.experts.down_proj"] = ("BF16", (E, H, F), sm.f32_to_bf16(dn))
        r = (rng.standard_normal((E, H)) * 0.02).astype(np.float32)
        t[f"{p}.mlp.gate.weight"] = ("BF16", (E, H), sm.f32_to_bf16(r))
        t[f"{p}.input_layernorm.weight"] = ("F32", (H,), rng.standard_normal(H).astype(np.float32).tobytes())
    return t


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def data_part(p):
    raw = Path(p).read_bytes()
    n = struct.unpack("<Q", raw[:8])[0]
    return json.loads(raw[8:8 + n]), raw[8 + n:]


class MergerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._gai = socket.getaddrinfo
        socket.getaddrinfo = lambda *a, **k: (_ for _ in ()).throw(OSError("no network in tests"))
        cls.tmp = tempfile.TemporaryDirectory(dir=TMP)
        d = Path(cls.tmp.name)
        cls.base, cls.parent, cls.d1, cls.d2u = d / "base.safetensors", d / "parent.safetensors", d / "d1.safetensors", d / "d2u.safetensors"
        write_st(cls.parent, synth(1))
        write_st(cls.base, synth(1))                                  # base = parent here (like H vs Q36 up to δ)
        write_st(cls.d1, synth(2))
        write_st(cls.d2u, synth(3, unfused=True))                     # unfused donor layout

    @classmethod
    def tearDownClass(cls):
        socket.getaddrinfo = cls._gai
        cls.tmp.cleanup()

    def out(self, name):
        return Path(self.tmp.name) / name

    def recipe(self, lam1, lam2=None, method="task_arithmetic", density=1.0, seed=7):
        r = {"method": method, "density": density, "seed": seed, "donors": {"d1": {"lambda": lam1}}}
        if lam2 is not None:
            r["donors"]["d2u"] = {"lambda": lam2}
        return r

    def donors(self, two=False):
        return {"d1": [self.d1], **({"d2u": [self.d2u]} if two else {})}

    def test_01_zero_coefficients_reproduce_base_bit_for_bit(self):
        o = self.out("zero.safetensors")
        sm.merge(self.recipe({}, {}), [self.base], [self.parent], self.donors(two=True), o)   # both donors declared
        hb, db = data_part(self.base)
        ho, do = data_part(o)
        # per tensor, by name: tensor order in the file and absolute offsets may legitimately differ
        self.assertEqual(hb.get("__metadata__"), ho.get("__metadata__"))      # fixture metadata (if any) preserved
        nb, no = set(hb) - {"__metadata__"}, set(ho) - {"__metadata__"}
        self.assertEqual(nb, no)                                              # no missing or extra tensor
        for n in sorted(nb):
            self.assertEqual(hb[n]["dtype"], ho[n]["dtype"], n)
            self.assertEqual(hb[n]["shape"], ho[n]["shape"], n)
            self.assertEqual(db[slice(*hb[n]["data_offsets"])], do[slice(*ho[n]["data_offsets"])], n)   # bit for bit
        self.assertEqual(len(db), len(do))

    def test_02_single_expert_merge_touches_only_that_expert(self):
        o = self.out("one.safetensors")
        sm.merge(self.recipe({"experts@L1:e3": 0.5}), [self.base], [self.parent], self.donors(), o)
        ob, b, d1, p = sm.Model([o]), sm.Model([self.base]), sm.Model([self.d1]), sm.Model([self.parent])
        for L in range(LAYERS):
            for comp in ("gate_up_proj", "down_proj"):
                for e in range(E):
                    _, _, x = ob.expert_slice(f"model.language_model.layers.{L}", comp, e)
                    _, _, y = b.expert_slice(f"model.language_model.layers.{L}", comp, e)
                    if (L, e) == (1, 3):
                        _, _, dd = d1.expert_slice(f"model.language_model.layers.{L}", comp, e)
                        _, _, pp = p.expert_slice(f"model.language_model.layers.{L}", comp, e)
                        ref = sm.f32_to_bf16(sm.bf16_to_f32(y) + 0.5 * (sm.bf16_to_f32(dd) - sm.bf16_to_f32(pp)))
                        self.assertEqual(x, ref)
                        self.assertNotEqual(x, y)
                    else:
                        self.assertEqual(x, y, (L, comp, e))
        for n in ("model.language_model.layers.0.mlp.gate.weight", "model.language_model.layers.1.input_layernorm.weight"):
            self.assertEqual(ob.loc[n].read(*ob.tensor_info(n)[2:]), b.loc[n].read(*b.tensor_info(n)[2:]))

    def test_03_unfused_donor_equals_fused_layout(self):
        rng_fused = Path(self.tmp.name) / "d2f.safetensors"
        write_st(rng_fused, synth(3, unfused=False))
        a, b = sm.Model([self.d2u]), sm.Model([rng_fused])
        for comp in ("gate_up_proj", "down_proj"):
            for e in range(E):
                self.assertEqual(a.expert_slice("model.language_model.layers.0", comp, e),
                                 b.expert_slice("model.language_model.layers.0", comp, e))

    def test_04_gate_up_down_all_merged_against_full_array_reference(self):
        o = self.out("all.safetensors")
        sm.merge(self.recipe({"experts": 0.3}, {"experts": 0.2}), [self.base], [self.parent], self.donors(two=True), o)
        hb, db = data_part(o)
        B, P, D1, D2 = synth(1), synth(1), synth(2), synth(3)
        for L in range(LAYERS):
            for comp in ("gate_up_proj", "down_proj"):
                n = f"model.language_model.layers.{L}.mlp.experts.{comp}"
                # same float32 order as the merger: base + (0 + l1 * t1 + l2 * t2)
                ref = sm.bf16_to_f32(B[n][2]) + (0 + 0.3 * (sm.bf16_to_f32(D1[n][2]) - sm.bf16_to_f32(P[n][2])) + 0.2 * (sm.bf16_to_f32(D2[n][2]) - sm.bf16_to_f32(P[n][2])))
                a, z = hb[n]["data_offsets"]
                self.assertEqual(db[a:z], sm.f32_to_bf16(ref))

    def test_05_shape_and_dtype_mismatches_refused(self):
        bad = Path(self.tmp.name) / "bad.safetensors"
        t = synth(4)
        t["model.language_model.layers.0.mlp.experts.down_proj"] = ("BF16", (E, H, F + 1), sm.f32_to_bf16(np.zeros((E, H, F + 1), np.float32)))
        write_st(bad, t)
        with self.assertRaises(ValueError):
            sm.merge(self.recipe({"experts": 0.5}), [self.base], [self.parent], {"d1": [bad]}, self.out("x.safetensors"))
        bad2 = Path(self.tmp.name) / "bad2.safetensors"
        t = synth(4)
        t["model.language_model.layers.0.mlp.gate.weight"] = ("F32", (E, H), np.zeros((E, H), np.float32).tobytes())
        write_st(bad2, t)
        with self.assertRaises(ValueError):
            sm.merge(self.recipe({"router": 0.5}), [self.base], [self.parent], {"d1": [bad2]}, self.out("y.safetensors"))
        bad3 = Path(self.tmp.name) / "bad3.safetensors"
        t = synth(4)
        t["model.language_model.layers.0.input_layernorm.weight"] = ("F16", (H,), np.zeros(H, np.float16).tobytes())
        write_st(bad3, t)
        with self.assertRaises(ValueError):
            sm.merge(self.recipe({}), [bad3], [self.parent], self.donors(), self.out("z.safetensors"))

    def test_06_deterministic_and_seeded(self):
        h = []
        for k in range(2):
            o = self.out(f"det{k}.safetensors")
            sm.merge(self.recipe({"experts": 0.5}, {"experts": 0.5}, method="dare", density=0.5, seed=11), [self.base], [self.parent], self.donors(two=True), o)
            h.append(sha_file(o))
        self.assertEqual(h[0], h[1])
        o = self.out("det_other_seed.safetensors")
        sm.merge(self.recipe({"experts": 0.5}, {"experts": 0.5}, method="dare", density=0.5, seed=12), [self.base], [self.parent], self.donors(two=True), o)
        self.assertNotEqual(sha_file(o), h[0])
        t1, t2 = self.out("ties1.safetensors"), self.out("ties2.safetensors")
        for t in (t1, t2):
            sm.merge(self.recipe({"experts": 1.0}, {"experts": 1.0}, method="ties", density=0.3), [self.base], [self.parent], self.donors(two=True), t)
        self.assertEqual(sha_file(t1), sha_file(t2))

    def test_07_zero_lambda_on_arithmetic_path_is_identity(self):
        """lambda = 0 for one donor while another is non-zero elsewhere: the zero-lambda experts stay bit-identical."""
        o = self.out("mixed.safetensors")
        sm.merge(self.recipe({"experts@L0": 0.0, "experts@L1": 0.4}), [self.base], [self.parent], self.donors(), o)
        a, b = sm.Model([o]), sm.Model([self.base])
        for e in range(E):
            self.assertEqual(a.expert_slice("model.language_model.layers.0", "gate_up_proj", e),
                             b.expert_slice("model.language_model.layers.0", "gate_up_proj", e))

    def test_08_recipe_and_hashes(self):
        r = self.recipe({"experts@L1:e3": 0.5})
        o = self.out("rec.safetensors")
        hashes, stats = sm.merge(r, [self.base], [self.parent], self.donors(), o)
        manifest = {"recipe": r, "recipe_sha256": sm.recipe_hash(r), "inputs": {p.name: sha_file(p) for p in (self.base, self.parent, self.d1)},
                    "output_sha256": sha_file(o), "tensor_sha256": hashes}
        o2 = self.out("rec2.safetensors")
        hashes2, _ = sm.merge(json.loads(json.dumps(manifest["recipe"])), [self.base], [self.parent], self.donors(), o2)
        self.assertEqual(sha_file(o2), manifest["output_sha256"])
        self.assertEqual(hashes2, hashes)
        self.assertEqual(len(manifest["recipe_sha256"]), 64)

    def test_09_streaming_memory_bounded(self):
        """A larger synthetic layer (64 experts x 256 x 512 BF16 = 16 MiB per tensor): peak traced memory stays a few
        slices, far below one whole tensor."""
        global E, F2, H, F
        old = (E, F2, H, F)
        E, F2, H, F = 64, 256, 512, 128
        try:
            d = Path(self.tmp.name)
            for name, seed in (("bb", 21), ("pp", 21), ("dd", 22)):
                write_st(d / f"{name}.safetensors", synth(seed))
            tensor_bytes = E * F2 * H * 2
            tracemalloc.start()
            _, stats = sm.merge(self.recipe({"experts": 0.5}), [d / "bb.safetensors"], [d / "pp.safetensors"], {"d1": [d / "dd.safetensors"]}, d / "big_out.safetensors")
            peak = tracemalloc.get_traced_memory()[1]
            tracemalloc.stop()
            print(f"\n    tensor {tensor_bytes / 2**20:.0f} MiB, traced peak {peak / 2**20:.2f} MiB, bytes read {stats['bytes_read']}", file=sys.stderr)
            self.assertLess(peak, tensor_bytes / 4)
        finally:
            E, F2, H, F = old


if __name__ == "__main__":
    unittest.main()
