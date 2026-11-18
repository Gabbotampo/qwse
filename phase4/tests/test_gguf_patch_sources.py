"""Tests of qwse_p4.gguf_patch_sources on SYNTHETIC checkpoints only (level S; no real weights are read).

  cd phase4 && python -m unittest tests.test_gguf_patch_sources -v
"""
from __future__ import annotations

import hashlib
import json
import shutil
import struct
import sys
import tempfile
import tracemalloc
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from qwse_p4 import gguf_patch as gp  # noqa: E402
from qwse_p4 import gguf_patch_sources as gs  # noqa: E402
from qwse_p4 import safetensors_io as sio  # noqa: E402
from gguf.constants import GGMLQuantizationType as T  # noqa: E402
try:                                   # the synthetic base GGUF of the patch tests (run as package or by discover)
    from tests.test_gguf_patch import E, F, H, deq, make  # noqa: E402
except ImportError:
    from test_gguf_patch import E, F, H, deq, make  # noqa: E402

P = "model.language_model.layers.{}.mlp.experts."


def bf16(x: np.ndarray) -> np.ndarray:
    """The float32 values a BF16 checkpoint holds for x (what the adapter must return exactly)."""
    return gs.decode(sio.encode(x, "BF16"), "BF16", list(x.shape))


def write_ckpt(d: Path, mats: dict, layers=(0, 1), shard_of=lambda L: L % 2, dtype="BF16", extra=True,
               index=True) -> Path:
    """A fused-MoE safetensors checkpoint split over two shards (layer L in shard shard_of(L)), from
    mats[(L, e, m)] float32 in GGUF row orientation."""
    d.mkdir(parents=True, exist_ok=True)
    shards = {0: {}, 1: {}}
    for L in layers:
        gu = np.stack([np.concatenate([mats[(L, e, "gate")], mats[(L, e, "up")]]) for e in range(E)])
        dn = np.stack([mats[(L, e, "down")] for e in range(E)])
        shards[shard_of(L)][P.format(L) + "gate_up_proj"] = (dtype, list(gu.shape), sio.encode(gu, dtype))
        shards[shard_of(L)][P.format(L) + "down_proj"] = (dtype, list(dn.shape), sio.encode(dn, dtype))
        if extra:
            n = np.ones(H, dtype=np.float32)
            shards[shard_of(L)][f"model.language_model.layers.{L}.input_layernorm.weight"] = ("BF16", [H], sio.encode(n, "BF16"))
    wm = {}
    for i, t in shards.items():
        if t:
            sio.write(d / f"model-0000{i + 1}-of-00002.safetensors", t)
            wm.update({k: f"model-0000{i + 1}-of-00002.safetensors" for k in t})
    if index:
        (d / "model.safetensors.index.json").write_text(json.dumps({"weight_map": wm}))
    return d


def source(d: Path, label="src", use_index=True) -> gs.ExpertSafetensors:
    idx = json.loads((d / "model.safetensors.index.json").read_text()) if use_index and (d / "model.safetensors.index.json").exists() else None
    return gs.ExpertSafetensors(gs.LocalFiles(d), label, index=idx)


def raw_header(path: Path) -> tuple[int, dict]:
    b = path.read_bytes()
    (n,) = struct.unpack("<Q", b[:8])
    return n, json.loads(b[8:8 + n])


def rewrite_header(path: Path, h: dict) -> None:
    """Replace the header JSON (data offsets are relative to the data area, so its length may change)."""
    b = path.read_bytes()
    (n,) = struct.unpack("<Q", b[:8])
    new = json.dumps(h, separators=(",", ":")).encode()
    path.write_bytes(struct.pack("<Q", len(new)) + new + b[8 + n:])


class Counting(gs.LocalFiles):
    def __init__(self, d):
        super().__init__(d)
        self.reads = []

    def read(self, file, a, b):
        self.reads.append((file, a, b))
        return super().read(file, a, b)


class FakeResp:
    def __init__(self, status, length, body, content_range=None, extra=None):
        self.status_code, self._body, self.read_calls = status, body, 0
        self.headers = {"Content-Length": str(length), **({"Content-Range": content_range} if content_range else {}),
                        **(extra or {})}
        self.url = "https://cas-bridge.example/xet/abc"
        outer = self

        class Raw:
            def read(self, n):
                outer.read_calls += 1
                return outer._body[:n]
        self.raw = Raw()


def range_server(data: bytes, mutate=None):
    """A fake Hub that answers Range requests like the real one (206, Content-Range, Content-Length); `mutate` can
    break one aspect of the answer."""
    calls = []

    def get(url, headers):
        a, b = (int(x) for x in headers["Range"][6:].split("-"))
        r = FakeResp(206, b - a + 1, data[a:b + 1], f"bytes {a}-{b}/{len(data)}")
        if mutate:
            mutate(r, a, b)
        calls.append(r)
        return r
    get.calls = calls
    return get


class SourcesTest(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp(prefix="qwse_src_"))
        self.base, self.sha, self.ref = make(self.d)                          # base GGUF = Q(ref)
        rng = np.random.default_rng(7)
        self.don = {k: v + 0.065 * np.linalg.norm(v) / np.sqrt(v.size) * rng.standard_normal(v.shape).astype(np.float32)
                    for k, v in self.ref.items()}
        self.rdir = write_ckpt(self.d / "reference", self.ref)
        self.ddir = write_ckpt(self.d / "donor", self.don)

    def tearDown(self):
        shutil.rmtree(self.d)

    # ------------------------------------------------------------------ mapping
    def test_names_shapes_and_shards(self):
        s = source(self.ddir)
        self.assertEqual({r.file for k, r in s.refs.items() if "experts" in k},
                         {"model-00001-of-00002.safetensors", "model-00002-of-00002.safetensors"})
        for L in (0, 1):                                                       # layer 0 in shard 1, layer 1 in shard 2
            self.assertEqual(s.shapes(L), {"experts": E, "ffn": F, "hidden": H, "dtype": ("BF16", "BF16")})
            for e in range(E):
                for m in ("gate", "up", "down"):
                    np.testing.assert_array_equal(s.matrix(L, e, m), bf16(self.don[(L, e, m)]))

    def test_missing_and_duplicate_tensors(self):
        s = source(self.ddir)
        with self.assertRaises(gs.SourceError):
            s.matrix(5, 0, "gate")                                             # absent layer
        dup = self.d / "dup"
        shutil.copytree(self.ddir, dup)
        shutil.copy(dup / "model-00001-of-00002.safetensors", dup / "model-00003-of-00003.safetensors")
        with self.assertRaises(gs.SourceError):
            source(dup, use_index=False)                                       # same names in two shards
        bad = json.loads((self.ddir / "model.safetensors.index.json").read_text())
        bad["weight_map"][P.format(0) + "down_proj"] = "model-00002-of-00002.safetensors"
        with self.assertRaises(gs.SourceError):
            gs.ExpertSafetensors(gs.LocalFiles(self.ddir), "x", index=bad)    # index disagrees with headers
        bad["weight_map"] = {"nope": "model-00001-of-00002.safetensors"}
        with self.assertRaises(gs.SourceError):
            gs.ExpertSafetensors(gs.LocalFiles(self.ddir), "x", index=bad)

    def test_pair_shape_and_dtype_checks(self):
        info = gs.pair(source(self.ddir), source(self.rdir), (0, 1))
        self.assertEqual(info[0]["experts"], E)
        gs.check_against_gguf(gp.parse(self.base), info, (0, 1))
        f32 = write_ckpt(self.d / "f32", self.ref, dtype="F32")
        with self.assertRaises(gs.SourceError):
            gs.pair(source(self.ddir), source(f32), (0,))                    # BF16 vs F32 refused
        gs.pair(source(self.ddir), source(f32), (0,), allow_dtype_mismatch=True)
        small = {k: v[:, :128] if k[2] != "down" else v[:128] for k, v in self.ref.items()}
        sm = self.d / "small"
        sm.mkdir()
        t = {}
        for L in (0,):
            gu = np.stack([np.concatenate([small[(L, e, "gate")], small[(L, e, "up")]]) for e in range(E)])
            dn = np.stack([self.ref[(L, e, "down")][:128, :] for e in range(E)])
            t[P.format(L) + "gate_up_proj"] = ("BF16", list(gu.shape), sio.encode(gu, "BF16"))
            t[P.format(L) + "down_proj"] = ("BF16", list(dn.shape), sio.encode(dn, "BF16"))
        sio.write(sm / "model-00001-of-00001.safetensors", t)
        with self.assertRaises(gs.SourceError):
            gs.pair(source(self.ddir), source(sm), (0,))                     # hidden 256 vs 128
        with self.assertRaises(gs.SourceError):
            gs.check_against_gguf(gp.parse(self.base), {0: {"experts": E, "ffn": F, "hidden": 128}}, (0,))

    # ------------------------------------------------------------------ integrity
    def test_read_hashes_match_the_file_bytes(self):
        s = source(self.ddir)
        s.matrix(1, 2, "gate")
        s.matrix(1, 2, "down")
        for rec in s.log:
            a, b = rec["range"]
            raw = (self.ddir / rec["file"]).read_bytes()[a:b]
            self.assertEqual(rec["sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(s.bytes_read, sum(r["bytes"] for r in s.log))

    def test_bad_offsets_truncation_and_malformed_headers(self):
        f = self.ddir / "model-00001-of-00002.safetensors"
        orig = f.read_bytes()
        n, h = raw_header(f)
        k = P.format(0) + "down_proj"
        cases = {
            "beyond file": lambda h: h[k].__setitem__("data_offsets", [h[k]["data_offsets"][0], h[k]["data_offsets"][1] + 10**9]),
            "span mismatch": lambda h: h[k].__setitem__("data_offsets", [h[k]["data_offsets"][0], h[k]["data_offsets"][1] - 2]),
            "overlap": lambda h: h[k].__setitem__("data_offsets", [0, h[k]["data_offsets"][1] - h[k]["data_offsets"][0]]),
            "unknown dtype": lambda h: h[k].__setitem__("dtype", "Q9"),
            "reversed": lambda h: h[k].__setitem__("data_offsets", [10, 0]),
        }
        for label, mut in cases.items():
            hh = json.loads(json.dumps(h))
            mut(hh)
            rewrite_header(f, hh)
            with self.assertRaises(gs.SourceError, msg=label):
                source(self.ddir, use_index=False)
            f.write_bytes(orig)
        f.write_bytes(orig[:len(orig) - 1000])                                # truncated shard
        with self.assertRaises(gs.SourceError):
            source(self.ddir, use_index=False)
        f.write_bytes(struct.pack("<Q", 10**12) + orig[8:])                   # implausible header length
        with self.assertRaises(gs.SourceError):
            source(self.ddir, use_index=False)
        f.write_bytes(orig[:8] + b"{" * n + orig[8 + n:])                    # malformed JSON
        with self.assertRaises(gs.SourceError):
            source(self.ddir, use_index=False)
        f.write_bytes(orig)

    def test_header_strictness_review_2026_11_17(self):
        """Defects found in the review of 2026-11-17: non-integer shapes/offsets were coerced (5.7 -> 5) or crashed
        with a TypeError, duplicate keys in one header were silently resolved (last wins), and an int64 product
        could overflow. All must be explicit SourceErrors."""
        f = self.ddir / "model-00001-of-00002.safetensors"
        orig = f.read_bytes()
        n, h = raw_header(f)
        k = P.format(0) + "down_proj"
        a0, b0 = h[k]["data_offsets"]
        mutations = {
            "float shape": lambda h: h[k].__setitem__("shape", [float(x) for x in h[k]["shape"]]),
            "string shape": lambda h: h[k].__setitem__("shape", [str(x) for x in h[k]["shape"]]),
            "fractional shape": lambda h: h[k].__setitem__("shape", [h[k]["shape"][0] + 0.5] + h[k]["shape"][1:]),
            "float offsets": lambda h: h[k].__setitem__("data_offsets", [float(a0), float(b0)]),
            "bool offset": lambda h: h[k].__setitem__("data_offsets", [False, b0 - a0]),
            "overflowing shape": lambda h: h[k].__setitem__("shape", [2**40, 2**40, 2**40]),
        }
        for label, mut in mutations.items():
            hh = json.loads(json.dumps(h))
            mut(hh)
            rewrite_header(f, hh)
            with self.assertRaises(gs.SourceError, msg=label):
                source(self.ddir, use_index=False)
            f.write_bytes(orig)
        raw = json.dumps(h, separators=(",", ":"))                          # the same key twice in one header
        dup = raw[:-1] + "," + json.dumps(k) + ":" + json.dumps(h[k], separators=(",", ":")) + "}"
        f.write_bytes(struct.pack("<Q", len(dup)) + dup.encode() + orig[8 + n:])
        with self.assertRaises(gs.SourceError):
            source(self.ddir, use_index=False)
        f.write_bytes(orig)

    def test_non_float_dtype_refused_before_reading(self):
        d = self.d / "ints"
        d.mkdir()
        sio.write(d / "model-00001-of-00001.safetensors",
                  {P.format(0) + "gate_up_proj": ("I32", [E, 2 * F, H], np.zeros((E, 2 * F, H), np.int32).tobytes()),
                   P.format(0) + "down_proj": ("I32", [E, H, F], np.zeros((E, H, F), np.int32).tobytes())})
        cb = Counting(d)
        s = gs.ExpertSafetensors(cb, "ints")
        cb.reads.clear()
        with self.assertRaises(gs.SourceError):
            s.matrix(0, 0, "down")
        self.assertEqual(cb.reads, [])                                         # refused without reading the row
        self.assertEqual(s.bytes_read, 0)

    def test_header_bytes_are_accounted(self):
        cb = Counting(self.ddir)
        s = gs.ExpertSafetensors(cb, "acct")
        self.assertEqual(s.header_bytes, sum(b - a for _, a, b in cb.reads))   # every byte read so far is header
        self.assertEqual(sorted({r["file"] for r in s.header_log}), sorted(cb.files))
        s.matrix(1, 0, "down")
        self.assertEqual(s.header_bytes + s.bytes_read, sum(b - a for _, a, b in cb.reads))

    def test_nan_and_inf_are_refused(self):
        for bad in (np.nan, np.inf):
            m = {k: v.copy() for k, v in self.don.items()}
            m[(0, 1, "up")][3, 7] = bad
            d = write_ckpt(self.d / f"bad_{bad}", m)
            s = source(d)
            s.matrix(0, 0, "gate")                                             # other experts still readable
            with self.assertRaises(gs.SourceError):
                s.matrix(0, 1, "up")

    def test_hub_range_backend_with_fake_server(self):
        f = "model-00001-of-00002.safetensors"
        data = (self.ddir / f).read_bytes()
        good = range_server(data)
        hb = gs.HubRange("org/repo", "a" * 40, {f: len(data)}, get=good)
        s = gs.ExpertSafetensors(hb, "hub")
        np.testing.assert_array_equal(s.matrix(0, 3, "down"), bf16(self.don[(0, 3, "down")]))
        seen = []

        def ignores_range(url, headers):                                       # a server that would send the whole file
            r = FakeResp(200, len(data), data)
            seen.append(r)
            return r
        with self.assertRaises(gs.SourceError):
            gs.HubRange("org/repo", "a" * 40, {f: len(data)}, get=ignores_range).read(f, 0, 8)
        self.assertEqual(seen[0].read_calls, 0)                                # body never read

        def short(r, a, b):
            r._body = r._body[:-1]
        with self.assertRaises(gs.SourceError):
            gs.HubRange("org/repo", "a" * 40, {f: len(data)}, get=range_server(data, short)).read(f, 0, 8)
        with self.assertRaises(gs.SourceError):
            hb.read(f, 0, len(data) + 1)                                       # beyond the declared size
        with self.assertRaises(gs.SourceError):
            gs.HubRange("org/repo", "main", {f: len(data)}, get=good)          # revision must be pinned

    def test_hub_range_content_range_encoding_and_errors(self):
        f = "model-00001-of-00002.safetensors"
        data = (self.ddir / f).read_bytes()
        mk = lambda get: gs.HubRange("org/repo", "b" * 40, {f: len(data)}, get=get)  # noqa: E731
        bad = {
            "shifted range": lambda r, a, b: r.headers.__setitem__("Content-Range", f"bytes {a + 1}-{b + 1}/{len(data)}"),
            "wrong total": lambda r, a, b: r.headers.__setitem__("Content-Range", f"bytes {a}-{b}/{len(data) + 5}"),
            "missing Content-Range": lambda r, a, b: r.headers.pop("Content-Range"),
            "wrong length": lambda r, a, b: r.headers.__setitem__("Content-Length", str(b - a + 2)),
            "gzip": lambda r, a, b: r.headers.__setitem__("Content-Encoding", "gzip"),
        }
        for label, mut in bad.items():
            get = range_server(data, mut)
            with self.assertRaises(gs.SourceError, msg=label):
                mk(get).read(f, 100, 200)
            self.assertEqual(get.calls[-1].read_calls, 0, label)              # refused before reading the body

        def down(url, headers):
            raise ConnectionError("network unreachable")
        with self.assertRaises(gs.SourceError):                                # network errors are explicit
            mk(down).read(f, 0, 8)
        hb = mk(range_server(data))
        with self.assertRaises(gs.SourceError):
            hb.read("not-a-shard.safetensors", 0, 8)                          # undeclared file
        with self.assertRaises(gs.SourceError):
            hb.read(f, 10, 10)                                                 # empty range
        with self.assertRaises(gs.SourceError):
            gs.HubRange("org/repo", "G" * 40, {f: len(data)}, get=range_server(data))   # not hex
        hb.read(f, 100, 200)
        self.assertEqual(hb.http_log[-1]["content_range"], f"bytes 100-199/{len(data)}")
        self.assertEqual(hb.http_log[-1]["status"], 206)
        self.assertEqual(hb.http_log[-1]["bytes"], 100)

    def test_returned_arrays_are_read_only_and_inputs_untouched(self):
        before = {p.name: (p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest()) for p in self.ddir.iterdir()}
        s = source(self.ddir)
        g = s.matrix(0, 1, "gate")
        with self.assertRaises(ValueError):
            g[0, 0] = 1.0                                                      # cannot corrupt the cached expert
        np.testing.assert_array_equal(s.matrix(0, 1, "gate"), bf16(self.don[(0, 1, "gate")]))
        s.matrix(0, 1, "down")
        after = {p.name: (p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest()) for p in self.ddir.iterdir()}
        self.assertEqual(before, after)                                        # nothing written to the inputs

    def test_zero_expert_tensor_is_refused(self):
        z = self.d / "zero"
        z.mkdir()
        sio.write(z / "model-00001-of-00001.safetensors",
                  {P.format(0) + "gate_up_proj": ("BF16", [0, 2 * F, H], b""), P.format(0) + "down_proj": ("BF16", [0, H, F], b"")})
        s = gs.ExpertSafetensors(gs.LocalFiles(z), "zero")
        with self.assertRaises(gs.SourceError):
            s.matrix(0, 0, "gate")

    # ------------------------------------------------------------------ efficiency
    def test_partial_reads_one_expert_at_a_time(self):
        cb = Counting(self.ddir)
        s = gs.ExpertSafetensors(cb, "count")
        hdr = list(cb.reads)
        cb.reads.clear()
        s.matrix(0, 2, "gate")
        s.matrix(0, 2, "up")                                                   # cached: no second read
        s.matrix(0, 2, "down")
        row_gu = 2 * F * H * 2
        row_dn = H * F * 2
        self.assertEqual([b - a for _, a, b in cb.reads], [row_gu, row_dn])
        shard = (self.ddir / "model-00001-of-00002.safetensors").stat().st_size
        self.assertLess(max(b - a for _, a, b in cb.reads), shard / E)        # never a whole tensor or shard
        self.assertTrue(all(b - a <= 8 + 100_000 for _, a, b in hdr))          # header reads are headers only
        s.max_read = row_dn - 1
        with self.assertRaises(gs.SourceError):
            s.matrix(0, 3, "down")                                             # per-read limit enforced

    def test_memory_stays_per_expert(self):
        # a wider layer (64 experts) so that "one expert" and "the whole tensor" differ by a large factor
        n_e, rng = 64, np.random.default_rng(3)
        d = self.d / "wide"
        d.mkdir()
        gu = (rng.standard_normal((n_e, 2 * F, H)) * 0.02).astype(np.float32)
        dn = (rng.standard_normal((n_e, H, F)) * 0.02).astype(np.float32)
        sio.write(d / "model-00001-of-00001.safetensors",
                  {P.format(0) + "gate_up_proj": ("BF16", list(gu.shape), sio.encode(gu, "BF16")),
                   P.format(0) + "down_proj": ("BF16", list(dn.shape), sio.encode(dn, "BF16"))})
        del gu, dn
        s = gs.ExpertSafetensors(gs.LocalFiles(d), "wide")
        tracemalloc.start()
        for e in range(0, n_e, 8):
            for m in ("gate", "up", "down"):
                s.matrix(0, e, m)
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        layer_f32 = n_e * (2 * F * H + H * F) * 4
        row_f32 = 2 * F * H * 4
        self.assertLess(peak, layer_f32 / 8)                                    # far below loading the layer
        self.assertLess(peak, 6 * row_f32)                                      # a few copies of one expert row
        self.assertEqual(s.bytes_read, 8 * (2 * F * H + H * F) * 2)             # exactly 8 experts' rows, BF16

    def test_raw_row_cache_avoids_double_reads_in_a_build(self):
        """gguf_patch.build walks gate (all experts) then up (all experts): without a cache each gate_up row is read
        twice per source (found 2026-11-17; 1.67x the minimum bytes). The optional raw-row cache reads each row
        once and gives byte-identical output; the default (0) keeps the old behaviour."""
        spec = self.spec([{"layer": 0, "mode": "delta", "lam": 1.0, "target_type": "Q8_0"}])
        runs = {}
        for budget in (0, E * 2 * F * H * 2):                                  # off, and one layer of gate_up rows
            don = gs.ExpertSafetensors(gs.LocalFiles(self.ddir), "d", row_cache_bytes=budget)
            ref = gs.ExpertSafetensors(gs.LocalFiles(self.rdir), "r", row_cache_bytes=budget)
            m = gp.build(spec, None, donor=don, reference=ref)
            runs[budget] = (m["output_sha256"], don.bytes_read, ref.bytes_read, don.cache_hits, ref._rows_bytes)
        minimum = E * (2 * F * H + H * F) * 2
        (sha0, d0, r0, h0, _), (sha1, d1, r1, h1, held) = runs[0], runs[E * 2 * F * H * 2]
        self.assertEqual(sha0, sha1)                                           # identical output bytes
        self.assertEqual((d0, r0, h0), (minimum + E * 2 * F * H * 2, minimum + E * 2 * F * H * 2, 0))  # old behaviour
        self.assertEqual((d1, r1), (minimum, minimum))                         # each row read exactly once
        self.assertEqual(h1, E)                                                # the up pass came from the cache
        self.assertLessEqual(held, E * 2 * F * H * 2)                          # budget respected

    def test_raw_row_cache_with_the_real_tensor_order(self):
        """The real base GGUF stores each layer's expert tensors as down, gate, up (checked on its header,
        2026-11-18). With that order and a budget of exactly one layer of gate_up rows, each row is still read once:
        the down rows are evicted first by the gate rows."""
        from gguf import GGUFWriter
        from gguf.constants import GGMLQuantizationType as TT
        Q = gp.Quantiser()
        w = GGUFWriter(str(self.d / "dgu.gguf"), "qwen35moe")
        w.add_uint32("qwen35moe.expert_count", E)
        for m, shape in (("down", (H, F)), ("gate", (F, H)), ("up", (F, H))):
            rows = [np.frombuffer(Q.encode(self.ref[(0, e, m)], int(TT.Q4_K)), dtype=np.uint8).reshape(shape[0], -1)
                    for e in range(E)]
            w.add_tensor(f"blk.0.ffn_{m}_exps.weight", np.stack(rows), raw_dtype=TT.Q4_K)
        w.write_header_to_file()
        w.write_kv_data_to_file()
        w.write_tensors_to_file()
        w.close()
        base = self.d / "dgu.gguf"
        lay = gp.parse(base)
        self.assertEqual([t.name.split(".")[2] for t in sorted(lay.tensors, key=lambda t: t.offset)],
                         ["ffn_down_exps", "ffn_gate_exps", "ffn_up_exps"])
        spec = {"base": str(base), "base_sha256": gp.sha256_file(base),
                "ops": [{"layer": 0, "mode": "delta", "lam": 0.5, "target_type": "Q8_0"}]}
        budget = E * 2 * F * H * 2
        don = gs.ExpertSafetensors(gs.LocalFiles(self.ddir), "d", row_cache_bytes=budget)
        ref = gs.ExpertSafetensors(gs.LocalFiles(self.rdir), "r", row_cache_bytes=budget)
        on = gp.build(spec, None, donor=don, reference=ref)
        off = gp.build(spec, None, donor=source(self.ddir), reference=source(self.rdir))
        self.assertEqual(on["output_sha256"], off["output_sha256"])
        self.assertEqual(ref.bytes_read, E * (2 * F * H + H * F) * 2)       # each row once
        self.assertEqual(ref.cache_hits, E)                                    # the up pass from the cache
        self.assertLessEqual(ref._rows_bytes, budget)

    def test_raw_row_cache_respects_its_budget(self):
        row = 2 * F * H * 2
        s = gs.ExpertSafetensors(gs.LocalFiles(self.ddir), "lru", row_cache_bytes=2 * row)
        for e in range(E):
            s.matrix(0, e, "gate")
            s._cache = None                                                    # force the raw-row path
        self.assertLessEqual(s._rows_bytes, 2 * row)
        self.assertEqual(len(s._rows), 2)                                      # least recently used evicted
        s._cache = None
        s.matrix(0, E - 1, "gate")
        self.assertEqual(s.cache_hits, 1)
        np.testing.assert_array_equal(s.matrix(0, E - 1, "up"), bf16(self.don[(0, E - 1, "up")]))

    # ------------------------------------------------------------------ formula through gguf_patch
    def spec(self, ops):
        return {"base": str(self.base), "base_sha256": self.sha, "ops": ops}

    def test_formula_lambda_half_and_one(self):
        Q = gp.Quantiser()
        don, ref = source(self.ddir, "donor"), source(self.rdir, "reference")
        gs.check_against_gguf(gp.parse(self.base), gs.pair(don, ref, (0, 1)), (0, 1))
        for lam in (0.5, 1.0):
            out = self.d / f"fb_{lam}.gguf"
            m = gp.build(self.spec([{"layer": 0, "mode": "delta", "lam": lam, "target_type": "Q8_0"}]), out,
                         donor=source(self.ddir, "donor"), reference=source(self.rdir, "reference"))
            self.assertTrue(gp.verify(self.base, out, m)["ok"])
            lay = gp.parse(out)
            for mm in ("gate", "up", "down"):
                t = next(x for x in lay.tensors if x.name == f"blk.0.ffn_{mm}_exps.weight")
                raw = np.memmap(out, dtype=np.uint8, mode="r")[lay.data_start + t.offset: lay.data_start + t.offset + t.nbytes]
                per = t.nbytes // E
                for e in range(E):
                    wb = deq(self.base, f"blk.0.ffn_{mm}_exps.weight", e)
                    want = wb + lam * (bf16(self.don[(0, e, mm)]) - bf16(self.ref[(0, e, mm)]))   # F-B
                    expect = Q.encode(want.astype(np.float32), int(T.Q8_0))
                    self.assertEqual(bytes(raw[e * per:(e + 1) * per]), expect, (lam, mm, e))

    def test_lambda_zero_returns_the_starting_weight(self):
        don, ref = source(self.ddir), source(self.rdir)
        for mm in ("gate", "up", "down"):
            wb = deq(self.base, f"blk.0.ffn_{mm}_exps.weight", 1)
            w0 = wb + 0.0 * (don.matrix(0, 1, mm) - ref.matrix(0, 1, mm))
            np.testing.assert_array_equal(w0, wb)                              # λ = 0: the starting weight, exactly
        m = gp.build(self.spec([]), None, donor=don, reference=ref)            # I0 with sources attached
        self.assertTrue(m["identical_to_base"])


if __name__ == "__main__":
    unittest.main()
