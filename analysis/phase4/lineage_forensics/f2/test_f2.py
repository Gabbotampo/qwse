"""Synthetic tests of the F2 plan, metrics and runner. Artificial arrays and a local HTTP server on 127.0.0.1 only; no
request leaves the machine (name resolution is refused for every other host) and no weight file is opened.

  QWSE_TEST_TMP=<scratch dir> python -I -B test_f2.py -v
"""
from __future__ import annotations

import hashlib
import http.server
import json
import math
import os
import resource
import socket
import sys
import tempfile
import threading
import time
import tracemalloc
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "v2"))
import f2_metrics as fm  # noqa: E402
import f2_plan  # noqa: E402
import f2_run  # noqa: E402
from range_client import Artifact, FatalRange, Session  # noqa: E402

TMP = os.environ.get("QWSE_TEST_TMP") or None
RNG = np.random.default_rng(20261122)
REV = "c" * 40


def to_bf16_bytes(x32):
    """float32 -> BF16 bytes, round to nearest even."""
    u = np.asarray(x32, np.float32).view(np.uint32)
    return ((u + 0x7FFF + ((u >> 16) & 1)) >> 16).astype(np.uint16).tobytes()


def synthetic_models(n, scale=0.02, foot=0.9, perp=0.3):
    """Five BF16 vectors with a known geometry: Q = B + u, AW = B + foot*u + perp*|u|*n (n orthogonal to u)."""
    B = RNG.standard_normal(n).astype(np.float32) * scale
    u = RNG.standard_normal(n).astype(np.float32) * scale * 0.1
    nv = RNG.standard_normal(n).astype(np.float32)
    nv -= (nv @ u) / (u @ u) * u
    nv /= np.linalg.norm(nv)
    vals = {"base": B, "q36": B + u, "aw": B + foot * u + perp * np.linalg.norm(u) * nv,
            "q35i": B + RNG.standard_normal(n).astype(np.float32) * scale * 0.05, "ctl_grpo": B + u}
    return {m: to_bf16_bytes(v) for m, v in vals.items()}


class Guard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.blocked, cls._gai = [], socket.getaddrinfo

        def local_only(host, *a, **kw):
            if host not in ("127.0.0.1", "localhost"):
                cls.blocked.append(host)
                raise OSError(f"test guard: name resolution refused for {host}")
            return cls._gai(host, *a, **kw)
        socket.getaddrinfo = local_only

    @classmethod
    def tearDownClass(cls):
        socket.getaddrinfo = cls._gai
        assert cls.blocked == [], f"an external host was looked up: {cls.blocked}"


class PlanTests(Guard):
    def test_selection_rule_and_counts(self):
        plan = json.loads((HERE / "f2_plan.json").read_text())
        self.assertEqual(plan["problems"], [])
        for t in f2_plan.MODELS:
            its = [i for i in plan["items"] if i["model"] == t]
            self.assertEqual(len(its), 72)
            got = {(i["layer"], i["expert"]) for i in its}
            want = {(L, (37 * L + d) % 256) for L in f2_plan.LAYERS for d in (0, 64, 128, 192)}
            self.assertEqual(got, want)
            self.assertEqual(sum(i["bytes"] for i in its), 226492416)
            for i in its:
                a, b = i["range"]
                if i["component"] == "gate_up_proj":
                    self.assertEqual((b - a, i["logical"]["gate"], i["logical"]["up"]),
                                     (4194304, [a, a + 2097152], [a + 2097152, b]))
                else:
                    self.assertEqual((b - a, i["logical"]["down"]), (2097152, [a, b]))
        self.assertEqual(plan["totals"]["remote_bytes"], 905969664)
        self.assertEqual(plan["totals"]["remote_requests"], 288)
        self.assertEqual(sum(s["remote_total_bytes"] for s in plan["sessions"].values()), 905969664)

    def test_fresh_build_matches_and_runner_precheck(self):
        fresh = f2_plan.build()
        self.assertEqual(json.dumps(fresh, sort_keys=True),
                         json.dumps(json.loads((HERE / "f2_plan.json").read_text()), sort_keys=True))
        self.assertEqual(f2_run.main("A", "/nonexistent/never-created", precheck=True), 0)
        self.assertFalse(Path("/nonexistent/never-created").exists())

    def test_validator_catches_mutations(self):
        src = (f2_plan.V2 / "plan_v2.json").read_text()
        old_v2, old_sha = f2_plan.V2, f2_plan.PLAN_V2_SHA

        def first(p, t):
            return next(i for i in p["items"][t] if i["test"] == "F2")

        def shift(p):
            first(p, "q36")["range"][0] += 2

        def other_expert(p):
            first(p, "base")["expert"] += 1

        def wrong_shape(p):
            first(p, "aw")["shape"] = [256, 2048, 1024]

        def removed(p):
            p["items"]["ctl_grpo"].remove(first(p, "ctl_grpo"))

        def wrong_file(p):
            first(p, "q35i")["file"] = "model.safetensors-00001-of-00014.safetensors"
        try:
            for mutate in (shift, other_expert, wrong_shape, removed, wrong_file):
                with self.subTest(mutate.__name__), tempfile.TemporaryDirectory(dir=TMP) as d:
                    p = json.loads(src)
                    mutate(p)
                    (Path(d) / "plan_v2.json").write_text(json.dumps(p))
                    f2_plan.V2 = Path(d)
                    f2_plan.PLAN_V2_SHA = hashlib.sha256((Path(d) / "plan_v2.json").read_bytes()).hexdigest()
                    self.assertTrue(f2_plan.build()["problems"], mutate.__name__)
        finally:
            f2_plan.V2, f2_plan.PLAN_V2_SHA = old_v2, old_sha


class MetricTests(Guard):
    def test_layout_split_on_a_small_fused_tensor(self):
        n_e, rows, cols = 8, 6, 4                                     # stands for [256, 1024, 2048]
        full = RNG.standard_normal((n_e, rows, cols)).astype(np.float32)
        raw = to_bf16_bytes(full.ravel())
        s = rows * cols * 2
        for e in (0, 3, 7):
            parts = fm.logical_parts(raw[e * s:(e + 1) * s], "gate_up_proj")
            self.assertEqual(parts["gate"], to_bf16_bytes(full[e, :rows // 2, :].ravel()))
            self.assertEqual(parts["up"], to_bf16_bytes(full[e, rows // 2:, :].ravel()))
        down = RNG.standard_normal((n_e, cols, rows // 2)).astype(np.float32)
        raw = to_bf16_bytes(down.ravel())
        s = cols * (rows // 2) * 2
        self.assertEqual(fm.logical_parts(raw[5 * s:6 * s], "down_proj")["down"], to_bf16_bytes(down[5].ravel()))

    def test_bf16_decode(self):
        x = np.array([1.0, -2.5, 3.140625, 0.0, -0.0], np.float32)
        self.assertTrue(np.array_equal(fm.bf16(to_bf16_bytes(x)), x))

    def test_pair_metrics(self):
        r = synthetic_models(4096)
        same = fm.pair_metrics(fm.bf16(r["base"]), fm.bf16(r["base"]), r["base"], r["base"])
        self.assertTrue(same["bit_identical"])
        self.assertEqual((same["equal_elements"], same["rel"], same["within_1_bf16_ulp"]), (1.0, 0.0, 1.0))
        x, y = fm.bf16(r["aw"]).astype(np.float64), fm.bf16(r["q36"]).astype(np.float64)
        m = fm.pair_metrics(fm.bf16(r["aw"]), fm.bf16(r["q36"]), r["aw"], r["q36"])
        self.assertFalse(m["bit_identical"])
        self.assertAlmostEqual(m["rel"], np.linalg.norm(x - y) / np.linalg.norm(y), places=12)
        self.assertAlmostEqual(m["cos"], x @ y / np.linalg.norm(x) / np.linalg.norm(y), places=12)
        self.assertAlmostEqual(m["equal_elements"], float(np.mean(x == y)), places=12)
        self.assertAlmostEqual(m["absdiff_q"]["p90"], float(np.quantile(np.abs(x - y), 0.9)), places=15)

    def test_geometry_known_and_direct(self):
        r = synthetic_models(1 << 16, foot=0.9, perp=0.3)
        v = {k: fm.bf16(x) for k, x in r.items()}
        g = fm.geometry(fm.segment_dots(v["base"], v["q36"], v["aw"]))
        B, Q, X = (v[k].astype(np.float64) for k in ("base", "q36", "aw"))
        u = Q - B
        self.assertAlmostEqual(g["foot"], (X - B) @ u / (u @ u), places=10)
        self.assertAlmostEqual(g["cos_dev"], (X - Q) @ u / np.linalg.norm(X - Q) / np.linalg.norm(u), places=10)
        self.assertAlmostEqual(g["foot"], 0.9, delta=0.02)               # BF16 rounding moves it slightly
        self.assertAlmostEqual(g["perp"], 0.3, delta=0.02)
        self.assertAlmostEqual(g["cos_dev"], -0.1 / math.sqrt(0.1 ** 2 + 0.3 ** 2), delta=0.03)
        gg = fm.geometry(fm.segment_dots(v["base"], v["q36"], v["ctl_grpo"]))
        self.assertEqual((gg["foot"], gg["perp"], gg["dist_q"]), (1.0, 0.0, 0.0))

    def test_chunk_size_does_not_change_results(self):
        r = synthetic_models(300_001)
        rec1 = fm.matrix_record(0, 0, "gate", r)
        old = fm.CHUNK
        try:
            fm.CHUNK = 1 << 12
            rec2 = fm.matrix_record(0, 0, "gate", r)
        finally:
            fm.CHUNK = old
        for p in rec1["pairs"]:
            for k in ("rel", "cos", "equal_elements", "within_1_bf16_ulp"):
                self.assertAlmostEqual(rec1["pairs"][p][k], rec2["pairs"][p][k], places=10)
        self.assertAlmostEqual(rec1["segment"]["aw"]["foot"], rec2["segment"]["aw"]["foot"], places=10)

    def test_aggregate_pools_dot_products(self):
        recs = [fm.matrix_record(L, 1, p, synthetic_models(2048)) for L in (0, 5) for p in ("gate", "up", "down")]
        agg = fm.aggregate(recs, key=lambda r: r["part"])
        self.assertEqual(sorted(agg), ["down", "gate", "up"])
        a = fm.aggregate(recs)["all"]
        uu = sum(r["segment"]["aw"]["dots"]["uu"] for r in recs)
        wu = sum(r["segment"]["aw"]["dots"]["wu"] for r in recs)
        self.assertAlmostEqual(a["segment"]["aw"]["pooled"]["foot"], wu / uu, places=12)
        self.assertEqual(a["pairs"]["ctl_grpo|q36"]["bit_identical"], 6)

    def test_full_size_expert_memory_and_time(self):
        """One real-size expert: 5 models x (gate_up 4 MiB + down 2 MiB) of BF16, its three logical matrices."""
        g = synthetic_models(1024 * 2048)
        d = synthetic_models(2048 * 512)
        slices = {m: {"gate_up_proj": g[m], "down_proj": d[m]} for m in f2_run.MODELS}
        del g, d
        tracemalloc.start()
        t0 = time.perf_counter()
        for part, comp in (("gate", "gate_up_proj"), ("up", "gate_up_proj"), ("down", "down_proj")):
            fm.matrix_record(0, 0, part, {m: fm.logical_parts(slices[m][comp], comp)[part] for m in f2_run.MODELS})
        dt = time.perf_counter() - t0
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        rss_peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
        print(f"\n    one expert: {dt:.2f} s, tracemalloc peak {peak / 2**20:.1f} MiB, process max RSS {rss_peak / 2**20:.1f} MiB",
              file=sys.stderr)
        self.assertLess(peak, 120 * 2**20)
        self.assertLess(rss_peak, 200 * 2**20)


# ------------------------------------------------------------------------- end-to-end on a local synthetic hub
class Hub(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    files: dict = {}            # (repo, path) -> bytes
    sha: dict = {}
    mode: dict = {}             # repo -> "ok" | "200"
    gets: list = []

    def log_message(self, *a):
        pass

    def do_HEAD(self):
        repo, rest = self.path[1:].split("/resolve/")
        rev, path = rest.split("/", 1)
        data = self.files[(repo, path)]
        self.send_response(302)
        self.send_header("X-Repo-Commit", rev)
        self.send_header("X-Linked-Etag", f'"{self.sha[(repo, path)]}"')
        self.send_header("X-Linked-Size", str(len(data)))
        self.send_header("Location", f"http://{self.headers['Host']}/cdn/{repo}/{path}")
        self.send_header("Content-Length", "0")
        self.send_header("Connection", "close")
        self.end_headers()

    def do_GET(self):
        parts = self.path[len("/cdn/"):].split("/")
        repo, path = "/".join(parts[:2]), "/".join(parts[2:])
        data = self.files[(repo, path)]
        a, b = map(int, self.headers["Range"].split("=")[1].split("-"))
        Hub.gets.append((repo, a, b))
        if self.mode.get(repo) == "200":
            self.send_response(200)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Connection", "close")
            self.end_headers()
            try:
                self.wfile.write(data)
            except OSError:
                pass
            return
        body = data[a:b + 1]
        self.send_response(206)
        self.send_header("Content-Range", f"bytes {a}-{b}/{len(data)}")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)


class RunnerTests(Guard):
    GU, DN = 8192, 4096                       # synthetic slice sizes (bytes) standing for 4 MiB and 2 MiB
    EXPERTS = [(0, 0), (0, 64), (5, 185)]

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Hub)
        cls.host = f"127.0.0.1:{cls.srv.server_address[1]}"
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.tmp = tempfile.TemporaryDirectory(dir=TMP)
        # one synthetic "shard" per model: per expert, gate_up slice then down slice, laid out like the fused tensors
        per = {k: (synthetic_models(cls.GU // 2), synthetic_models(cls.DN // 2)) for k in cls.EXPERTS}
        cls.items, cls.local = [], Path(cls.tmp.name) / "aw.safetensors"
        blobs = {m: bytearray(b"HEADER--") for m in f2_run.MODELS}
        for k in cls.EXPERTS:
            for comp, src in (("gate_up_proj", per[k][0]), ("down_proj", per[k][1])):
                for m in f2_run.MODELS:
                    a = len(blobs[m])
                    blobs[m] += src[m]
                    cls.items.append({"model": m, "layer": k[0], "expert": k[1], "component": comp,
                                      "file": "shard.safetensors", "range": [a, len(blobs[m])]})
        cls.blobs = {m: bytes(v) for m, v in blobs.items()}
        cls.local.write_bytes(cls.blobs["aw"])
        Hub.files = {(f"org/{m}", "shard.safetensors"): cls.blobs[m] for m in f2_run.REMOTE}
        Hub.sha = {k: hashlib.sha256(v).hexdigest() for k, v in Hub.files.items()}

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.tmp.cleanup()
        super().tearDownClass()

    def setUp(self):
        Hub.mode, Hub.gets = {}, []

    def groups(self):
        comp = {"gate_up_proj": 0, "down_proj": 1}
        return [(k, sorted((i for i in self.items if (i["layer"], i["expert"]) == k),
                           key=lambda i: (f2_run.MODELS.index(i["model"]), comp[i["component"]]))) for k in self.EXPERTS]

    def fetcher(self, cap=None, slow=0.0):
        per_model = 3 * (self.GU + self.DN)
        cap = cap or per_model
        s = Session(caps={"__total__": 4 * cap, **{m: cap for m in f2_run.REMOTE}}, resolve_base=f"http://{self.host}",
                    allowed_cdn_hosts=frozenset({self.host}), allow_plain_http=True, timeout=10)
        arts = {m: Artifact(m, f"org/{m}", REV, "shard.safetensors", Hub.sha[(f"org/{m}", "shard.safetensors")],
                            len(self.blobs[m])) for m in f2_run.REMOTE}

        def fetch(it):
            time.sleep(slow)
            a, b = it["range"]
            if it["model"] == "aw":
                with open(self.local, "rb") as fh:
                    fh.seek(a)
                    return fh.read(b - a)
            return s.fetch(arts[it["model"]], a, b - 1)
        return s, fetch

    def out(self):
        d = Path(tempfile.mkdtemp(dir=self.tmp.name))
        return d

    def test_e2e_completed(self):
        s, fetch = self.fetcher()
        out = self.out()
        acc = f2_run.run(self.groups(), fetch, out, lambda: 50.0, sample_every=0.01)
        self.assertEqual(acc["status"], "completed")
        self.assertEqual((acc["experts_completed"], acc["matrices_written"]), (3, 9))
        self.assertEqual(acc["received"], acc["processed"])
        self.assertEqual(sum(acc["discarded"].values()), 0)
        self.assertEqual(len(s.log), 4 * 3 * 2)                       # one GET (and one HEAD) per remote slice
        self.assertEqual(s.spent["__total__"], 4 * 3 * (self.GU + self.DN))
        recs = [json.loads(x) for x in (out / "experts.jsonl").read_text().splitlines()]
        self.assertEqual(len(recs), 9)
        self.assertEqual(sorted({r["part"] for r in recs}), ["down", "gate", "up"])
        for r in recs:
            self.assertTrue(r["pairs"]["ctl_grpo|q36"]["bit_identical"])
            self.assertAlmostEqual(r["segment"]["aw"]["foot"], 0.9, delta=0.15)   # small synthetic matrices
        self.assertIn("by_layer", acc["aggregates"])
        # no raw bytes on disk: no 32-byte window of any synthetic slice appears in the outputs
        dump = b"".join(f.read_bytes() for f in out.iterdir())
        for it in self.items[::7]:
            a = it["range"][0] + 64
            self.assertNotIn(self.blobs[it["model"]][a:a + 32], dump)

    def test_e2e_thermal_stop_keeps_finished_experts(self):
        s, fetch = self.fetcher(slow=0.02)
        calls = {"n": 0}

        def tctl():
            calls["n"] += 1
            return 70.0 if calls["n"] < 25 else 95.0
        out = self.out()
        acc = f2_run.run(self.groups(), fetch, out, tctl, sample_every=0.01)
        self.assertTrue(acc["status"].startswith("stopped: Tctl reached 95.0"), acc["status"])
        self.assertLess(acc["experts_completed"], 3)
        recs = (out / "experts.jsonl").read_text().splitlines()
        self.assertEqual(len(recs), 3 * acc["experts_completed"])
        processed, discarded, received = (sum(acc[k].values()) for k in ("processed", "discarded", "received"))
        self.assertEqual(received, processed + discarded)
        self.assertEqual(processed, acc["experts_completed"] * 5 * (self.GU + self.DN))
        n_reads = sum(acc["reads"].values())
        time.sleep(0.2)
        self.assertEqual(len(Hub.gets), sum(acc["reads"][m] for m in f2_run.REMOTE))   # nothing fetched after the stop
        self.assertLessEqual(n_reads, 10 * (acc["experts_completed"] + 1))
        rows = [json.loads(x) for x in (out / "thermal.jsonl").read_text().splitlines()]
        self.assertEqual(rows[-1]["tctl"], 95.0)

    def test_e2e_http_200_aborts_without_body(self):
        Hub.mode = {"org/q36": "200"}
        s, fetch = self.fetcher()
        acc = f2_run.run(self.groups(), fetch, self.out(), lambda: 50.0, sample_every=0.01)
        self.assertTrue(acc["status"].startswith("aborted at q36"), acc["status"])
        self.assertEqual(acc["experts_completed"], 0)
        self.assertEqual(s.body_bytes_read, 2 * (self.GU + self.DN))  # base and q35i of expert 1 only, q36 body unread
        self.assertEqual(sum(acc["discarded"].values()), sum(acc["received"].values()))
        self.assertIsNotNone(s.dead)

    def test_e2e_budget_stops_before_exceeding(self):
        cap = 2 * (self.GU + self.DN) + self.GU                       # room for 2 experts and a half per model
        s, fetch = self.fetcher(cap=cap)
        acc = f2_run.run(self.groups(), fetch, self.out(), lambda: 50.0, sample_every=0.01)
        self.assertTrue(acc["status"].startswith("aborted at base L5"), acc["status"])
        self.assertEqual(acc["experts_completed"], 2)
        self.assertLessEqual(max(s.spent[m] for m in f2_run.REMOTE), cap)

    def test_e2e_ram_guard(self):
        s, fetch = self.fetcher()
        acc = f2_run.run(self.groups(), fetch, self.out(), lambda: 50.0, ram_max=1, sample_every=0.01)
        self.assertTrue(acc["status"].startswith("aborted: RSS"), acc["status"])
        self.assertEqual(acc["experts_completed"], 1)

    def test_unauthorised_session_is_refused_before_any_network(self):
        self.assertEqual(f2_run.AUTHORISED_SESSIONS, frozenset())
        target = Path(self.tmp.name) / "never"
        with self.assertRaises(SystemExit) as cm:
            f2_run.main("A", str(target))
        self.assertIn("not authorised", str(cm.exception))
        self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main()
