"""Synthetic tests of the metadata, tensor-order and provenance handling of streaming_merger.py: artificial arrays
only, no real weights, no network.

  QWSE_TEST_TMP=<scratch dir> python -I -B test_streaming_merger_metadata.py -v
"""
from __future__ import annotations

import hashlib
import json
import os
import socket
import struct
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import streaming_merger as sm  # noqa: E402
import test_streaming_merger as base_tests  # noqa: E402  (fixture generator and writer of the main suite)

TMP = os.environ.get("QWSE_TEST_TMP") or None
synth = base_tests.synth
EXPERTS = "model.language_model.layers.{L}.mlp.experts.{c}"


def write_st(path, tensors: dict, metadata=None, order=None):
    """tensors: name -> (dtype, shape, raw bytes); metadata goes first in the header, like the reference writer."""
    names = order or list(tensors)
    header, off = ({"__metadata__": metadata} if metadata is not None else {}), 0
    for n in names:
        dt, sh, raw = tensors[n]
        header[n] = {"dtype": dt, "shape": list(sh), "data_offsets": [off, off + len(raw)]}
        off += len(raw)
    hb = json.dumps(header).encode()
    hb += b" " * (-len(hb) % 8)
    with open(path, "wb") as f:
        f.write(struct.pack("<Q", len(hb)) + hb)
        for n in names:
            f.write(tensors[n][2])


def read_st(path):
    raw = Path(path).read_bytes()
    n = struct.unpack("<Q", raw[:8])[0]
    h = json.loads(raw[8:8 + n])
    return h, raw[8 + n:]


def sha(b):
    return hashlib.sha256(b).hexdigest()


BASE_META = {"format": "pt", "qwse.fixture": "base", "x-unknown-field": "kept verbatim", "model_sha256": "0" * 64,
             "created_date": "2026-11-23", "notes": "äöü ✓"}


class MetadataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._gai = socket.getaddrinfo
        socket.getaddrinfo = lambda *a, **k: (_ for _ in ()).throw(OSError("no network in tests"))
        cls.tmp = tempfile.TemporaryDirectory(dir=TMP)
        cls.d = Path(cls.tmp.name)
        cls.order = list(reversed(list(synth(1))))                    # deliberately not sorted, not insertion order
        cls.base, cls.parent, cls.d1 = cls.d / "base.st", cls.d / "parent.st", cls.d / "d1.st"
        write_st(cls.base, synth(1), BASE_META, cls.order)
        write_st(cls.parent, synth(1), {"format": "pt", "qwse.fixture": "parent"})
        write_st(cls.d1, synth(2), {"format": "pt", "qwse.fixture": "donor", "donor-only": "must not be copied"})

    @classmethod
    def tearDownClass(cls):
        socket.getaddrinfo = cls._gai
        cls.tmp.cleanup()

    def out(self, name):
        return self.d / name

    def recipe(self, lam=None, **kw):
        return {"method": "task_arithmetic", "density": 1.0, "seed": 7, "donors": {"d1": {"lambda": lam or {}}}, **kw}

    def merge(self, name, lam=None, base=None, parent=None, donors=None):
        o = self.out(name)
        hashes, stats = sm.merge(self.recipe(lam), [base or self.base], [parent or self.parent], donors or {"d1": [self.d1]}, o)
        return o, hashes, stats

    def test_01_base_only_fields_are_copied_verbatim(self):
        o, _, stats = self.merge("m1.st")
        h, _ = read_st(o)
        self.assertEqual(h["__metadata__"], BASE_META)
        self.assertEqual(list(h["__metadata__"]), list(BASE_META))     # field order kept as well
        self.assertEqual(stats["metadata"]["copied_from_base"], list(BASE_META))

    def test_02_donor_only_fields_are_not_copied(self):
        o, _, stats = self.merge("m2.st", {"experts": 0.5})
        h, _ = read_st(o)
        self.assertNotIn("donor-only", h["__metadata__"])
        self.assertEqual(stats["metadata"]["not_copied_absent_in_base"], {"donor:d1": ["donor-only"]})

    def test_03_common_fields_with_different_values(self):
        o, _, stats = self.merge("m3.st", {"experts": 0.5})
        h, _ = read_st(o)
        self.assertEqual(h["__metadata__"]["qwse.fixture"], "base")      # descriptive: the base's value, nothing merged
        self.assertEqual(stats["metadata"]["differing_from_base_not_copied"],
                         {"parent": ["qwse.fixture"], "donor:d1": ["qwse.fixture"]})
        # a structural field that disagrees is refused, never copied silently
        bad = self.d / "d_np.st"
        write_st(bad, synth(2), {"format": "np"})
        with self.assertRaisesRegex(ValueError, "structural metadata 'format'"):
            self.merge("m3b.st", {"experts": 0.5}, donors={"d1": [bad]})
        # a structural field declared by a donor but absent from the base is ambiguous: refused
        nofmt = self.d / "base_nofmt.st"
        write_st(nofmt, synth(1), {"qwse.fixture": "base"})
        with self.assertRaisesRegex(ValueError, "structural metadata 'format'"):
            self.merge("m3c.st", base=nofmt)

    def test_04_unknown_fields_are_kept_and_stale_candidates_reported(self):
        o, _, stats = self.merge("m4.st", {"experts": 0.5})
        h, _ = read_st(o)
        self.assertEqual(h["__metadata__"]["x-unknown-field"], "kept verbatim")
        self.assertEqual(h["__metadata__"]["notes"], "äöü ✓")
        self.assertEqual(stats["metadata"]["possibly_obsolete_after_real_merge"], ["created_date", "model_sha256"])
        self.assertEqual(h["__metadata__"]["model_sha256"], "0" * 64)    # reported, never edited

    def test_05_missing_or_invalid_metadata(self):
        plain_b, plain_p, plain_d = self.d / "pb.st", self.d / "pp.st", self.d / "pd.st"
        write_st(plain_b, synth(1))
        write_st(plain_p, synth(1))
        write_st(plain_d, synth(2))
        o, _, stats = self.merge("m5.st", {"experts": 0.5}, base=plain_b, parent=plain_p, donors={"d1": [plain_d]})
        h, _ = read_st(o)
        self.assertNotIn("__metadata__", h)                              # none in the base: none invented
        self.assertIsNone(stats["metadata"]["copied_from_base"])
        for bad_meta in ({"format": 1}, ["pt"], {"k": None}):
            with self.subTest(meta=bad_meta):
                bad = self.d / "bad_meta.st"
                write_st(bad, synth(1), bad_meta)
                with self.assertRaisesRegex(ValueError, "invalid __metadata__"):
                    self.merge("m5b.st", base=bad)
        # two shards of one model with different metadata are refused
        t = synth(1)
        names = list(t)
        s1, s2 = self.d / "s1.st", self.d / "s2.st"
        write_st(s1, {n: t[n] for n in names[:3]}, {"format": "pt"})
        write_st(s2, {n: t[n] for n in names[3:]}, {"format": "pt", "extra": "x"})
        with self.assertRaisesRegex(ValueError, "different __metadata__"):
            sm.merge(self.recipe(), [s1, s2], [self.parent], {"d1": [self.d1]}, self.out("m5c.st"))

    def test_06_tensor_order_names_shapes_dtypes_preserved(self):
        o, _, stats = self.merge("m6.st", {"experts": 0.5, "router": 0.25})
        hb, _ = read_st(self.base)
        ho, _ = read_st(o)
        order = lambda h: [n for n in sorted((n for n in h if n != "__metadata__"), key=lambda n: h[n]["data_offsets"][0])]
        self.assertEqual(order(ho), self.order)
        self.assertEqual(stats["tensor_order"], self.order)
        self.assertEqual([n for n in ho if n != "__metadata__"], self.order)    # header key order too
        for n in self.order:
            self.assertEqual((hb[n]["dtype"], hb[n]["shape"], hb[n]["data_offsets"]), (ho[n]["dtype"], ho[n]["shape"], ho[n]["data_offsets"]))
        # sharded base: files in the given order, each by offset
        t = synth(1)
        names = list(t)
        s1, s2 = self.d / "o1.st", self.d / "o2.st"
        write_st(s1, {n: t[n] for n in names[:3]}, {"format": "pt"}, list(reversed(names[:3])))
        write_st(s2, {n: t[n] for n in names[3:]}, {"format": "pt"})
        _, st2 = sm.merge(self.recipe(), [s1, s2], [self.parent], {"d1": [self.d1]}, self.out("m6b.st"))
        self.assertEqual(st2["tensor_order"], list(reversed(names[:3])) + names[3:])

    def test_07_zero_coefficients_rebuild_the_base_bit_for_bit_with_checksums(self):
        o, hashes, _ = self.merge("m7.st")
        hb, db = read_st(self.base)
        ho, do = read_st(o)
        self.assertEqual(ho, hb)                                         # metadata, order, dtypes, shapes, offsets
        self.assertEqual(db, do)                                         # whole data section
        self.assertEqual(Path(o).read_bytes(), Path(self.base).read_bytes())   # the same writer layout: the whole file
        self.assertEqual(hashes, {n: sha(db[slice(*hb[n]["data_offsets"])]) for n in self.order})

    def test_08_manifest_records_recipe_coefficients_order_provenance_and_metadata(self):
        r = self.recipe({"experts": 0.3, "experts@L1:e2": 0.0})
        o = self.out("m8.st")
        hashes, stats = sm.merge(r, [self.base], [self.parent], {"d1": [self.d1]}, o)
        m = sm.merge_manifest(r, [self.base], [self.parent], {"d1": [self.d1]}, o, hashes, stats)
        self.assertEqual(m["recipe_sha256"], sm.recipe_hash(r))
        self.assertEqual(m["coefficients"], {"d1": {"experts": 0.3, "experts@L1:e2": 0.0}})
        self.assertIn("base + (0 + l1*(d1 - p)", m["operation_order"])
        self.assertEqual(m["donor_order"], ["d1"])
        self.assertEqual(m["inputs"]["base"][0]["sha256"], sha(Path(self.base).read_bytes()))
        self.assertEqual(m["inputs"]["donor:d1"][0]["sha256"], sha(Path(self.d1).read_bytes()))
        self.assertEqual(m["output"]["sha256"], sha(Path(o).read_bytes()))
        self.assertEqual(m["output"]["tensor_order"], self.order)
        self.assertEqual(m["metadata"]["copied_from_base"], list(BASE_META))
        json.dumps(m)                                                    # serialisable as a record
        # reproduction from the recorded recipe gives the same output
        o2 = self.out("m8b.st")
        sm.merge(json.loads(json.dumps(m["recipe"])), [self.base], [self.parent], {"d1": [self.d1]}, o2)
        self.assertEqual(sha(Path(o2).read_bytes()), m["output"]["sha256"])

    def test_09_merged_values_unchanged_by_the_layout_change(self):
        """Per tensor, the merged bytes equal a direct float32 reference in the merger's order (base + (0 + l * t))."""
        o, _, _ = self.merge("m9.st", {"experts": 0.5})
        ho, do = read_st(o)
        B, P, D = synth(1), synth(1), synth(2)
        for L in range(base_tests.LAYERS):
            for c in ("gate_up_proj", "down_proj"):
                n = EXPERTS.format(L=L, c=c)
                ref = sm.bf16_to_f32(B[n][2]) + (0 + 0.5 * (sm.bf16_to_f32(D[n][2]) - sm.bf16_to_f32(P[n][2])))
                self.assertEqual(do[slice(*ho[n]["data_offsets"])], sm.f32_to_bf16(ref))
        n = "model.language_model.layers.0.input_layernorm.weight"
        self.assertEqual(do[slice(*ho[n]["data_offsets"])], B[n][2])     # family not in the recipe: base bytes


if __name__ == "__main__":
    unittest.main()
