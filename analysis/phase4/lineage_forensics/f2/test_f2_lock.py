"""Synthetic lock tests of f2_run.py (2026-11-22): no sub-session is authorised, every attempt is refused before any
network object, output directory or checkpoint read exists, and earlier session records are left untouched.

No network (name resolution and connections are refused), no weight file is opened.

  QWSE_TEST_TMP=<scratch dir> python -I -B test_f2_lock.py -v
"""
from __future__ import annotations

import builtins
import hashlib
import http.client
import io
import os
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "v2"))
import f2_run  # noqa: E402
import range_client  # noqa: E402

TMP = os.environ.get("QWSE_TEST_TMP") or None
LOCKED_RUNNER_SHA = "d1dd228caf6a6b67846ea2ff7ab08eeed37133c75df443d26f99247ee9b28b39"
STATE = Path.home() / ".local/state/qwse/lineage-forensics"


def snapshot():
    """sha256 and mtime of every file of the earlier sessions, plus the list of session directories."""
    out = {"dirs": sorted(p.name for p in STATE.iterdir())}
    for d in STATE.iterdir():
        if d.is_dir():
            for f in d.iterdir():
                st = f.stat()
                out[str(f)] = (hashlib.sha256(f.read_bytes()).hexdigest(), st.st_mtime_ns, st.st_size)
    return out


class LockTests(unittest.TestCase):
    def setUp(self):
        self.events = []
        self._gai, self._open, self._ioopen = socket.getaddrinfo, builtins.open, io.open
        self._c1, self._c2 = http.client.HTTPConnection.connect, http.client.HTTPSConnection.connect
        self._session = range_client.Session
        ev = self.events

        def gai(host, *a, **kw):
            ev.append(("resolve", host))
            raise OSError("test guard: no name resolution")

        def connect(conn):
            ev.append(("connect", conn.host))
            raise OSError("test guard: no connection")

        def watched_open(file, *a, **kw):
            if isinstance(file, (str, os.PathLike)) and str(file).endswith(".safetensors"):
                ev.append(("open_checkpoint", str(file)))
                raise OSError("test guard: checkpoint open refused")
            return self._ioopen(file, *a, **kw)

        class NoSession:
            def __init__(self, *a, **kw):
                ev.append(("session", kw.get("caps")))
                raise RuntimeError("test guard: Session must not be created")
        socket.getaddrinfo = gai
        http.client.HTTPConnection.connect = connect
        http.client.HTTPSConnection.connect = connect
        builtins.open = io.open = watched_open                       # pathlib reads go through io.open
        range_client.Session = NoSession

    def tearDown(self):
        socket.getaddrinfo, builtins.open, io.open = self._gai, self._open, self._ioopen
        http.client.HTTPConnection.connect, http.client.HTTPSConnection.connect = self._c1, self._c2
        range_client.Session = self._session

    def test_runner_is_locked(self):
        self.assertEqual(f2_run.AUTHORISED_SESSIONS, frozenset())
        self.assertEqual(hashlib.sha256((HERE / "f2_run.py").read_bytes()).hexdigest(), LOCKED_RUNNER_SHA)

    def test_sessions_A_B_C_are_refused_before_anything_happens(self):
        before = snapshot()
        with tempfile.TemporaryDirectory(dir=TMP) as d:
            for s in ("A", "B", "C"):
                with self.subTest(session=s):
                    target = Path(d) / f"out_{s}"
                    with self.assertRaises(SystemExit) as cm:
                        f2_run.main(s, str(target))
                    self.assertIn(f"session {s} is not authorised", str(cm.exception))
                    self.assertFalse(target.exists())
            self.assertEqual(os.listdir(d), [])
        self.assertEqual(self.events, [])                             # no Session, no lookup, no connection, no shard opened
        self.assertEqual(snapshot(), before)                          # earlier session records untouched, no new session dir

    def test_unknown_sessions_are_refused(self):
        for s in ("D", "a", "", "A,B", "ABC", "../A"):
            with self.subTest(session=s), self.assertRaises(SystemExit) as cm:
                f2_run.main(s, "/nonexistent/never-created")
            self.assertIn("unknown session", str(cm.exception))
        self.assertFalse(Path("/nonexistent/never-created").exists())
        self.assertEqual(self.events, [])

    def test_existing_session_directory_is_never_reopened(self):
        """Even the precheck path never writes; and a run could not reuse a directory (mkdir exist_ok=False)."""
        before = snapshot()
        for s in ("A", "B", "C"):
            self.assertEqual(f2_run.main(s, str(STATE / "f2A_20261122T101636Z"), precheck=True), 0)
            with self.assertRaises(SystemExit):
                f2_run.main(s, str(STATE / "f2A_20261122T101636Z"))
        self.assertEqual(snapshot(), before)
        self.assertEqual(self.events, [])
        self.assertIn("exist_ok=False", (HERE / "f2_run.py").read_text())

    def test_command_line_is_refused_and_has_no_layer_option(self):
        guard = ("import socket, sys, runpy\n"
                 "def no(*a, **k):\n    raise OSError('blocked')\n"
                 "socket.getaddrinfo = no\n"
                 f"sys.argv = ['f2_run.py'] + sys.argv[1:]\n"
                 f"runpy.run_path({str(HERE / 'f2_run.py')!r}, run_name='__main__')\n")
        with tempfile.TemporaryDirectory(dir=TMP) as d:
            for argv in (["B", f"{d}/o"], ["B", f"{d}/o", "--layers", "15"], ["--layer=15", "B", f"{d}/o"], ["B"]):
                with self.subTest(argv=argv):
                    r = subprocess.run([sys.executable, "-I", "-B", "-c", guard, *argv], capture_output=True, text=True,
                                       timeout=120)
                    self.assertNotEqual(r.returncode, 0)
                    self.assertTrue("not authorised" in r.stderr or "Reads, for one sub-session" in r.stderr, r.stderr[-400:])
            self.assertEqual(os.listdir(d), [])
        src = (HERE / "f2_run.py").read_text()
        self.assertNotIn("argparse", src)
        self.assertNotIn("--layer", src)


if __name__ == "__main__":
    unittest.main()
