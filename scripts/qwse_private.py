#!/usr/bin/env python3
"""Private run records for rr1 sessions (Phase 4, 2026-11-20; docs/phase4/PHASE4_PRIVATE_RUN_RECORDS.md).

Detailed per-run records (thermal guard state and events, wrapper record, memory measurement with PIDs, cgroups and
commands, memory guard record, environment dump, input hashes, thermal log) are kept OUTSIDE the repository, in

    $HOME/.local/state/qwse/rr1-runs/<YYYY-MM-DD>_<run id>/

so the public export (scripts/export_public.py, frozen, unchanged: it only copies from the repository) can never
include them. The root and every run directory are 0700, record files 0600; nothing follows an unverified symbolic
link; a run directory and a record are created exclusively (an existing one is never reused or overwritten); a
failed write (no space, read-only, permissions) raises RecordError with the reason and leaves earlier data intact.
Existing directories with insecure permissions are reported, never changed.

  qwse_private.py newrun RUN_ID          create the run directory, print its path
  qwse_private.py check DIR [--run]      verify DIR (secure, outside repository and export; --run: under the root)
  qwse_private.py write DIR NAME         store stdin as record DIR/NAME (exclusive, atomic, 0600)
"""
from __future__ import annotations

import errno
import os
import re
import stat
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RUN_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,80}$")
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,120}$")


class RecordError(Exception):
    pass


def home() -> Path:
    return Path(os.environ.get("HOME") or os.path.expanduser("~"))


def private_root(h: Path | None = None) -> Path:
    return (h or home()) / ".local" / "state" / "qwse" / "rr1-runs"


def export_dest(h: Path | None = None) -> Path:
    return (h or home()) / "Progetti" / "qwse-public"      # export_public.py's default destination


def _inside(real: Path, base: Path) -> bool:
    try:
        b = base.resolve()
    except OSError:
        return False
    return real == b or b in real.parents


def check_dir(p: Path | str, run: bool = False) -> Path:
    """Verify a record directory: exists, is a directory and not a symlink, owned by this user, no group/other
    permissions, outside the repository and the export destination; run=True: also directly under the private root
    with no symlink between $HOME and it. Returns its real path; RecordError otherwise (nothing is changed)."""
    p = Path(os.path.abspath(p))
    try:
        st = os.lstat(p)
    except FileNotFoundError:
        raise RecordError(f"{p} does not exist") from None
    if stat.S_ISLNK(st.st_mode):
        raise RecordError(f"{p} is a symbolic link: refused")
    if not stat.S_ISDIR(st.st_mode):
        raise RecordError(f"{p} is not a directory")
    real = Path(os.path.realpath(p))
    if _inside(real, REPO):
        raise RecordError(f"{p} is inside the repository {REPO}: records must stay private")
    if _inside(real, export_dest()):
        raise RecordError(f"{p} is inside the export destination {export_dest()}")
    if st.st_uid != os.getuid():
        raise RecordError(f"{p} is owned by uid {st.st_uid}, not {os.getuid()}")
    if st.st_mode & 0o077:
        raise RecordError(f"{p} has insecure permissions {oct(st.st_mode & 0o777)}; not changed (fix it by hand)")
    if run:
        root = private_root()
        if p.parent != root:
            raise RecordError(f"{p} is not a run directory under {root}")
        cur = home()
        for part in p.relative_to(home()).parts:
            cur = cur / part
            if cur.is_symlink():
                raise RecordError(f"{cur} is a symbolic link: refused")
        check_dir(root)
    return real


def ensure_root() -> Path:
    """Create $HOME/.local/state/qwse/rr1-runs (missing levels 0700, never through a symlink) and verify it."""
    h, root = home(), private_root()
    old = os.umask(0o077)
    try:
        cur = h
        for part in root.relative_to(h).parts:
            cur = cur / part
            if cur.is_symlink():
                raise RecordError(f"{cur} is a symbolic link: refused")
            if not cur.exists():
                try:
                    os.mkdir(cur, 0o700)
                except FileExistsError:
                    pass
                except OSError as e:
                    raise RecordError(f"cannot create {cur}: {e.strerror}") from None
    finally:
        os.umask(old)
    check_dir(root)
    return root


def new_run_dir(run_id: str, day: str | None = None) -> Path:
    """A new, empty run directory <root>/<day>_<run id> (0700). An existing one is never reused."""
    if not RUN_ID_RE.match(run_id):
        raise RecordError(f"invalid run id {run_id!r}")
    root = ensure_root()
    d = root / f"{day or time.strftime('%Y-%m-%d')}_{run_id}"
    old = os.umask(0o077)
    try:
        os.mkdir(d, 0o700)
    except FileExistsError:
        raise RecordError(f"{d} exists: run id {run_id!r} already used that day; not reused") from None
    except OSError as e:
        raise RecordError(f"cannot create {d}: {e.strerror}") from None
    finally:
        os.umask(old)
    check_dir(d, run=True)
    return d


def write_record(d: Path | str, name: str, data: bytes, mode: int = 0o600) -> Path:
    """Store data as d/name: written to a temporary file (O_EXCL, O_NOFOLLOW, `mode`, 0600 by default), fsynced,
    then linked into place, which fails if the name exists. Never overwrites; on any error nothing partial is left.
    (mode 0644 is used only for SANITISED public summaries, rr1_benchmark_summary.py.)"""
    if mode not in (0o600, 0o644):
        raise RecordError(f"unsupported record mode {oct(mode)}")
    d = Path(d)
    if not NAME_RE.match(name):
        raise RecordError(f"invalid record name {name!r}")
    try:
        dfd = os.open(d, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    except OSError as e:
        raise RecordError(f"cannot open record directory {d}: {e.strerror}") from None
    tmp = f".{name}.tmp-{os.getpid()}"
    try:
        try:
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=dfd)
            try:
                if mode != 0o600:
                    os.fchmod(fd, mode)
                view = memoryview(data)
                while view:
                    view = view[os.write(fd, view):]
                os.fsync(fd)
            finally:
                os.close(fd)
            try:
                os.link(tmp, name, src_dir_fd=dfd, dst_dir_fd=dfd, follow_symlinks=False)
            except FileExistsError:
                raise RecordError(f"{d / name} exists: not overwritten") from None
            os.fsync(dfd)
        except OSError as e:
            code = errno.errorcode.get(e.errno, str(e.errno))
            raise RecordError(f"writing {d / name} failed: {code} ({e.strerror})") from None
        finally:
            try:
                os.unlink(tmp, dir_fd=dfd)
            except OSError:
                pass
    finally:
        os.close(dfd)
    return d / name


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    try:
        if a[:1] == ["newrun"] and len(a) == 2:
            print(new_run_dir(a[1]))
        elif a[:1] == ["check"] and len(a) in (2, 3) and a[2:] in ([], ["--run"]):
            check_dir(a[1], run=a[2:] == ["--run"])
        elif a[:1] == ["write"] and len(a) == 3:
            write_record(a[1], a[2], sys.stdin.buffer.read())
        else:
            print(__doc__.strip().splitlines()[-3:], file=sys.stderr)
            return 2
    except RecordError as e:
        print(f"private record error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
