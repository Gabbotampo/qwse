"""Fail-closed HTTP Range client for the lineage forensics (PHASE4_TENSOR_FORENSIC_METHOD_V2).

No real request is made by this module on import or by its tests; the tests use a local synthetic server.

For every range:
1. check before any network use: the artefact is known (repository, 40-hex revision, path, LFS sha256, size); the
   range lies inside the file; it overlaps nothing already requested; the budget (global and per model, reserved
   under a lock) allows it;
2. resolve without following redirects (HEAD): status 302/307, X-Repo-Commit == revision, X-Linked-Etag == LFS
   sha256, X-Linked-Size == size, Location on an allowed host;
   the resolve is always made against the Hugging Face service itself (https://huggingface.co outside the tests) and
   never against a CDN host, so a CDN host is reached only through a Location that passed the identity checks;
3. GET the Location with `Range: bytes=a-b` and `Accept-Encoding: identity`; before reading any body byte:
   status exactly 206, exactly one valid Content-Range equal to a-b/size, exactly one Content-Length == b-a+1, no
   Transfer-Encoding, no Content-Encoding other than identity; then read exactly b-a+1 bytes and require EOF.
Any failure is fatal: the response is closed unread, the session is marked dead and refuses every later request.
There is no retry, no second endpoint and no fallback to a full download.
"""
from __future__ import annotations

import hashlib
import http.client
import re
import threading
import time
from dataclasses import dataclass, field
from urllib.parse import urlsplit

CR = re.compile(r"bytes (\d+)-(\d+)/(\d+)")
HEX40, HEX64 = re.compile(r"[0-9a-f]{40}"), re.compile(r"[0-9a-f]{64}")
RESOLVE_BASE = "https://huggingface.co"
# Exact host names (netloc, so no port, no user info); no wildcard and no suffix rule.
# us.aws.cdn.hf.co: added 2026-11-22 after the first F1 session aborted on a redirect to it.
ALLOWED_CDN_HOSTS = frozenset({"cas-bridge.xethub.hf.co", "cdn-lfs.hf.co", "cdn-lfs-us-1.hf.co", "cdn-lfs-eu-1.hf.co",
                               "cdn-lfs.huggingface.co", "us.aws.cdn.hf.co"})
READ_CHUNK = 1 << 20


class FatalRange(Exception):
    pass


@dataclass(frozen=True)
class Artifact:
    model: str
    repo: str
    revision: str
    path: str
    lfs_sha256: str
    size: int

    def __post_init__(self):
        if not (HEX40.fullmatch(self.revision) and HEX64.fullmatch(self.lfs_sha256) and self.size > 0):
            raise FatalRange(f"artefact identity incomplete: {self}")


@dataclass
class Session:
    caps: dict                                   # {"__total__": n, model: n}; every key is a hard limit in bytes
    resolve_base: str = RESOLVE_BASE
    allowed_cdn_hosts: frozenset = ALLOWED_CDN_HOSTS
    allow_plain_http: bool = False               # tests only (local server)
    timeout: float = 60.0
    spent: dict = field(default_factory=dict)
    requested: dict = field(default_factory=dict)  # artefact -> list of (a, b) inclusive
    log: list = field(default_factory=list)
    dead: str | None = None
    body_bytes_read: int = 0                     # bytes the client itself read from response bodies
    _lock: threading.Lock = field(default_factory=threading.Lock)

    # ------------------------------------------------------------------ helpers
    def _fatal(self, msg, resp=None, conn=None):
        for x in (resp, conn):
            try:
                if x is not None:
                    x.close()
            except Exception:
                pass
        self.dead = self.dead or msg
        raise FatalRange(msg)

    def _conn(self, url):
        u = urlsplit(url)
        if u.scheme == "https":
            return http.client.HTTPSConnection(u.hostname, u.port or 443, timeout=self.timeout), u
        if u.scheme == "http" and self.allow_plain_http:
            return http.client.HTTPConnection(u.hostname, u.port or 80, timeout=self.timeout), u
        raise FatalRange(f"scheme not allowed: {url}")

    @staticmethod
    def _one(resp, name):
        vals = resp.headers.get_all(name) or []
        if len(vals) != 1:
            raise FatalRange(f"header {name}: expected exactly one, got {len(vals)}")
        return vals[0].strip()

    def _check_origin(self):
        r = urlsplit(self.resolve_base)
        if r.hostname in self.allowed_cdn_hosts:
            self.dead = f"resolve_base {self.resolve_base} is a CDN host, not the resolve service"
            raise FatalRange(self.dead)
        if not self.allow_plain_http and self.resolve_base != RESOLVE_BASE:
            self.dead = f"resolve_base {self.resolve_base} != {RESOLVE_BASE}"
            raise FatalRange(self.dead)

    def _reserve(self, art, a, b):
        n = b - a + 1
        with self._lock:
            if self.dead:
                raise FatalRange(f"session dead: {self.dead}")
            for (x, y) in self.requested.get(art, []):
                if a <= y and x <= b:
                    self.dead = f"overlapping or duplicate range {a}-{b} with {x}-{y} on {art.path}"
                    raise FatalRange(self.dead)
            for key in ("__total__", art.model):
                if key not in self.caps:
                    self.dead = f"no budget defined for {key}"
                    raise FatalRange(self.dead)
                if self.spent.get(key, 0) + n > self.caps[key]:
                    self.dead = f"budget {key} would be exceeded ({self.spent.get(key, 0) + n} > {self.caps[key]})"
                    raise FatalRange(self.dead)
            for key in ("__total__", art.model):
                self.spent[key] = self.spent.get(key, 0) + n
            self.requested.setdefault(art, []).append((a, b))

    # ------------------------------------------------------------------ the two steps
    def _resolve(self, art):
        url = f"{self.resolve_base}/{art.repo}/resolve/{art.revision}/{art.path}"
        conn, u = self._conn(url)
        resp = None
        try:
            conn.request("HEAD", u.path + (f"?{u.query}" if u.query else ""), headers={"Accept-Encoding": "identity"})
            resp = conn.getresponse()
            if resp.status not in (302, 307):
                self._fatal(f"resolve: status {resp.status}, expected a redirect without following it", resp, conn)
            commit = self._one(resp, "X-Repo-Commit")
            etag = self._one(resp, "X-Linked-Etag").strip('"')
            size = self._one(resp, "X-Linked-Size")
            loc = self._one(resp, "Location")
            if commit != art.revision:
                self._fatal(f"resolve: X-Repo-Commit {commit} != {art.revision}", resp, conn)
            if etag != art.lfs_sha256:
                self._fatal(f"resolve: X-Linked-Etag {etag} != expected LFS sha256", resp, conn)
            if not size.isdigit() or int(size) != art.size:
                self._fatal(f"resolve: X-Linked-Size {size} != {art.size}", resp, conn)
            lu = urlsplit(loc)
            host = lu.netloc
            if lu.scheme != "https" and not (self.allow_plain_http and lu.scheme == "http"):
                self._fatal(f"redirect scheme not allowed: {loc}", resp, conn)
            if host not in self.allowed_cdn_hosts:
                self._fatal(f"redirect to a host that is not allowed: {host}", resp, conn)
            return loc
        except FatalRange:
            raise
        except Exception as e:
            self._fatal(f"resolve failed: {type(e).__name__}: {e}", resp, conn)
        finally:
            for x in (resp, conn):
                try:
                    x and x.close()
                except Exception:
                    pass

    def _get_range(self, art, loc, a, b):
        n = b - a + 1
        conn, u = self._conn(loc)
        resp = None
        try:
            conn.request("GET", u.path + (f"?{u.query}" if u.query else ""),
                         headers={"Range": f"bytes={a}-{b}", "Accept-Encoding": "identity"})
            resp = conn.getresponse()                       # status line and headers only; no body is read here
            if resp.status != 206:
                self._fatal(f"range: status {resp.status}, expected 206 (body not read, connection closed)", resp, conn)
            if resp.headers.get_all("Transfer-Encoding"):
                self._fatal("range: Transfer-Encoding present (chunked bodies are refused)", resp, conn)
            enc = resp.headers.get_all("Content-Encoding") or []
            if any(e.strip().lower() != "identity" for e in enc):
                self._fatal(f"range: Content-Encoding {enc} (only identity is accepted)", resp, conn)
            m = CR.fullmatch(self._one(resp, "Content-Range"))
            if not m:
                self._fatal("range: Content-Range malformed", resp, conn)
            s, e, t = map(int, m.groups())
            if (s, e) != (a, b):
                self._fatal(f"range: Content-Range {s}-{e} != requested {a}-{b}", resp, conn)
            if t != art.size:
                self._fatal(f"range: total size {t} != {art.size}", resp, conn)
            cl = self._one(resp, "Content-Length")
            if not cl.isdigit() or int(cl) != n:
                self._fatal(f"range: Content-Length {cl} != {n}", resp, conn)
            buf, h = bytearray(), hashlib.sha256()
            while len(buf) < n:
                chunk = resp.read(min(READ_CHUNK, n - len(buf)))
                if not chunk:
                    self._fatal(f"range: body ended after {len(buf)} of {n} bytes", resp, conn)
                self.body_bytes_read += len(chunk)
                buf += chunk
                h.update(chunk)
            if resp.read(1):
                self._fatal("range: body longer than requested", resp, conn)
            return bytes(buf), h.hexdigest()
        except FatalRange:
            raise
        except Exception as e:
            self._fatal(f"range failed: {type(e).__name__}: {e}", resp, conn)
        finally:
            for x in (resp, conn):
                try:
                    x and x.close()
                except Exception:
                    pass

    def fetch(self, art: Artifact, a: int, b: int) -> bytes:
        """Inclusive byte range [a, b] of the artefact, or FatalRange (and the session is dead)."""
        if self.dead:
            raise FatalRange(f"session dead: {self.dead}")
        if not (isinstance(a, int) and isinstance(b, int) and 0 <= a <= b < art.size):
            self.dead = f"range {a}-{b} outside the file (size {art.size})"
            raise FatalRange(self.dead)
        self._check_origin()
        self._reserve(art, a, b)
        try:
            loc = self._resolve(art)
            data, digest = self._get_range(art, loc, a, b)
        except FatalRange as e:
            self.dead = self.dead or str(e)
            raise
        self.log.append({"model": art.model, "repo": art.repo, "revision": art.revision, "path": art.path,
                         "range": [a, b], "bytes": len(data), "sha256": digest, "at": time.time()})
        return data
