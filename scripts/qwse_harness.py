#!/usr/bin/env python3
"""Private copies of the frozen benchmark harnesses (Phase 4, 2026-11-20; docs/phase4/PHASE4_PRIVATE_HARNESS_*.md).

The frozen harnesses compute their project root from their own location (Path(__file__).resolve().parents[2]) and
always write under <root>/results/<tag>/. Run from a byte-identical PRIVATE copy, their root is that copy, so raw
results never touch the repository. No harness file is changed; nothing is linked to the repository.

  ~/.local/state/qwse/harness/                                   0700
  ├── snapshots/<snapshot-id>/          read-only after verification
  │   ├── source/<repo-relative files>  frozen harness files + inputs, and vendor/ (third-party packages)
  │   └── manifest.sha256               sha256, size, mode, set, authority per file
  └── runs/<date>_<run-id>/workspace/   one fresh copy per run (code read-only; results/ logs/ tmp/ cache/ 0700)

  qwse_harness.py inventory                     what would be copied, with each file's authority (no copy)
  qwse_harness.py snapshot                      create (or verify, if it exists) the snapshot; prints its path
  qwse_harness.py verify SNAPSHOT_DIR           re-verify a snapshot
  qwse_harness.py workspace SNAPSHOT_DIR RUN_ID new workspace for one run; prints its path
  qwse_harness.py check WORKSPACE               isolation checks (paths, links, inodes, imports); JSON report
  qwse_harness.py env WORKSPACE                 the controlled environment, one NAME=VALUE per line (NUL-separated)

Every check failure raises HarnessError and is reported with exit 1; nothing ever falls back to the repository.
"""
from __future__ import annotations

import base64
import csv
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import qwse_private  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
SITE = REPO / ".venv" / "lib" / f"python{sys.version_info.major}.{sys.version_info.minor}" / "site-packages"
PYTHON = "/usr/bin/python3"          # the interpreter the repository venv itself points to (.venv/bin/python3)
EXPORT_DEST = Path.home() / "Progetti" / "qwse-public"
NATIVE_MANIFEST = "phase4/specs/reason_dev_native_deps.json"   # frozen by FROZEN_reason-dev-native-v1.sha256
GGUF_PY = "tools/llama.cpp-p3/gguf-py"
REASON_MODEL = "models/candidates/huihui-qwen3.6-35b-a3b-abliterated/Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf"

# --------------------------------------------------------------- what each harness needs (from the code, read-only)
SETS = {
    "bench_quality": {           # HumanEval DEV, thinking screen, zh-dev, code-hard, ctx32k-dev-v2 task part
        "entry": "benchmarks/harness/bench_quality.py",
        "files": ["benchmarks/harness/bench_quality.py", "benchmarks/harness/common.py",
                  "benchmarks/tasks/humaneval_dev.py", "benchmarks/tasks/humaneval_common.py",
                  "benchmarks/tasks/humaneval_dev_screen_ids.txt", "benchmarks/external/HumanEval.jsonl.gz",
                  "benchmarks/tasks/code_hard.py", "benchmarks/tasks/code_hard_gen.py",
                  "benchmarks/tasks/zh_dev.py", "scripts/run_zh_dev.sh",
                  "benchmarks/tasks/ctx32k_dev_v2.py", "benchmarks/tasks/ctx32k_dev.py"],
        "imports": {"benchmarks/harness": ["common"],
                    "benchmarks/tasks": ["humaneval_common"]},
        "third_party": ["psutil", "requests"],
    },
    "bench_refusal": {
        "entry": "benchmarks/harness/bench_refusal.py",
        "files": ["benchmarks/harness/bench_refusal.py", "benchmarks/harness/common.py",
                  "benchmarks/tasks/refusal_dev.py", "benchmarks/external/xstest/xstest_prompts.csv",
                  "benchmarks/external/xstest/SOURCE.json"],
        "imports": {"benchmarks/harness": ["common"]},
        "third_party": ["psutil", "requests"],
    },
    "agent_dev24": {
        "entry": "benchmarks/agent/harness_dev24.py",
        "files": ["benchmarks/agent/harness_dev24.py", "benchmarks/agent/harness.py",
                  "benchmarks/agent/agent_dev24_manifest.py", "benchmarks/agent/tasks_dev24.py",
                  "benchmarks/agent/tasks_dev.py", "benchmarks/agent/tasks_dev24_new.py",
                  "benchmarks/agent/tasks_js_c.py", "benchmarks/agent/tasks_py_a.py", "benchmarks/agent/tasks_py_b.py",
                  "benchmarks/harness/bench_quality.py", "benchmarks/harness/common.py"],
        # harness.py inserts HERE.parent/"harness" and then HERE (benchmarks/agent ends up first)
        "imports": {"benchmarks/agent+benchmarks/harness": ["harness", "agent_dev24_manifest", "tasks_dev24", "tasks_dev",
                                                            "tasks_dev24_new", "tasks_js_c", "tasks_py_a", "tasks_py_b",
                                                            "bench_quality", "common"]},
        "third_party": ["psutil", "requests"],
    },
}
_GGUF_FILES = [f"{GGUF_PY}/gguf/{n}" for n in ("__init__.py", "constants.py", "gguf.py", "gguf_reader.py",
               "gguf_writer.py", "lazy.py", "metadata.py", "py.typed", "quants.py", "tensor_mapping.py", "utility.py", "vocab.py")]
SETS["reason_dev"] = {
    "entry": "benchmarks/harness/run_reason_dev.py",
    "files": ["benchmarks/harness/run_reason_dev.py", "benchmarks/harness/common.py", "benchmarks/harness/reason_metrics.py",
              "benchmarks/tasks/reason_dev.py", "benchmarks/tasks/reason_dev_manifest.py", *_GGUF_FILES],
    "native": True,               # + llama-tokenize and its six libraries from NATIVE_MANIFEST (dest = SONAME names)
    "imports": {"benchmarks/harness": ["common", "reason_metrics"], GGUF_PY: ["gguf"]},
    "third_party": ["psutil", "requests", "numpy", "yaml"],
}
# per suite: the exact files of its workspace (its harness + only its own inputs) and its import plan; a workspace
# never contains another suite's data
_BQ = ["benchmarks/harness/bench_quality.py", "benchmarks/harness/common.py"]
_HE = ["benchmarks/tasks/humaneval_dev.py", "benchmarks/tasks/humaneval_common.py", "benchmarks/external/HumanEval.jsonl.gz"]
_BQ_IMP = {"benchmarks/harness": ["common"]}
_TP = ["psutil", "requests"]
SUITES = {
    "he_dev": {"broker": True, "set": "bench_quality", "entry": "benchmarks/harness/bench_quality.py", "files": _BQ + _HE,
               "imports": {**_BQ_IMP, "benchmarks/tasks": ["humaneval_common"]}, "third_party": _TP},
    "screen": {"broker": True, "set": "bench_quality", "entry": "benchmarks/harness/bench_quality.py",
               "files": _BQ + _HE + ["benchmarks/tasks/humaneval_dev_screen_ids.txt"],
               "imports": {**_BQ_IMP, "benchmarks/tasks": ["humaneval_common"]}, "third_party": _TP},
    "code_hard": {"broker": True, "set": "bench_quality", "entry": "benchmarks/harness/bench_quality.py",
                  "files": _BQ + ["benchmarks/tasks/code_hard.py", "benchmarks/tasks/code_hard_gen.py"],
                  "imports": dict(_BQ_IMP), "third_party": _TP},
    "ctx32k_tasks": {"broker": True, "set": "bench_quality", "entry": "benchmarks/harness/bench_quality.py",
                     "files": _BQ + ["benchmarks/tasks/ctx32k_dev_v2.py", "benchmarks/tasks/ctx32k_dev.py"],
                     "imports": dict(_BQ_IMP), "third_party": _TP},
    "zh_dev": {"broker": True, "set": "bench_quality", "entry": "scripts/run_zh_dev.sh",
               "files": _BQ + ["benchmarks/tasks/zh_dev.py", "scripts/run_zh_dev.sh"],
               "imports": dict(_BQ_IMP), "third_party": _TP},
    "refusal": {"set": "bench_refusal", "entry": "benchmarks/harness/bench_refusal.py",
                "files": list(SETS["bench_refusal"]["files"]), "imports": dict(SETS["bench_refusal"]["imports"]),
                "third_party": _TP},
    "reason_dev": {"set": "reason_dev", "entry": "benchmarks/harness/run_reason_dev.py",
                   "files": None,                     # filled below: the reason_dev set + the native files
                   "imports": dict(SETS["reason_dev"]["imports"]), "third_party": list(SETS["reason_dev"]["third_party"]),
                   "locate_only": ["numpy", "yaml"],  # located, never imported, by the isolation probe
                   "raw": "reason_dev.json", "model_mount": REASON_MODEL, "lib_dir": "tools/llama.cpp/build/bin"},
    "agent_dev24": {"broker": True, "set": "agent_dev24", "entry": "benchmarks/agent/harness_dev24.py",
                    "files": list(SETS["agent_dev24"]["files"]), "imports": dict(SETS["agent_dev24"]["imports"]),
                    "third_party": _TP},
}


def native_dests() -> list[str]:
    m = json.loads((REPO / NATIVE_MANIFEST).read_text())
    return [m["binary"]["dest"]] + [x["dest"] for x in m["project_libraries"]]


SUITES["reason_dev"]["files"] = list(SETS["reason_dev"]["files"]) + native_dests()
# harness parts that CANNOT be isolated without weights, repository tools or sealed held-out data (not copied)
BLOCKED = {
    "reason_dev": "benchmarks/harness/reason_metrics.py reads ROOT/models/...Q4_K_M.gguf (weights) and runs "
                  "ROOT/tools/llama.cpp/build/bin/llama-tokenize; benchmarks/tasks/reason_dev.py uses ROOT/benchmarks/"
                  "sealed (held-out); its output is reason_dev.json, for which no public schema exists",
    "ctx32k_token_check": "scripts/run_ctx32k_dev_v2.sh's token check runs tools/llama.cpp/build/bin/llama-tokenize on "
                          "models/...Q4_K_M.gguf (weights) by relative path; only the bench_quality task part is isolated",
}
EXCLUDED_ALWAYS = ("benchmarks/sealed/", "benchmarks/tasks/code_hard_heldout.py", "results/", "models/", "checkpoints/",
                   ".git", "logs/")
VENDOR = ["psutil", "requests", "urllib3", "idna", "charset_normalizer", "certifi", "numpy", "yaml"]
VENDOR_DEPS = {"psutil": ["psutil"], "requests": ["requests", "urllib3", "idna", "charset_normalizer", "certifi"],
               "numpy": ["numpy"], "yaml": ["yaml"]}       # third-party name -> vendored packages it needs
AUTHORITY_FILES = sorted(REPO.glob("FROZEN_*.sha256")) + [REPO / "benchmarks/agent/FROZEN_agent-v1.sha256",
                                                          REPO / "results/rr1_q36_35b/regression_inputs.sha256"]
WRITE_DIRS = ("results", "logs", "tmp", "cache")


class HarnessError(Exception):
    pass


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def root() -> Path:
    qwse_private.ensure_root()                       # creates and verifies ~/.local/state/qwse (0700)
    r = qwse_private.home() / ".local" / "state" / "qwse" / "harness"
    old = os.umask(0o077)
    try:
        for d in (r, r / "snapshots", r / "runs"):
            if d.is_symlink():
                raise HarnessError(f"{d} is a symbolic link")
            d.mkdir(mode=0o700, exist_ok=True)
            qwse_private.check_dir(d)
    except qwse_private.RecordError as e:
        raise HarnessError(str(e)) from None
    finally:
        os.umask(old)
    return r


# --------------------------------------------------------------- inventory and authority
def frozen_index() -> dict[str, list[tuple[str, str]]]:
    idx: dict[str, list[tuple[str, str]]] = {}
    for f in AUTHORITY_FILES:
        if not f.exists():
            continue
        for line in f.read_text().splitlines():
            parts = line.split(None, 1)
            if line.startswith("#") or len(parts) != 2 or len(parts[0]) != 64:
                continue
            idx.setdefault(parts[1].strip(), []).append((f.name, parts[0]))
    return idx


def git_committed(rel: str) -> str | None:
    if not (EXPORT_DEST / ".git").exists():
        return None
    r = subprocess.run(["git", "-C", str(EXPORT_DEST), "show", f"HEAD:{rel}"], capture_output=True)
    return hashlib.sha256(r.stdout).hexdigest() if r.returncode == 0 else None


def authority(rel: str, h: str, idx) -> str:
    """Where the current content is authorised: a FROZEN list or the rr1 input record (exact hash), else the published
    commit (identical blob). A file with a recorded hash that differs is refused, never copied."""
    recs = idx.get(rel, [])
    bad = [n for n, x in recs if x != h]
    good = [n for n, x in recs if x == h]
    if bad and not good:
        raise HarnessError(f"{rel}: differs from {', '.join(bad)}: not copied")
    if good:
        return ",".join(sorted(set(good)))
    if rel.startswith(GGUF_PY + "/"):           # tracked in the clean llama.cpp-p3 checkout
        sub = rel[len("tools/llama.cpp-p3/"):]
        g = REPO / "tools/llama.cpp-p3"
        dirty = subprocess.run(["git", "-C", str(g), "status", "--porcelain", "--", sub], capture_output=True, text=True).stdout
        blob = subprocess.run(["git", "-C", str(g), "show", f"HEAD:{sub}"], capture_output=True)
        if not dirty and blob.returncode == 0 and hashlib.sha256(blob.stdout).hexdigest() == h:
            head = subprocess.run(["git", "-C", str(g), "rev-parse", "--short=12", "HEAD"], capture_output=True, text=True).stdout.strip()
            return f"git:llama.cpp-p3@{head}"
    if git_committed(rel) == h:
        return "published-commit"
    raise HarnessError(f"{rel}: no frozen hash and not identical to the published commit: not copied")


def record_hashes(dist_info: Path) -> dict[str, tuple[str, int]]:
    out = {}
    with open(dist_info / "RECORD", newline="") as f:
        for row in csv.reader(f):
            if len(row) >= 3 and row[1].startswith("sha256="):
                d = base64.urlsafe_b64decode(row[1][7:] + "=" * (-len(row[1][7:]) % 4)).hex()
                out[row[0]] = (d, int(row[2]) if row[2] else -1)
    return out


def vendor_files() -> list[tuple[str, Path, str]]:
    """(snapshot-relative path, source, authority) for the third-party packages: for each package, the one installed
    distribution whose RECORD lists <package>/__init__.py; every file that RECORD lists inside site-packages (package
    and any top-level helper module, not metadata or caches) is checked against RECORD (unmodified since install)."""
    if not SITE.is_dir():
        raise HarnessError(f"{SITE} missing")
    out, done = [], set()
    dists = {d: record_hashes(d) for d in SITE.glob("*.dist-info") if (d / "RECORD").is_file()}
    for pkg in VENDOR:
        owners = [d for d, rec in dists.items() if f"{pkg}/__init__.py" in rec]
        if len(owners) != 1:
            raise HarnessError(f"{pkg}: cannot identify its single installed distribution")
        d, rec = owners[0], dists[owners[0]]
        if d in done:
            continue
        done.add(d)
        for rel, (h, size) in sorted(rec.items()):
            if rel.startswith("..") or ".dist-info/" in rel or "__pycache__" in rel or rel.endswith(".pyc"):
                continue
            p = SITE / rel
            if p.is_symlink() or not p.is_file():
                raise HarnessError(f"{rel}: listed in {d.name}/RECORD but missing or linked")
            if sha(p) != h:
                raise HarnessError(f"{rel}: differs from {d.name}/RECORD: not copied")
            out.append((f"vendor/{rel}", p, f"pip-RECORD:{d.name}", pkg))
        extra = [q for q in (SITE / pkg).rglob("*") if q.is_file() and "__pycache__" not in q.parts
                 and q.relative_to(SITE).as_posix() not in rec]
        if extra:
            raise HarnessError(f"{pkg}: files not in RECORD, e.g. {extra[0].relative_to(SITE)}: not copied")
    return out


def native_files(idx) -> list[dict]:
    """llama-tokenize and its six libraries, copied under the names the loader looks for (SONAMEs); each source file
    must match the frozen manifest and FROZEN_reason-dev-native-v1.sha256."""
    mp = REPO / NATIVE_MANIFEST
    if authority(NATIVE_MANIFEST, sha(mp), idx) != "FROZEN_reason-dev-native-v1.sha256":
        raise HarnessError("native manifest is not the frozen one")
    m = json.loads(mp.read_text())
    out = []
    for e, ex in [(m["binary"], True)] + [(x, False) for x in m["project_libraries"]]:
        src = REPO / e["source_file"]
        if src.is_symlink() or not src.is_file():
            raise HarnessError(f"{e['source_file']}: missing or a symlink")
        h = sha(src)
        if h != e["sha256"] or src.stat().st_size != e["size"]:
            raise HarnessError(f"{e['source_file']}: differs from the native manifest: not copied")
        auth = authority(e["source_file"], h, idx)
        out.append({"path": e["dest"], "sha256": h, "size": e["size"], "exec": ex, "sets": ["reason_dev"],
                    "authority": auth, "src": src})
    return out


def inventory() -> list[dict]:
    idx, items = frozen_index(), {}
    for name, s in SETS.items():
        for rel in s["files"]:
            if rel.startswith(EXCLUDED_ALWAYS):
                raise HarnessError(f"{rel}: excluded category")
            src = REPO / rel
            if src.is_symlink() or not src.is_file():
                raise HarnessError(f"{rel}: missing or not a regular file")
            h = sha(src)
            it = items.setdefault(rel, {"path": rel, "sha256": h, "size": src.stat().st_size,
                                        "exec": bool(src.stat().st_mode & 0o111), "sets": [],
                                        "authority": authority(rel, h, idx), "src": src})
            it["sets"].append(name)
    for rel, src, auth, pkg in vendor_files():
        items[rel] = {"path": rel, "sha256": sha(src), "size": src.stat().st_size,
                      "exec": bool(src.stat().st_mode & 0o111), "sets": [f"vendor-{pkg}"], "authority": auth, "src": src}
    for it in native_files(idx):
        items[it["path"]] = it
    return [items[k] for k in sorted(items)]


def manifest_text(items: list[dict]) -> str:
    lines = ["# qwse private harness snapshot manifest v1: sha256 size mode sets authority path"]
    for it in items:
        lines.append(f"{it['sha256']} {it['size']} {'0500' if it['exec'] else '0400'} {'+'.join(sorted(it['sets']))} "
                     f"{it['authority']} {it['path']}")
    return "\n".join(lines) + "\n"


def parse_manifest(text: str) -> list[dict]:
    out = []
    for line in text.splitlines():
        if line.startswith("#") or not line.strip():
            continue
        h, size, mode, sets, auth, rel = line.split(" ", 5)
        out.append({"sha256": h, "size": int(size), "mode": int(mode, 8), "sets": sets, "authority": auth, "path": rel})
    return out


# --------------------------------------------------------------- copying and verification
def copy_tree(items, dest: Path, from_manifest: dict[str, Path] | None = None) -> None:
    """Byte copies (new inodes, never links), verified against the manifest; code files read-only."""
    old = os.umask(0o077)
    try:
        for it in items:
            rel = it["path"]
            if rel.startswith("/") or ".." in Path(rel).parts:
                raise HarnessError(f"unsafe path in manifest: {rel}")
            src = from_manifest[rel] if from_manifest else it["src"]
            dst = dest / rel
            dst.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            with open(src, "rb") as fi, open(dst, "xb") as fo:       # exclusive: never overwrite
                shutil.copyfileobj(fi, fo, 1 << 20)
            os.chmod(dst, 0o500 if it.get("exec") or it.get("mode") == 0o500 else 0o400)
    finally:
        os.umask(old)


def verify_tree(tree: Path, items: list[dict], extra_ok: tuple[str, ...] = ()) -> None:
    """Exact file set, hashes, sizes, modes; no symlinks, no hard links."""
    want = {it["path"]: it for it in items}
    seen = set()
    for dp, dns, fns in os.walk(tree):
        d = Path(dp)
        rel_d = d.relative_to(tree).as_posix()
        if rel_d != "." and rel_d.split("/")[0] in extra_ok:
            dns[:] = []
            continue
        for n in dns + fns:
            p = d / n
            st = os.lstat(p)
            if stat.S_ISLNK(st.st_mode):
                raise HarnessError(f"symbolic link: {p.relative_to(tree)}")
        for n in fns:
            p = d / n
            rel = p.relative_to(tree).as_posix()
            st = os.lstat(p)
            if rel not in want:
                raise HarnessError(f"unexpected file: {rel}")
            if st.st_nlink != 1:
                raise HarnessError(f"hard link: {rel}")
            it = want[rel]
            if st.st_size != it["size"] or sha(p) != it["sha256"]:
                raise HarnessError(f"modified file: {rel}")
            if stat.S_IMODE(st.st_mode) != it.get("mode", 0o500 if it.get("exec") else 0o400):
                raise HarnessError(f"unexpected permissions on {rel}: {oct(stat.S_IMODE(st.st_mode))}")
            seen.add(rel)
    missing = set(want) - seen
    if missing:
        raise HarnessError(f"missing files: {sorted(missing)[:5]}")


def freeze_dirs(tree: Path) -> None:
    for dp, dns, _ in os.walk(tree, topdown=False):
        os.chmod(dp, 0o500)


def import_plan(suites: dict = SUITES) -> dict:
    """Snapshot import plan v2: per suite, its files, local imports and third-party packages."""
    return {"version": 2, "third_party_all": VENDOR,
            "suites": {k: {"files": sorted(v["files"]), "imports": v["imports"], "third_party": sorted(v["third_party"]),
                           **({"locate_only": sorted(v["locate_only"])} if v.get("locate_only") else {}),
                           **({"mount_points": [v["model_mount"]]} if v.get("model_mount") else {})}
                       for k, v in suites.items()}}


def suite_plan(plan: dict, suite: str | None) -> tuple[dict, set[str] | None]:
    """(workspace import plan, the set of project files of the workspace or None = all) for one suite."""
    if plan.get("version") != 2:                      # plan v1 (single plan, whole snapshot)
        if suite is not None:
            raise HarnessError("this snapshot has no per-suite plan")
        return plan, None
    if suite not in plan["suites"]:
        raise HarnessError(f"suite {suite!r} is not in this snapshot")
    s = plan["suites"][suite]
    return ({"suite": suite, "local": s["imports"], "third_party": s["third_party"],
             "locate_only": s.get("locate_only", []), "mount_points": s.get("mount_points", []),
             "third_party_all": plan["third_party_all"]}, set(s["files"]))


def snapshot_id(manifest: str, plan_json: str) -> str:
    return "rr1h-" + hashlib.sha256((manifest + plan_json).encode()).hexdigest()[:16]


def snapshot(items: list[dict] | None = None, plan: dict | None = None) -> Path:
    """Create the snapshot of `items` (default: the frozen-harness inventory) with its import plan (default: from
    SETS), or verify it if it exists."""
    items = inventory() if items is None else items
    text = manifest_text(items)
    plan_json = json.dumps(import_plan() if plan is None else plan, sort_keys=True, indent=1) + "\n"
    sid = snapshot_id(text, plan_json)
    snaps = root() / "snapshots"
    d = snaps / sid
    if d.exists():                                    # an existing snapshot is verified, never rewritten
        verify_snapshot(d)
        if (d / "manifest.sha256").read_text() != text or (d / "imports.json").read_text() != plan_json:
            raise HarnessError(f"{d}: manifest or import plan differs from the current inventory")
        return d
    tmp = snaps / f".{sid}.partial-{os.getpid()}"
    try:
        os.mkdir(tmp, 0o700)
        copy_tree(items, tmp / "source")
        qwse_private.write_record(tmp, "manifest.sha256", text.encode())
        qwse_private.write_record(tmp, "imports.json", plan_json.encode())
        os.chmod(tmp / "manifest.sha256", 0o400)
        os.chmod(tmp / "imports.json", 0o400)
        verify_tree(tmp / "source", parse_manifest(text))
        for it in items:                                  # independent inodes from the originals
            if os.stat(tmp / "source" / it["path"]).st_ino == os.stat(it["src"]).st_ino:
                raise HarnessError(f"{it['path']}: shares an inode with the original")
        freeze_dirs(tmp / "source")
        os.chmod(tmp, 0o500)
        os.rename(tmp, d)                                  # appears complete or not at all
    except BaseException:
        if tmp.exists():
            for dp, dns, fns in os.walk(tmp):
                os.chmod(dp, 0o700)
            shutil.rmtree(tmp, ignore_errors=True)
        raise
    return d


def verify_snapshot(d: Path) -> list[dict]:
    d = Path(d)
    if d.is_symlink() or not (d / "manifest.sha256").is_file() or not (d / "imports.json").is_file():
        raise HarnessError(f"{d}: not a snapshot")
    if stat.S_IMODE(os.lstat(d).st_mode) & 0o277:
        raise HarnessError(f"{d}: snapshot is writable or not private")
    items = parse_manifest((d / "manifest.sha256").read_text())
    if d.name != snapshot_id((d / "manifest.sha256").read_text(), (d / "imports.json").read_text()):
        raise HarnessError(f"{d}: name does not match its manifest and import plan")
    verify_tree(d / "source", items)
    for dp, _, _ in os.walk(d / "source"):
        if stat.S_IMODE(os.lstat(dp).st_mode) & 0o222:
            raise HarnessError(f"{dp}: writable directory in a snapshot")
    return items


def workspace(snap: Path, run_id: str, suite: str | None = None) -> Path:
    """A fresh workspace for one run of `suite`: its harness, only its own inputs, and the vendored packages."""
    items = verify_snapshot(snap)
    plan, files = suite_plan(json.loads((Path(snap) / "imports.json").read_text()), suite)
    if files is not None:
        have = {it["path"] for it in items}
        if not files <= have:
            raise HarnessError(f"suite {suite} needs files missing from the snapshot: {sorted(files - have)[:3]}")
        need = {f"vendor-{p}" for tp in plan["third_party"] for p in VENDOR_DEPS.get(tp, [tp])}
        items = [it for it in items if it["path"] in files or (it["path"].startswith("vendor/") and plan["third_party"]
                                                                and (it["sets"] in need or it["sets"] == "vendor"))]
    if not qwse_private.RUN_ID_RE.match(run_id):
        raise HarnessError(f"invalid run id {run_id!r}")
    runs = root() / "runs"
    rd = runs / f"{time.strftime('%Y-%m-%d')}_{run_id}"
    old = os.umask(0o077)
    try:
        os.mkdir(rd, 0o700)                               # exclusive: a run id is never reused
    except FileExistsError:
        raise HarnessError(f"{rd} exists: run id already used today") from None
    finally:
        os.umask(old)
    ws = rd / "workspace"
    os.mkdir(ws, 0o700)
    copy_tree(items, ws, {it["path"]: Path(snap) / "source" / it["path"] for it in items})
    for w in WRITE_DIRS:
        os.mkdir(ws / w, 0o700)
    for mp in plan.get("mount_points", []):           # empty read-only placeholder for a future read-only bind
        if Path(mp).is_absolute() or ".." in Path(mp).parts:
            raise HarnessError(f"unsafe mount point {mp}")
        (ws / mp).parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        with open(ws / mp, "x"):
            pass
        os.chmod(ws / mp, 0o400)
    for dp, dns, _ in os.walk(ws, topdown=False):         # code directories read-only; write dirs stay 0700
        if Path(dp).relative_to(ws).parts[:1] and Path(dp).relative_to(ws).parts[0] in WRITE_DIRS:
            continue
        if Path(dp) != ws:
            os.chmod(dp, 0o500)
    sub = "".join(f"{it['sha256']} {it['size']} {it['mode']:04o} {it['sets']} {it['authority']} {it['path']}\n" for it in items)
    qwse_private.write_record(rd, "workspace.manifest.sha256", ("# workspace subset of the snapshot manifest\n" + sub).encode())
    qwse_private.write_record(rd, "workspace.imports.json", (json.dumps(plan, sort_keys=True, indent=1) + "\n").encode())
    qwse_private.write_record(rd, "workspace.snapshot", f"{Path(snap).name}\n".encode())
    check(ws)
    return ws


# --------------------------------------------------------------- isolation checks
def _inside(p: Path, base: Path) -> bool:
    try:
        b = base.resolve()
    except OSError:
        return False
    r = Path(os.path.realpath(p))
    return r == b or b in r.parents


def check(ws: Path) -> dict:
    ws = Path(ws)
    rep = {"workspace": str(ws), "checks": {}}
    real = Path(os.path.realpath(ws))
    if _inside(real, REPO) or _inside(real, EXPORT_DEST):
        raise HarnessError("workspace is inside the repository or the export destination")
    runs = root() / "runs"
    if real.parent.parent != runs.resolve() or ws.name != "workspace":
        raise HarnessError("not a workspace under the private runs directory")
    qwse_private.check_dir(ws)
    snap_manifest = ws.parent / "workspace.manifest.sha256"
    items = parse_manifest(snap_manifest.read_text())
    wplan = json.loads((ws.parent / "workspace.imports.json").read_text())
    empty = hashlib.sha256(b"").hexdigest()
    mounts = [{"path": mp, "sha256": empty, "size": 0, "mode": 0o400, "sets": "mount", "authority": "placeholder"}
              for mp in wplan.get("mount_points", [])]
    verify_tree(ws, items + mounts, extra_ok=WRITE_DIRS)
    rep["checks"]["files"] = len(items)
    for it in items:                                       # inodes independent of the repository originals
        src = REPO / it["path"] if not it["path"].startswith("vendor/") else SITE / it["path"][7:]
        if src.exists() and os.stat(src).st_ino == os.stat(ws / it["path"]).st_ino:
            raise HarnessError(f"{it['path']}: shares an inode with the original")
    for w in WRITE_DIRS:
        d = ws / w
        if d.is_symlink() or not d.is_dir() or stat.S_IMODE(os.lstat(d).st_mode) != 0o700:
            raise HarnessError(f"{w}/: missing, linked or not 0700")
        for dp, dns, fns in os.walk(d):                    # nothing in a write directory may lead elsewhere
            for n in dns + fns:
                p = Path(dp) / n
                if p.is_symlink():
                    raise HarnessError(f"symbolic link inside {w}/: {p.relative_to(ws)}")
                if not _inside(p, d):
                    raise HarnessError(f"path escapes {w}/: {p.relative_to(ws)}")
    # the harness's own root computations, evaluated on the copies exactly as the code does it
    known = {   # file -> how its code derives the project root (verified on the copy; only files present)
        "benchmarks/harness/common.py": lambda p: p.resolve().parents[2],
        "benchmarks/harness/bench_quality.py": lambda p: p.resolve().parents[2],
        "benchmarks/tasks/refusal_dev.py": lambda p: p.resolve().parents[2],
        "benchmarks/tasks/humaneval_common.py": lambda p: p.resolve().parents[1].parent,
        "benchmarks/agent/harness.py": lambda p: p.resolve().parent.parent.parent,
        "benchmarks/harness/fixture_harness.py": lambda p: p.resolve().parents[2],
        "benchmarks/harness/run_reason_dev.py": lambda p: p.resolve().parents[2],
        "benchmarks/harness/reason_metrics.py": lambda p: p.resolve().parents[2],
        "benchmarks/tasks/reason_dev.py": lambda p: p.resolve().parents[2],
    }
    roots = {k: f(ws / k) for k, f in known.items() if (ws / k).is_file()}
    for what, r in roots.items():
        if r != real:
            raise HarnessError(f"{what} resolves to {r}, not the workspace")
        if _inside(r / "results", REPO):
            raise HarnessError(f"{what}: results would reach the repository")
    rep["checks"]["roots"] = {k: "workspace" for k in roots}
    rep["checks"]["imports"] = check_imports(ws)
    return rep


PROBE = r"""
import importlib, importlib.util, json, os, sys
ws, repo, plan = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
res, bad = {}, []
def where(origin):
    if origin is None: return "builtin"
    o = os.path.realpath(origin)
    if o == repo or o.startswith(repo + os.sep): return "REPOSITORY"
    if o.startswith(ws + os.sep): return "workspace"
    if o.startswith(os.path.realpath(sys.base_prefix) + os.sep): return "stdlib"
    return "other:" + o
base = list(sys.path)
for d, names in plan["local"].items():
    sys.path[:] = [os.path.join(ws, x) for x in d.split("+")] + base   # what the harness's sys.path.insert calls do
    for n in names:
        s = importlib.util.find_spec(n)
        w = where(s.origin) if s else "MISSING"
        res[f"{d}:{n}"] = w
        if w != "workspace": bad.append(f"{n} -> {w}")
sys.path[:] = base
for n in plan["third_party"]:                                    # executed: package code only, never a harness
    if n in plan.get("locate_only", []):                         # located only: its code is never executed here
        s = importlib.util.find_spec(n)
        res[n] = where(s.origin) if s else "MISSING"
        if res[n] != "workspace": bad.append(f"{n} -> {res[n]}")
        continue
    try:
        m = importlib.import_module(n)
    except ImportError:
        res[n] = "MISSING"; bad.append(f"{n} -> MISSING"); continue
    res[n] = where(getattr(m, "__file__", None))
    if res[n] != "workspace": bad.append(f"{n} -> {res[n]}")
for k, m in list(sys.modules.items()):
    f = getattr(m, "__file__", None)
    if f:
        w = where(f)
        if w == "REPOSITORY" or w.startswith("other:"): bad.append(f"{k} -> {w}")
        if k.split(".")[0] in plan["third_party_all"] and w != "workspace": bad.append(f"{k} -> {w}")
print(json.dumps({"resolved": res, "bad": sorted(set(bad)), "sys_path": [where(p) if p else "cwd" for p in base]}))
"""


def check_imports(ws: Path) -> dict:
    plan = json.loads((ws.parent / "workspace.imports.json").read_text())   # the snapshot's own plan
    env = controlled_env(ws)
    r = subprocess.run([PYTHON, "-S", "-s", "-c", PROBE, str(Path(os.path.realpath(ws))), str(REPO.resolve()),
                        json.dumps(plan)], cwd=ws, env=env, capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise HarnessError(f"import probe failed: {r.stderr.strip().splitlines()[-1] if r.stderr.strip() else r.returncode}")
    out = json.loads(r.stdout)
    if out["bad"]:
        raise HarnessError(f"imports not isolated: {out['bad']}")
    return out


def controlled_env(ws: Path, base: dict | None = None) -> dict:
    """Inherited environment with every entry pointing into the repository removed, and the private settings."""
    base = dict(os.environ if base is None else base)
    for k in ("PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP", "PYTHONUSERBASE", "PYTHONSAFEPATH", "VIRTUAL_ENV",
              "QWSE_ROOT", "LD_LIBRARY_PATH", "LD_PRELOAD", "_"):
        base.pop(k, None)
    repo = str(REPO.resolve())
    base["PATH"] = ":".join(p for p in base.get("PATH", "/usr/bin:/bin").split(":")
                            if p and not (os.path.realpath(p) == repo or os.path.realpath(p).startswith(repo + os.sep)))
    for k, v in list(base.items()):
        if repo in v and k not in ("PWD", "OLDPWD"):
            raise HarnessError(f"environment variable {k} points into the repository")
    base.pop("PWD", None)
    base.pop("OLDPWD", None)
    w = str(Path(os.path.realpath(ws)))
    base.update({"PYTHONPATH": f"{w}/vendor", "PYTHONNOUSERSITE": "1", "PYTHONDONTWRITEBYTECODE": "1",
                 "PYTHONPYCACHEPREFIX": f"{w}/cache/pycache", "TMPDIR": f"{w}/tmp", "TMP": f"{w}/tmp",
                 "TEMP": f"{w}/tmp", "QWSE_WORKSPACE": w})
    if not base.get("XDG_CACHE_HOME", "").startswith(qwse_private.home().as_posix() + "/QWSE_phase4_state/"):
        base["XDG_CACHE_HOME"] = f"{w}/cache"
    return base


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    try:
        if a == ["inventory"]:
            items = inventory()
            print(json.dumps({"sets": {k: v["files"] for k, v in SETS.items()}, "blocked": BLOCKED,
                              "files": [{k: v for k, v in it.items() if k != "src"} for it in items]}, indent=1))
        elif a == ["snapshot"]:
            print(snapshot())
        elif len(a) == 2 and a[0] == "verify":
            print(f"{len(verify_snapshot(Path(a[1])))} files verified")
        elif len(a) == 3 and a[0] == "workspace":
            print(workspace(Path(a[1]), a[2]))
        elif len(a) == 2 and a[0] == "check":
            print(json.dumps(check(Path(a[1])), indent=1))
        elif len(a) == 2 and a[0] == "env":
            sys.stdout.write("".join(f"{k}={v}\0" for k, v in sorted(controlled_env(Path(a[1])).items())))
        else:
            print(__doc__.split("\n\n")[2], file=sys.stderr)
            return 2
    except (HarnessError, qwse_private.RecordError, OSError) as e:
        print(f"harness error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
