"""Phase 4 plan freeze: hash every plan file, check that the published repository holds exactly them, committed and
pushed, and that the llama.cpp fork is clean at its recorded commit. Prints FROZEN only when every check passes.

  python scripts/phase4_freeze.py            # writes FROZEN_phase4-plan.sha256, runs the export first
  python scripts/phase4_freeze.py --check    # verify an existing freeze file without writing
  python scripts/phase4_freeze.py --dev      # hash the DEV suites into FROZEN_phase4-dev.sha256 (checklist part B)
  python scripts/phase4_freeze.py --dev --check
The local project directory has no git history of its own; the git record is the published export
(~/Progetti/qwse-public, GitHub Gabbotampo/qwse). Local-only files (corpus texts, claude.md) are covered by hashes.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUB = Path.home() / "Progetti/qwse-public"
FORK = ROOT / "tools/llama.cpp-p3"
FREEZE = ROOT / "FROZEN_phase4-plan.sha256"
PLAN_GLOBS = ["docs/phase4/*.md", "phase4/README.md", "phase4/qwse_p4/*.py", "phase4/tests/*.py", "phase4/corpora/*.py",
              "phase4/corpora/calib-v1/*.json", "phase4/corpora/calib-v1/*.txt", "analysis/composite_score.py",
              "scripts/run_p3_composite.sh", "scripts/export_public.py", "benchmarks/agent/FROZEN_agent-v1.sha256",
              "PROJECT_SPEC.md"]
DEV = ROOT / "FROZEN_phase4-dev.sha256"
DEV_FILES = ["benchmarks/agent/tasks_dev.py", "benchmarks/agent/harness_dev.py", "benchmarks/tasks/zh_dev.py",
             "benchmarks/tasks/ctx32k_dev.py", "benchmarks/tasks/refusal_dev.py", "benchmarks/harness/bench_refusal.py",
             "benchmarks/external/xstest/xstest_prompts.csv", "benchmarks/external/xstest/SOURCE.json",
             "scripts/run_zh_dev.sh", "scripts/run_ctx32k_dev.sh", "phase4/corpora/check_dev_disjoint.py",
             "phase4/corpora/build_calib_tools.py", "phase4/corpora/calib-v1/tools.txt",
             "phase4/corpora/calib-v1/repo_multifile.txt"]
LOCAL_ONLY = ("phase4/corpora/calib-v1/", "PROJECT_SPEC.md", "benchmarks/external/xstest/")   # not published (mixed licences / Italian)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def git(d: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(d), *a], capture_output=True, text=True, check=True).stdout.strip()


def plan_files() -> list[Path]:
    return sorted({Path(f) for g in PLAN_GLOBS for f in glob.glob(str(ROOT / g))})


def checks(lines: dict[str, str]) -> list[str]:
    bad = []
    for rel, h in lines.items():
        if rel.startswith(("git:", "fork:")):
            continue
        p = ROOT / rel
        if not p.is_file() or sha(p) != h:
            bad.append(f"changed since freeze: {rel}")
        pub = PUB / rel
        if not rel.startswith(LOCAL_ONLY) and rel.startswith(("phase4/", "docs/phase4/")):
            text = p.read_text()
            if str(Path.home()) not in text and "user" not in text:   # files the export does not scrub
                if not pub.is_file() or pub.read_text() != text:
                    bad.append(f"published copy differs or missing: {rel}")
    if git(PUB, "status", "--porcelain"):
        bad.append("published repository has uncommitted changes")
    head = git(PUB, "rev-parse", "HEAD")
    remote = git(PUB, "ls-remote", "origin", "refs/heads/main").split()[0]
    if head != remote:
        bad.append(f"published HEAD {head[:9]} not pushed (remote {remote[:9]})")
    fh = lines.get("git:published_head")
    if fh and subprocess.run(["git", "-C", str(PUB), "merge-base", "--is-ancestor", fh, head]).returncode != 0:
        bad.append("the freeze commit is not an ancestor of the published HEAD (history rewritten)")
    # later commits are allowed (paper, results); the plan files themselves are compared by hash above
    if git(FORK, "status", "--porcelain", "--untracked-files=no"):
        bad.append("llama.cpp fork has uncommitted changes")
    if lines.get("fork:head") and lines["fork:head"] != git(FORK, "rev-parse", "HEAD"):
        bad.append("llama.cpp fork HEAD moved since the freeze")
    return bad


def dev(check: bool) -> int:
    """DEV suites: hashes only (the published repository is covered by the plan freeze). Not final while the
    model-generated calibration corpora are missing; the header says so."""
    sys.path.insert(0, str(ROOT / "benchmarks/tasks"))
    import refusal_dev
    if check:
        lines = dict(l.split("  ", 1)[::-1] for l in DEV.read_text().splitlines() if l and not l.startswith("#"))
        bad = [rel for rel, h in lines.items() if not rel.startswith("xstest:") and
               (not (ROOT / rel).is_file() or sha(ROOT / rel) != h)]
        refusal_dev.frozen_selection()
    else:
        body = "\n".join(f"{sha(ROOT / rel)}  {rel}" for rel in DEV_FILES)
        DEV.write_text("# Phase 4 DEV suites (checklist part B): sha256  path. NOT FINAL: reasoning / reasoning_zh /\n"
                       "# code_zh_comments calibration corpora pending (need the GPU and the owner's authorisation).\n"
                       f"{body}\n{refusal_dev.SELECTION_SHA256}  xstest:selection {','.join(refusal_dev.SELECTED_IDS)}\n")
        bad = []
    print(f"{len(DEV_FILES)} DEV files", "OK" if not bad else f"CHANGED: {bad}")
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dev", action="store_true")
    a = ap.parse_args()
    if a.dev:
        return dev(a.check)
    if a.check:
        lines = dict(l.split("  ", 1)[::-1] for l in FREEZE.read_text().splitlines() if l and not l.startswith("#"))
        bad = checks(lines)
    else:
        subprocess.run([sys.executable, str(ROOT / "scripts/export_public.py")], check=True, capture_output=True)
        lines = {str(p.relative_to(ROOT)): sha(p) for p in plan_files()}
        body = "\n".join(f"{h}  {rel}" for rel, h in lines.items())
        FREEZE.write_text("# Phase 4 plan freeze: sha256  path (relative to the project root)\n" + body + "\n")
        subprocess.run([sys.executable, str(ROOT / "scripts/export_public.py")], check=True, capture_output=True)
        subprocess.run(["cp", str(FREEZE), str(PUB / FREEZE.name)], check=True)
        msg = "Phase 4 plan freeze candidate: FROZEN_phase4-plan.sha256\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
        subprocess.run(["git", "-C", str(PUB), "add", "-A"], check=True)
        if git(PUB, "status", "--porcelain"):
            subprocess.run(["git", "-C", str(PUB), "-c", "user.name=Gabbotampo", "-c",
                            "user.email=173694085+Gabbotampo@users.noreply.github.com", "commit", "-q", "-m", msg], check=True)
        subprocess.run(["git", "-C", str(PUB), "push", "-q"], check=True)
        head = git(PUB, "rev-parse", "HEAD")
        fork = git(FORK, "rev-parse", "HEAD")
        with open(FREEZE, "a") as fh:
            fh.write(f"{head}  git:published_head\n{fork}  fork:head\n")
        lines["git:published_head"], lines["fork:head"] = head, fork
        bad = checks(lines)
    print(f"{len([k for k in lines if not k.startswith(('git:', 'fork:'))])} files hashed")
    if bad:
        print("NOT FROZEN:")
        for b in bad:
            print("  -", b)
        return 1
    print("FROZEN: every plan file hashed, published repository clean and pushed, fork clean at", lines["fork:head"][:9])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
