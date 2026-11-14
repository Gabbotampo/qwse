"""Build the fixed NLL / KL-divergence corpora (set "nll-v1") from files already on this machine.

Deterministic: sorted source lists, fixed character budgets, no randomness. Every corpus is written to
benchmarks/corpora/nll-v1/<name>.txt and described in manifest.json (sources + sha256). Once built and
used for the baseline, the set is frozen: never rebuild it in place, create nll-v2 instead.

Corpora (each sized to give >= 8 chunks of 1024 tokens with the Qwen3 tokenizer):
  code_python  code_c  code_cpp  code_rust  code_java  code_ts  code_bash   -- source code
  docs_en      docs_it                                                   -- man pages (groff -> text)
  ui_en ui_it ui_zh ui_ja ui_ko                                          -- PARALLEL gettext strings
"""

from __future__ import annotations

import gettext
import gzip
import hashlib
import json
import subprocess
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "nll-v1"
HOME = Path.home()
CARGO = next((HOME / ".cargo/registry/src").glob("index.crates.io-*"))

# character budgets (~2.6 chars/token for code, 4.7 en, 3.9 it, 1.4 zh/ja/ko) with ~25 % margin
BUDGET = {"code": 46_000, "docs_en": 48_000, "docs_it": 40_000, "ui_en": 46_000}
MAX_FILE = 4_000  # take at most this many chars from one file, so each corpus mixes many sources


def take(files, budget: int, reader=lambda p: p.read_text(errors="replace")):
    parts, used, total = [], [], 0
    for f in files:
        try:
            text = reader(f)
        except (OSError, UnicodeDecodeError, subprocess.CalledProcessError):
            continue
        text = text.strip()[:MAX_FILE]
        if len(text) < 1500:
            continue
        parts.append(text)
        used.append(str(f))
        total += len(text)
        if total >= budget:
            break
    return "\n\n".join(parts)[:budget], used


def man_text(path: Path, utf8: bool = False) -> str:
    raw = gzip.open(path).read() if path.suffix == ".gz" else path.read_bytes()
    args = ["groff", "-man", "-Tutf8", "-P", "-cbou"] + (["-k"] if utf8 else [])
    out = subprocess.run(args, input=raw, capture_output=True, check=True, env={"MANWIDTH": "80", "PATH": "/usr/bin"}).stdout
    return out.decode("utf-8", errors="replace")


def man_text_v2(path: Path) -> str:
    """Fixed decoder (2026-11-08): detect the page encoding ourselves and hand groff UTF-8 explicitly.
    man_text(..., utf8=True) relies on preconv's guess and double-decodes UTF-8 pages / mis-reads EUC-JP:
    nll-v1 docs_it contains such mojibake ("Ã¨" for "è"). nll-v1 stays frozen; new corpora use this."""
    raw = gzip.open(path).read() if path.suffix == ".gz" else path.read_bytes()
    for enc in ("utf-8", "euc-jp", "euc-kr", "gb18030", "latin-1"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    args = ["groff", "-man", "-Tutf8", "-P", "-cbou", "-K", "utf-8"]
    out = subprocess.run(args, input=text.encode("utf-8"), capture_output=True, check=True,
                         env={"MANWIDTH": "80", "PATH": "/usr/bin"}).stdout
    return out.decode("utf-8", errors="replace")


def zip_reader(zf: zipfile.ZipFile):
    return lambda name: zf.read(name).decode("utf-8", errors="replace")


def gettext_parallel(budget: int):
    langs = {"it": "it", "zh": "zh_CN", "ja": "ja", "ko": "ko"}
    base = Path("/usr/share/locale")
    domains = sorted(p.name for p in (base / "it" / "LC_MESSAGES").glob("*.mo"))
    texts = {k: [] for k in ["en", *langs]}
    used, total = [], 0
    for dom in domains:
        cats = {}
        for k, loc in langs.items():
            f = base / loc / "LC_MESSAGES" / dom
            if not f.exists():
                break
            try:
                cats[k] = gettext.GNUTranslations(open(f, "rb"))._catalog
            except Exception:  # noqa: BLE001 - malformed catalog, skip domain
                break
        else:
            keys = sorted(k for k in cats["it"] if isinstance(k, str) and k and len(k) > 12
                          and all(isinstance(cats[l].get(k), str) and cats[l].get(k) for l in langs))
            if len(keys) < 20:
                continue
            for k in keys[:150]:  # cap per domain to mix many programs
                texts["en"].append(k)
                for l in langs:
                    texts[l].append(cats[l][k])
                total += len(k) + 1
            used.append(dom)
            if total >= budget:
                break
    return {k: "\n".join(v) for k, v in texts.items()}, used


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    corpora: dict[str, tuple[str, list[str]]] = {}
    py = sorted(Path("/usr/lib/python3.14").glob("*.py"))
    corpora["code_python"] = take([p for p in py if not p.name.startswith("_")], BUDGET["code"])
    corpora["code_c"] = take(sorted(CARGO.glob("ring-*/crypto/**/*.c")) + sorted(CARGO.glob("*/**/*.c")), BUDGET["code"])
    corpora["code_cpp"] = take(sorted(p for p in Path("/usr/include/c++/16/bits").glob("*.h") if p.is_file()), BUDGET["code"])
    corpora["code_rust"] = take(sorted(CARGO.glob("*/src/*.rs")), BUDGET["code"])
    zf = zipfile.ZipFile(sorted((HOME / ".gradle/jdks").glob("*/lib/src.zip"))[0])
    java = sorted(n for n in zf.namelist() if n.startswith("java.base/java/util/") and n.endswith(".java"))
    corpora["code_java"] = take(java, BUDGET["code"], zip_reader(zf))
    ts = sorted(p for p in (HOME / ".npm-global/lib/node_modules").rglob("*.ts")
                if not p.name.endswith(".d.ts") and "node_modules/node_modules" not in str(p) and "/test" not in str(p))
    corpora["code_ts"] = take(ts, BUDGET["code"])
    sh = []
    for p in sorted(Path("/usr/bin").iterdir()):
        try:
            if p.is_file() and not p.is_symlink() and p.stat().st_size < 200_000 and p.open("rb").read(32).startswith((b"#!/bin/sh", b"#!/bin/bash", b"#!/usr/bin/bash", b"#!/usr/bin/env bash")):
                sh.append(p)
        except OSError:
            continue
    corpora["code_bash"] = take(sh, BUDGET["code"])
    corpora["docs_en"] = take(sorted(Path("/usr/share/man/man1").glob("*.1*")), BUDGET["docs_en"], man_text)
    corpora["docs_it"] = take(sorted(Path("/usr/share/man/it/man1").glob("*.1*")), BUDGET["docs_it"], lambda p: man_text(p, True))
    ui, domains = gettext_parallel(BUDGET["ui_en"])
    for lang, text in ui.items():
        corpora[f"ui_{lang}"] = (text, [f"/usr/share/locale/*/LC_MESSAGES/{d}" for d in domains])
    manifest = {"set": "nll-v1", "corpora": {}}
    for name, (text, used) in corpora.items():
        f = OUT / f"{name}.txt"
        f.write_text(text)
        manifest["corpora"][name] = {"chars": len(text), "sha256": hashlib.sha256(text.encode()).hexdigest(),
                                     "n_sources": len(used), "sources": used}
        print(f"{name:12s} {len(text):7d} chars from {len(used):3d} sources")
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    main()
