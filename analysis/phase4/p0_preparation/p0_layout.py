"""P0 run-directory layout and final manifest (prototype, 2026-11-24). P0 is NOT authorised; synthetic tests only.

  python p0_layout.py prepare RUN_DIR --seed SEED_DIR      # after `qwse_private.py newrun p0-<id>` (owner's P0-D2)
  python p0_layout.py manifest RUN_DIR --command-json FILE  # after the run

prepare: creates sup/, work/, janas_state/, tmp/ (0700) inside an existing private run directory, copies the Janas
seed's janas/ into janas_state/janas and verifies every file against the seed's SEED_MANIFEST.sha256. Nothing else.
manifest: writes RUN_DIR/manifest.json (exclusive, 0600) with the sha256 and size of every file in the run directory
(janas_state excluded: its seed copy is verified at prepare time), the command record and the time.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import qwse_private  # noqa: E402

SUBDIRS = ("sup", "work", "janas_state", "tmp")


def sha256_file(p, chunk=1 << 20):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def tree_state(root):
    """(relative path, mode, sha256 or None) of every entry under root, the root itself included."""
    root = Path(root)
    out = [(".", os.stat(root).st_mode & 0o7777, None)]
    for p in sorted(root.rglob("*")):
        st = os.lstat(p)
        out.append((str(p.relative_to(root)), st.st_mode & 0o7777, sha256_file(p) if p.is_file() else None))
    return out


def prepare(run_dir, seed_dir):
    run = qwse_private.check_dir(run_dir)                # private, 0700, outside the repository
    if any(run.iterdir()):
        raise qwse_private.RecordError(f"{run} is not empty: a run directory is used once")
    old = os.umask(0o077)
    try:
        for d in SUBDIRS:
            os.mkdir(run / d, 0o700)
        seed = Path(seed_dir)
        before = tree_state(seed / "janas")
        dst = run / "janas_state" / "janas"
        # copyfile, not copy2: the read-only modes of the seed are not carried over to the private copy
        shutil.copytree(seed / "janas", dst, symlinks=False, copy_function=shutil.copyfile)
    finally:
        os.umask(old)
    for p in (dst, *dst.rglob("*")):                    # the copy only, its root included: writable for Janas
        os.chmod(p, 0o700 if p.is_dir() else 0o600)
    if tree_state(seed / "janas") != before:            # the seed itself is never touched
        raise qwse_private.RecordError("the seed changed while it was copied")
    bad = []
    lines = (seed / "SEED_MANIFEST.sha256").read_text().splitlines()
    for line in lines:
        want, rel = line.split(None, 1)
        f = run / "janas_state" / "janas" / rel.strip()
        if not f.is_file() or sha256_file(f) != want:
            bad.append(rel.strip())
    if bad:
        raise qwse_private.RecordError(f"seed copy differs from SEED_MANIFEST.sha256: {bad[:5]}")
    for d in SUBDIRS:
        qwse_private.check_dir(run / d)
    return {"run": str(run), "subdirs": list(SUBDIRS), "seed_files_verified": len(lines), "seed_unchanged": True}


def manifest(run_dir, command):
    run = qwse_private.check_dir(run_dir)
    files = {}
    for p in sorted(run.rglob("*")):
        rel = p.relative_to(run)
        if p.is_file() and rel.parts[0] != "janas_state" and rel.name != "manifest.json":
            files[str(rel)] = {"sha256": sha256_file(p), "bytes": p.stat().st_size}
    rec = {"schema": 1, "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "command": command,
           "files": files}
    return qwse_private.write_record(run, "manifest.json", (json.dumps(rec, indent=1) + "\n").encode())


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("run_dir")
    p.add_argument("--seed", required=True)
    m = sub.add_parser("manifest")
    m.add_argument("run_dir")
    m.add_argument("--command-json", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "prepare":
        print(json.dumps(prepare(a.run_dir, a.seed)))
    else:
        print(manifest(a.run_dir, json.loads(Path(a.command_json).read_text())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
