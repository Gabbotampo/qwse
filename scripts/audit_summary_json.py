#!/usr/bin/env python3
"""Read-only privacy audit of every benchmark summary.json in the repository (Phase 4, 2026-11-20;
docs/phase4/PHASE4_SUMMARY_JSON_PRIVACY_AUDIT.md).

Prints NO field values: for each file it reports relative path, size, sha256, benchmark (task_set or directory),
raw schema id (from the exact key structure), presence in the public Git repository and in the export copy, and
privacy FLAGS (classes of content found, e.g. "abs_path", "home_path", "username", "hostname"), plus the union of
key paths with their value types. Never modifies anything.

  audit_summary_json.py [--tsv OUT] [--fields OUT]
"""
from __future__ import annotations

import getpass
import hashlib
import json
import re
import socket
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PUBLIC = Path.home() / "Progetti" / "qwse-public"
USER, HOST = getpass.getuser(), socket.gethostname()
IP = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
MAC = re.compile(r"\b[0-9a-f]{2}(?::[0-9a-f]{2}){5}\b", re.I)
TOKEN = re.compile(r"(hf_[A-Za-z0-9]{30,}|gh[pousr]_[A-Za-z0-9]{30,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})")
ABS = re.compile(r"(^|[\s\"'=:])/(home|root|run|tmp|mnt|media|var|usr|opt|etc|nix|sys|proc)/")


def flags_of(text: str) -> set[str]:
    f = set()
    if ABS.search(text):
        f.add("abs_path")
    if "/home/" in text:
        f.add("home_path")
    if re.search(rf"\b{re.escape(USER)}\b", text):
        f.add("username")
    if HOST and re.search(rf"\b{re.escape(HOST)}\b", text):
        f.add("hostname")
    if IP.search(text):
        f.add("ip_like")
    if MAC.search(text):
        f.add("mac_like")
    if TOKEN.search(text):
        f.add("token_like")
    return f


def walk(o, path="", out=None):
    """key path -> set of value types; lists of objects are summarised as path[]"""
    out = out if out is not None else defaultdict(set)
    if isinstance(o, dict):
        out[path or "$"].add("object")
        for k, v in o.items():
            walk(v, f"{path}.{k}" if path else k, out)
    elif isinstance(o, list):
        out[path].add("array")
        for v in o:
            walk(v, f"{path}[]", out)
    else:
        out[path].add(type(o).__name__)
    return out


def schema_id(d: dict) -> str:
    top = ",".join(sorted(d))
    item_keys = ""
    for k in ("tasks", "results", "records", "items"):
        if isinstance(d.get(k), list) and d[k] and isinstance(d[k][0], dict):
            item_keys = f"{k}:" + ",".join(sorted(set().union(*(set(x) for x in d[k] if isinstance(x, dict)))))
            break
    return hashlib.sha256(f"{top}|{item_keys}".encode()).hexdigest()[:10]


def main() -> int:
    a = sys.argv[1:]
    tsv = Path(a[a.index("--tsv") + 1]) if "--tsv" in a else None
    fields_out = Path(a[a.index("--fields") + 1]) if "--fields" in a else None
    tracked = set()
    if (PUBLIC / ".git").exists():
        tracked = set(subprocess.run(["git", "-C", str(PUBLIC), "ls-files"], capture_output=True, text=True).stdout.split())
    files = sorted(p for p in (REPO / "results").rglob("summary.json") if p.is_file())
    files += sorted(p for p in REPO.rglob("summary.json") if p.is_file() and "results" not in p.relative_to(REPO).parts[:1]
                    and not any(x in p.parts for x in ("node_modules", ".git", "tools")))
    rows, schemas, fields = [], defaultdict(list), defaultdict(lambda: defaultdict(set))
    for p in files:
        rel = p.relative_to(REPO).as_posix()
        raw = p.read_bytes()
        try:
            d = json.loads(raw)
            sid = schema_id(d) if isinstance(d, dict) else "not-an-object"
            bench = str(d.get("task_set") or d.get("benchmark") or "") if isinstance(d, dict) else ""
        except ValueError:
            d, sid, bench = None, "unparsable", ""
        if not re.fullmatch(r"[\w.:-]{0,80}", bench):
            bench = "(unusual task_set value)"
        bench = bench or rel.split("/")[1]
        fl = sorted(flags_of(raw.decode(errors="replace")))
        rows.append([rel, str(len(raw)), hashlib.sha256(raw).hexdigest(), bench, sid,
                     "yes" if rel in tracked else "no", "yes" if (PUBLIC / rel).exists() else "no", ",".join(fl) or "-"])
        schemas[sid].append(rel)
        if isinstance(d, dict):
            for k, ts in walk(d).items():
                fields[sid][k] |= ts
                # per-key privacy flags (classes only, never values)
            for k, v in _leaves(d):
                fl_k = flags_of(json.dumps(v) if not isinstance(v, str) else v)
                if fl_k:
                    fields[sid][k] |= {f"FLAG:{x}" for x in fl_k}
    hdr = ["path", "bytes", "sha256", "benchmark", "raw_schema", "in_public_git", "in_export_copy", "privacy_flags"]
    if tsv:
        tsv.write_text("\t".join(hdr) + "\n" + "\n".join("\t".join(r) for r in rows) + "\n")
    if fields_out:
        lines = []
        for sid, ks in sorted(fields.items()):
            lines.append(f"## schema {sid}  ({len(schemas[sid])} files, e.g. {schemas[sid][0]})")
            for k in sorted(ks):
                lines.append(f"{k}\t{','.join(sorted(ks[k]))}")
        fields_out.write_text("\n".join(lines) + "\n")
    print(f"{len(rows)} summary.json files, {len(schemas)} raw schemas")
    agg = defaultdict(int)
    for r in rows:
        for x in (r[7].split(",") if r[7] != "-" else []):
            agg[x] += 1
    print("files per flag:", dict(agg))
    print("in public git:", sum(r[5] == "yes" for r in rows), " in export copy:", sum(r[6] == "yes" for r in rows))
    return 0


def _leaves(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from _leaves(v, f"{path}.{k}" if path else k)
    elif isinstance(o, list):
        for v in o:
            yield from _leaves(v, f"{path}[]")
    else:
        yield path, o


if __name__ == "__main__":
    sys.exit(main())
