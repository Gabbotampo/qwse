"""Assemble the local release package of one final model (nothing is uploaded; the owner confirms each upload).

  python scripts/build_release.py --name qwen3.6-QWSE-E18-logicsswe-35b-a3b \
      --gguf $QWSE_DATA/phase5/e18/model.gguf --jns ~/.local/share/janas/models/qwen3.6-QWSE-E18-35b-a3b.jns \
      --card docs/phase5/E18_MODEL_CARD.md --build-json $QWSE_DATA/phase5/e18/model.gguf.build.json \
      --out $QWSE_DATA/release

Writes <out>/<name>/: README.md (the card), MANIFEST.json (files with size and sha256, build record, builder sha256,
git revision of this repository), SHA256SUMS, and the model files as hard links when on the same file system, else
copies. Refuses a card that still holds a placeholder ("[...-CHECK]", "PENDING").
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()


def place(src: Path, dst: Path) -> None:
    if dst.exists():
        dst.unlink()
    try:
        os.link(src.resolve(), dst)
    except OSError:
        shutil.copy2(src.resolve(), dst)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--gguf", type=Path)
    ap.add_argument("--jns", type=Path)
    ap.add_argument("--mtp", type=Path, help="optional Janas prediction block shipped beside the model")
    ap.add_argument("--card", type=Path, required=True)
    ap.add_argument("--build-json", type=Path, action="append", default=[])
    ap.add_argument("--builder", type=Path, action="append", default=[])
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    card = a.card.read_text()
    if re.search(r"\[[A-Z0-9-]*CHECK\]|PENDING", card):
        raise SystemExit(f"{a.card} still holds a placeholder")
    d = a.out / a.name
    d.mkdir(parents=True, exist_ok=True)
    files = {}
    for src, suffix in ((a.gguf, ".Q4_K_M.gguf"), (a.jns, ".jns"), (a.mtp, ".mtp.jns")):
        if src is None:
            continue
        dst = d / f"{a.name}{suffix}"
        place(src, dst)
        files[dst.name] = {"bytes": dst.stat().st_size, "sha256": sha256(dst)}
        print(dst.name, files[dst.name]["sha256"], flush=True)
    (d / "README.md").write_text(card)
    rev = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    man = {"name": a.name, "files": files, "repository_revision": rev or None,
           "builders": {str(b): sha256(b) for b in a.builder},
           "build_records": [json.loads(b.read_text()) for b in a.build_json]}
    (d / "MANIFEST.json").write_text(json.dumps(man, indent=1, ensure_ascii=False))
    (d / "SHA256SUMS").write_text("".join(f"{v['sha256']}  {k}\n" for k, v in files.items()))
    print(f"package ready: {d}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
