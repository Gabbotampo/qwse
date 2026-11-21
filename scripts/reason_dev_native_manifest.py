#!/usr/bin/env python3
"""Static freeze manifest of reason-dev's native tool and its libraries (Phase 4, 2026-11-21;
docs/phase4/PHASE4_REASON_DEV_DEPENDENCY_MANIFEST.md). NOTHING is executed: ELF facts come from `readelf -d -W -h -l`
(a static reader), hashes from the files' bytes, provenance from `git` (tools/llama.cpp) and `pacman -Qoq` (system
libraries), resolution of system libraries from the loader cache listing `ldconfig -p`.

  reason_dev_native_manifest.py build OUT.json        write the manifest (refuses an existing file)
  reason_dev_native_manifest.py check MANIFEST.json   re-verify every recorded hash and ELF fact (exit 1 on drift)
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
BIN_DIR = "tools/llama.cpp/build/bin"
BINARY = f"{BIN_DIR}/llama-tokenize"
SCHEMA = "qwse-reason-dev-native-deps/1"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def elf(p: Path) -> dict:
    d = subprocess.run(["readelf", "-d", "-W", str(p)], capture_output=True, text=True, check=True,
                       env={"LC_ALL": "C", "PATH": "/usr/bin"}).stdout
    h = subprocess.run(["readelf", "-h", "-l", "-W", str(p)], capture_output=True, text=True, check=True,
                       env={"LC_ALL": "C", "PATH": "/usr/bin"}).stdout
    get = lambda tag: re.findall(rf"\({tag}\)\s+\S+.*?\[(.*?)\]", d)
    interp = re.search(r"Requesting program interpreter: (.*?)\]", h)
    return {"class": re.search(r"Class:\s+(\S+)", h).group(1), "machine": re.search(r"Machine:\s+(.+)", h).group(1).strip(),
            "type": re.search(r"Type:\s+(\S+)", h).group(1), "interpreter": interp.group(1) if interp else None,
            "soname": (get("SONAME") or [None])[0], "needed": get("NEEDED"), "runpath": (get("RUNPATH") or [None])[0],
            "rpath": (get("RPATH") or [None])[0]}


def system_lib(name: str) -> dict:
    cache = subprocess.run(["ldconfig", "-p"], capture_output=True, text=True, env={"LC_ALL": "C", "PATH": "/usr/bin:/sbin"}).stdout
    path = next((l.split("=>")[-1].strip() for l in cache.splitlines()
                 if l.strip().startswith(name + " ") and "x86-64" in l), None)
    pkg = subprocess.run(["pacman", "-Qoq", path], capture_output=True, text=True).stdout.strip() if path else ""
    return {"name": name, "resolved": path, "package": pkg or None,
            "sha256": sha(Path(path)) if path and Path(path).is_file() else None}


def build() -> dict:
    b = REPO / BINARY
    if b.is_symlink() or not b.is_file():
        raise SystemExit("binary missing")
    be = elf(b)
    queue, libs, system = list(be["needed"]), {}, {}
    while queue:                                         # transitive closure over DT_NEEDED
        n = queue.pop(0)
        if n in libs or n in system:
            continue
        cand = REPO / BIN_DIR / n
        if cand.exists():
            real = cand.resolve()
            e = elf(real)
            if e["soname"] != n:
                raise SystemExit(f"{n}: SONAME {e['soname']} differs")
            libs[n] = {"soname": n, "source_link": f"{BIN_DIR}/{n}", "source_file": f"{BIN_DIR}/{real.name}",
                       "dest": f"{BIN_DIR}/{n}", "size": real.stat().st_size, "sha256": sha(real),
                       "version": re.sub(r"^.*\.so\.", "", real.name), **{k: e[k] for k in ("needed", "runpath", "rpath")}}
            queue += e["needed"]
        else:
            system[n] = system_lib(n)
    commit = subprocess.run(["git", "-C", str(REPO / "tools/llama.cpp"), "rev-parse", "HEAD"], capture_output=True,
                            text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", str(REPO / "tools/llama.cpp"), "status", "--porcelain"], capture_output=True,
                           text=True).stdout.strip()
    return {"schema": SCHEMA, "created": time.strftime("%Y-%m-%d"),
            "provenance": {"source_tree": "tools/llama.cpp", "commit": commit, "worktree_clean": not dirty,
                           "note": "build artefacts are untracked; this manifest is their freeze"},
            "binary": {"source_file": BINARY, "dest": BINARY, "size": b.stat().st_size, "sha256": sha(b), **be},
            "project_libraries": sorted(libs.values(), key=lambda x: x["soname"]),
            "system_libraries": sorted(system.values(), key=lambda x: x["name"]),
            "loader": {"rule": "glibc: DT_RPATH (only without DT_RUNPATH), LD_LIBRARY_PATH, DT_RUNPATH, ld.so.cache, "
                               "default directories",
                       "runpath_absolute_into_repository": sorted({x["runpath"] for x in [be, *libs.values()] if x["runpath"]})}}


def check(m: dict) -> list[str]:
    errs = []
    if m.get("schema") != SCHEMA:
        return ["unknown manifest schema"]
    for e in [m["binary"], *m["project_libraries"]]:
        p = REPO / e["source_file"]
        if not p.is_file() or p.is_symlink():
            errs.append(f"{e['source_file']}: missing")
            continue
        if sha(p) != e["sha256"] or p.stat().st_size != e["size"]:
            errs.append(f"{e['source_file']}: hash or size differs")
        cur = elf(p)
        for k in ("needed", "runpath", "rpath") + (("soname",) if "soname" in e and e is not m["binary"] else ()):
            if cur.get(k) != e.get(k):
                errs.append(f"{e['source_file']}: ELF {k} differs")
    if len(m["project_libraries"]) != 6:
        errs.append(f"expected 6 project libraries, manifest has {len(m['project_libraries'])}")
    return errs


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    if len(a) == 2 and a[0] == "build":
        out = Path(a[1])
        if out.exists():
            print(f"{out} exists: not overwritten", file=sys.stderr)
            return 1
        m = build()
        if len(m["project_libraries"]) != 6:
            print(f"found {len(m['project_libraries'])} project libraries, not 6: not written", file=sys.stderr)
            return 1
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "x") as f:
            f.write(json.dumps(m, indent=1) + "\n")
        print(out)
        return 0
    if len(a) == 2 and a[0] == "check":
        errs = check(json.loads(Path(a[1]).read_text()))
        for e in errs:
            print("DRIFT:", e, file=sys.stderr)
        return 1 if errs else 0
    print(__doc__.split("\n\n")[1], file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
