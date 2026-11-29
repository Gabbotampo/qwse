"""Synthetic tests of range_client.py against a local HTTP server (127.0.0.1 only; no remote request, no real data).

  python analysis/phase4/lineage_forensics/v2/test_range_client.py -v
"""
from __future__ import annotations

import hashlib
import http.client
import http.server
import os
import socket
import sys
import threading
import time
import unittest
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from range_client import ALLOWED_CDN_HOSTS, Artifact, FatalRange, Session  # noqa: E402

DATA = os.urandom(1 << 20)                       # the synthetic "shard"
SHA = hashlib.sha256(DATA).hexdigest()
REV = "a" * 40
BIG = 256 << 20                                  # body announced by the 200 response
NEW_CDN = "https://us.aws.cdn.hf.co/xet/shard?sig=1"
CREDENTIAL_HEADERS = ("authorization", "cookie", "proxy-authorization")


class State:
    def __init__(self):
        self.mode, self.heads, self.gets, self.big_sent, self.big_done = "ok", 0, 0, 0, threading.Event()
        self.location, self.seen = None, []       # Location override; (method, lower-case header names) per request


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    state: State = None
    cdn_host = ""

    def log_message(self, *a):
        pass

    def do_HEAD(self):
        s = self.state
        s.heads += 1
        s.seen.append(("HEAD", {k.lower() for k in self.headers.keys()}))
        m = s.mode
        self.send_response(302)
        self.send_header("X-Repo-Commit", "b" * 40 if m == "wrong_rev" else REV)
        self.send_header("X-Linked-Etag", f'"{"0" * 64 if m == "wrong_etag" else SHA}"')
        self.send_header("X-Linked-Size", str(len(DATA)))
        loc = "http://evil.invalid/cdn/x" if m == "bad_redirect" else f"http://{self.cdn_host}/cdn/shard?sig=1"
        loc = s.location or loc
        self.send_header("Location", loc)
        self.send_header("Content-Length", "0")
        self.send_header("Connection", "close")
        self.end_headers()

    def do_GET(self):
        s = self.state
        s.gets += 1
        s.seen.append(("GET", {k.lower() for k in self.headers.keys()}))
        m = s.mode
        a, b = map(int, self.headers["Range"].split("=")[1].split("-"))
        body = DATA[a:b + 1]
        if m == "reset":
            self.connection.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, b"\x01\x00\x00\x00\x00\x00\x00\x00")
            self.connection.close()
            return
        if m == "200big":
            self.send_response(200)
            self.send_header("Content-Length", str(BIG))
            self.send_header("Connection", "close")
            self.end_headers()
            chunk = b"MARKER" + b"\0" * (65536 - 6)
            try:
                while s.big_sent < BIG:
                    self.wfile.write(chunk)
                    s.big_sent += len(chunk)
            except (BrokenPipeError, ConnectionResetError, OSError):
                pass
            finally:
                s.big_done.set()
            return
        if m == "cdn_redirect":
            self.send_response(302)
            self.send_header("Location", "http://evil.invalid/")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        self.send_response(206)
        cr = {"bad_start": f"bytes {a + 1}-{b}/{len(DATA)}", "bad_end": f"bytes {a}-{b + 1}/{len(DATA)}",
              "bad_total": f"bytes {a}-{b}/{len(DATA) + 1}", "malformed_cr": f"bytes {a}-{b}",
              "wrong_file": f"bytes {a}-{b}/{len(DATA) * 2}"}.get(m, f"bytes {a}-{b}/{len(DATA)}")
        self.send_header("Content-Range", cr)
        if m == "dup_cr":
            self.send_header("Content-Range", cr)
        if m == "gzip":
            self.send_header("Content-Encoding", "gzip")
        if m == "chunked":
            self.send_header("Transfer-Encoding", "chunked")
            self.end_headers()
            self.wfile.write(b"%x\r\n" % len(body) + body + b"\r\n0\r\n\r\n")
            return
        cl = {"bad_cl": len(body) + 1, "longer": len(body) + 7}.get(m, len(body))
        self.send_header("Content-Length", str(cl))
        self.send_header("Connection", "close")
        self.end_headers()
        if m == "truncated":
            self.wfile.write(body[: len(body) // 2])
            self.wfile.flush()
            self.connection.shutdown(socket.SHUT_WR)
            return
        if m == "longer":
            self.wfile.write(body + b"EXTRA!!")
            return
        if m == "midbody_cut":
            self.wfile.write(body[:100])
            self.wfile.flush()
            self.connection.close()
            return
        self.wfile.write(body)


@dataclass
class RoutedSession(Session):
    """Production settings: default resolve_base (https://huggingface.co), default allowlist, https only. Only the
    transport is replaced: a connection to huggingface.co or to an allowed CDN host goes to the local server over plain
    TCP. Every host, scheme, port and identity check of the client runs unchanged. Any other host is recorded and never
    dialled."""
    dialed: list = field(default_factory=list)
    local_port = 0

    def _conn(self, url):
        u = urlsplit(url)
        self.dialed.append(u.netloc)
        if u.scheme != "https":
            if self.allow_plain_http:
                raise RuntimeError(f"test transport: plain http is never dialled: {url}")
            return super()._conn(url)                                 # refuses without opening a connection
        if u.netloc != "huggingface.co" and u.netloc not in ALLOWED_CDN_HOSTS:
            raise RuntimeError(f"test transport: would dial a host that is not allowed: {u.netloc}")
        return http.client.HTTPConnection("127.0.0.1", self.local_port, timeout=self.timeout), u


class RangeClientTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.blocked, cls._getaddrinfo = [], socket.getaddrinfo

        def local_only(host, *a, **kw):                               # no request may leave 127.0.0.1
            if host not in ("127.0.0.1", "localhost"):
                cls.blocked.append(host)
                raise OSError(f"test guard: name resolution refused for {host}")
            return cls._getaddrinfo(host, *a, **kw)
        socket.getaddrinfo = local_only
        cls.state = State()
        Handler.state = cls.state
        cls.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.host = f"127.0.0.1:{cls.srv.server_address[1]}"
        Handler.cdn_host = cls.host
        RoutedSession.local_port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        socket.getaddrinfo = cls._getaddrinfo
        assert cls.blocked == [], f"an external host was looked up: {cls.blocked}"

    def setUp(self):
        self.state.mode, self.state.heads, self.state.gets, self.state.big_sent = "ok", 0, 0, 0
        self.state.big_done.clear()
        self.state.location, self.state.seen = None, []
        self.art = Artifact("m", "org/repo", REV, "model-00001-of-00002.safetensors", SHA, len(DATA))

    def session(self, cap=1 << 22):
        return Session(caps={"__total__": cap, "m": cap}, resolve_base=f"http://{self.host}",
                       allowed_cdn_hosts=frozenset({self.host}), allow_plain_http=True, timeout=10)

    def fatal(self, mode, a=100, b=4195, cap=1 << 22, s=None):
        self.state.mode = mode
        s = s or self.session(cap)
        with self.assertRaises(FatalRange):
            s.fetch(self.art, a, b)
        self.assertIsNotNone(s.dead)
        with self.assertRaises(FatalRange):                           # a dead session refuses everything after
            s.fetch(self.art, 500_000, 500_010)
        return s

    # the 14 required cases
    def test_01_correct_206_accepted(self):
        s = self.session()
        self.assertEqual(s.fetch(self.art, 100, 4195), DATA[100:4196])
        self.assertEqual(s.log[-1]["sha256"], hashlib.sha256(DATA[100:4196]).hexdigest())
        self.assertEqual(s.spent["__total__"], 4096)

    def test_02_200_large_body_not_consumed(self):
        s = self.fatal("200big")
        self.assertTrue(self.state.big_done.wait(20), "server never noticed the closed connection")
        self.assertEqual(s.body_bytes_read, 0)                        # the client read no body byte
        self.assertLess(self.state.big_sent, 32 << 20)                # only socket buffers were filled, not 256 MiB
        self.assertIn("status 200", s.dead)

    def test_03_bad_start(self):
        self.fatal("bad_start")

    def test_04_bad_end(self):
        self.fatal("bad_end")

    def test_05_bad_total(self):
        self.fatal("bad_total")

    def test_06_bad_content_length(self):
        self.fatal("bad_cl")

    def test_07_truncated_body(self):
        self.fatal("truncated")

    def test_08_longer_body(self):
        self.fatal("longer")

    def test_09_wrong_lfs_identity(self):
        s = self.fatal("wrong_etag")
        self.assertEqual(self.state.gets, 0)

    def test_10_unauthorised_redirect(self):
        s = self.fatal("bad_redirect")
        self.assertEqual(self.state.gets, 0)

    def test_11_compression(self):
        self.fatal("gzip")

    def test_12_budget_before_request(self):
        s = self.fatal("ok", cap=1000)
        self.assertEqual((self.state.heads, self.state.gets), (0, 0))

    def test_13_error_mid_session_no_fallback(self):
        s = self.session()
        s.fetch(self.art, 0, 99)
        self.state.mode = "reset"
        gets_before = self.state.gets
        with self.assertRaises(FatalRange):
            s.fetch(self.art, 200, 299)
        self.assertEqual(self.state.gets, gets_before + 1)            # exactly one attempt: no retry, no fallback
        self.state.mode = "ok"
        with self.assertRaises(FatalRange):
            s.fetch(self.art, 400, 499)
        self.assertEqual(self.state.gets, gets_before + 1)

    def test_14_other_revision_or_file(self):
        self.fatal("wrong_rev")
        self.fatal("wrong_file")

    # additional cases
    def test_duplicate_and_malformed_headers(self):
        self.fatal("dup_cr")
        self.fatal("malformed_cr")

    def test_chunked_refused(self):
        self.fatal("chunked")

    def test_connection_cut_during_body(self):
        self.fatal("midbody_cut")

    def test_overlapping_and_duplicate_ranges(self):
        s = self.session()
        s.fetch(self.art, 0, 999)
        heads = self.state.heads
        with self.assertRaises(FatalRange):
            s.fetch(self.art, 500, 1500)
        self.assertEqual(self.state.heads, heads)                     # refused before any request
        s2 = self.session()
        s2.fetch(self.art, 0, 9)
        with self.assertRaises(FatalRange):
            s2.fetch(self.art, 0, 9)

    def test_cdn_redirect_refused(self):
        self.fatal("cdn_redirect")

    def test_out_of_file_offsets(self):
        s = self.session()
        for a, b in ((0, len(DATA)), (-1, 10), (10, 5)):
            s = self.session()
            with self.assertRaises(FatalRange):
                s.fetch(self.art, a, b)
        self.assertEqual(self.state.heads, 0)

    def test_budget_race(self):
        s = self.session(cap=4096)
        results = []

        def go(i):
            try:
                s.fetch(self.art, i * 10000, i * 10000 + 4095)
                results.append("ok")
            except FatalRange:
                results.append("refused")
        ts = [threading.Thread(target=go, args=(i,)) for i in range(8)]
        [t.start() for t in ts]
        [t.join() for t in ts]
        self.assertEqual(results.count("ok"), 1)
        self.assertLessEqual(self.state.gets, 1)
        self.assertEqual(s.spent["__total__"], 4096)

    def test_identity_must_be_complete(self):
        with self.assertRaises(FatalRange):
            Artifact("m", "org/repo", "main", "x", SHA, 10)           # a branch name is not an immutable revision
        with self.assertRaises(FatalRange):
            Artifact("m", "org/repo", REV, "x", "", 10)               # unknown LFS sha256

    def test_https_only_in_production(self):
        s = Session(caps={"__total__": 10_000, "m": 10_000}, resolve_base=f"http://{self.host}")
        with self.assertRaises(FatalRange):
            s.fetch(self.art, 0, 9)
        self.assertEqual(self.state.heads, 0)

    # us.aws.cdn.hf.co (added 2026-11-22): production settings, local transport only
    def routed(self, cap=1 << 22):
        return RoutedSession(caps={"__total__": cap, "m": cap}, timeout=10)

    def rfatal(self, mode, location, cap=1 << 22):
        self.state.mode, self.state.location = mode, location
        return self.fatal(mode, s=self.routed(cap))

    def assert_no_credentials(self):
        for method, names in self.state.seen:
            self.assertFalse(names & set(CREDENTIAL_HEADERS), f"{method} carried credentials")

    def test_cdn_00_allowlist_is_exact(self):
        self.assertEqual(ALLOWED_CDN_HOSTS, {"cas-bridge.xethub.hf.co", "cdn-lfs.hf.co", "cdn-lfs-us-1.hf.co",
                                             "cdn-lfs-eu-1.hf.co", "cdn-lfs.huggingface.co", "us.aws.cdn.hf.co"})
        self.assertIs(Session(caps={}).allowed_cdn_hosts, ALLOWED_CDN_HOSTS)
        for h in ALLOWED_CDN_HOSTS:                                   # bare lower-case host names, no pattern
            self.assertRegex(h, r"^[a-z0-9-]+(\.[a-z0-9-]+)+$")

    def test_cdn_01_redirect_to_new_cdn_accepted(self):
        self.state.location = NEW_CDN
        s = self.routed()
        self.assertEqual(s.fetch(self.art, 100, 4195), DATA[100:4196])
        self.assertEqual(s.dialed, ["huggingface.co", "us.aws.cdn.hf.co"])
        self.assertEqual((self.state.heads, self.state.gets, s.body_bytes_read), (1, 1, 4096))
        self.assertIsNone(s.dead)
        self.assert_no_credentials()

    def test_cdn_02_other_cdn_host_refused(self):
        for host in ("eu.aws.cdn.hf.co", "us.gcp.cdn.hf.co", "aws.cdn.hf.co", "cdn.hf.co", "cdn-lfs-ap-1.hf.co"):
            with self.subTest(host=host):
                self.setUp()
                s = self.rfatal("ok", f"https://{host}/xet/shard")
                self.assertEqual((self.state.gets, s.dialed), (0, ["huggingface.co"]))

    def test_cdn_03_lookalike_domain_refused(self):
        for host in ("evil-hf.co", "us.aws.cdn.evil-hf.co", "us.aws.cdn.hf.co.evil-hf.co",
                     "us.aws.cdn.hf.co.evil.invalid"):
            with self.subTest(host=host):
                self.setUp()
                s = self.rfatal("ok", f"https://{host}/xet/shard")
                self.assertEqual((self.state.gets, s.dialed), (0, ["huggingface.co"]))

    def test_cdn_04_unauthorised_hf_subdomain_refused(self):
        for host in ("x.hf.co", "evil.us.aws.cdn.hf.co", "us-aws.cdn.hf.co", "hf.co", "US.AWS.CDN.HF.CO",
                     "us.aws.cdn.hf.co.", "user@us.aws.cdn.hf.co", "us.aws.cdn.hf.co@evil.invalid"):
            with self.subTest(host=host):
                self.setUp()
                s = self.rfatal("ok", f"https://{host}/xet/shard")
                self.assertEqual((self.state.gets, s.dialed), (0, ["huggingface.co"]))

    def test_cdn_05_other_port_refused(self):
        for port in (8443, 80, 443, 0):                               # even an explicit :443 is not the exact host
            with self.subTest(port=port):
                self.setUp()
                s = self.rfatal("ok", f"https://us.aws.cdn.hf.co:{port}/xet/shard")
                self.assertEqual((self.state.gets, s.dialed), (0, ["huggingface.co"]))

    def test_cdn_06_plain_http_refused(self):
        s = self.rfatal("ok", "http://us.aws.cdn.hf.co/xet/shard")
        self.assertEqual((self.state.gets, s.dialed), (0, ["huggingface.co"]))

    def test_cdn_07_further_redirect_from_cdn_refused(self):
        s = self.rfatal("cdn_redirect", NEW_CDN)                      # the CDN answers 302 to http://evil.invalid/
        self.assertEqual(self.state.gets, 1)
        self.assertEqual(s.dialed, ["huggingface.co", "us.aws.cdn.hf.co"])
        self.assertIn("status 302", s.dead)
        self.assert_no_credentials()

    def test_cdn_08_200_from_new_cdn_body_not_consumed(self):
        s = self.rfatal("200big", NEW_CDN)
        self.assertTrue(self.state.big_done.wait(20), "server never noticed the closed connection")
        self.assertEqual(s.body_bytes_read, 0)
        self.assertLess(self.state.big_sent, 32 << 20)
        self.assertIn("status 200", s.dead)

    def test_cdn_09_206_from_new_cdn_needs_every_check(self):
        for mode in ("bad_start", "bad_end", "bad_total", "bad_cl", "truncated", "longer", "gzip", "chunked",
                     "dup_cr", "malformed_cr", "wrong_file", "midbody_cut", "reset"):
            with self.subTest(mode=mode):
                self.setUp()
                s = self.rfatal(mode, NEW_CDN)
                self.assertEqual(self.state.gets, 1)                  # one attempt, no retry, no fallback
                self.assertEqual(s.dialed, ["huggingface.co", "us.aws.cdn.hf.co"])
                self.assertEqual(s.log, [])

    def test_cdn_10_identity_and_budget_checked_before_new_cdn(self):
        for mode in ("wrong_etag", "wrong_rev"):
            with self.subTest(mode=mode):
                self.setUp()
                s = self.rfatal(mode, NEW_CDN)
                self.assertEqual((self.state.gets, s.dialed), (0, ["huggingface.co"]))
        self.setUp()
        s = self.rfatal("ok", NEW_CDN, cap=1000)
        self.assertEqual((self.state.heads, self.state.gets, s.dialed), (0, 0, []))

    def test_cdn_11_new_cdn_cannot_be_the_resolve_origin(self):
        for base in ("https://us.aws.cdn.hf.co", "https://us.aws.cdn.hf.co:8443", "https://huggingface.co.evil.invalid",
                     "https://huggingface.co:8443", "http://huggingface.co", "https://huggingface.co/"):
            with self.subTest(base=base):
                self.setUp()
                self.state.location = NEW_CDN
                s = RoutedSession(caps={"__total__": 1 << 22, "m": 1 << 22}, resolve_base=base, timeout=10)
                with self.assertRaises(FatalRange):
                    s.fetch(self.art, 100, 4195)
                self.assertEqual((self.state.heads, self.state.gets, s.dialed, s.spent), (0, 0, [], {}))
                self.assertIsNotNone(s.dead)
        s = RoutedSession(caps={"__total__": 1 << 22, "m": 1 << 22}, resolve_base="http://us.aws.cdn.hf.co",
                          allow_plain_http=True, timeout=10)          # not even in test mode
        with self.assertRaises(FatalRange):
            s.fetch(self.art, 100, 4195)
        self.assertEqual((self.state.heads, s.dialed, s.spent), (0, [], {}))


if __name__ == "__main__":
    unittest.main()
