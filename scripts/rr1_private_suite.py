#!/usr/bin/env python3
"""One benchmark suite, end to end, from a PRIVATE copy of the frozen harnesses (Phase 4, 2026-11-20;
docs/phase4/PHASE4_PRIVATE_HARNESS_ARCHITECTURE.md / _OPERATIONS.md).

  rr1_private_suite.py SUITE RUN_ID TAG [--measure] -- HARNESS_ARGS...

 1 suite -> harness (SUITES; blocked suites are refused)      9 the scope runs the copied harness in the bwrap sandbox,
 2 snapshot verified (created from the frozen inventory once)    (writes only to the workspace), umask 077
 3 new workspace for this run (exclusive)                       10 exit code checked
 4 files independent (hashes, inodes, no links)                  11 raw summaries found in workspace/results/<TAG>/
 5 input / output paths checked (harness roots = workspace)      12 rr1_benchmark_summary.py sanitises all of them
 6 controlled environment (nothing pointing into the repo)       13 public files validated, then written in one rename
 7 private record directory (qwse_private newrun)                14 private pipeline record (hashes, checks, exits)
 8 thermal guard: rr1_guarded_scope.sh (mandatory)               15 repository and workspace re-checked for stray writes

Exit codes (a run is publishable only with 0):
  0 published   2 usage   20 snapshot/copy invalid   21 workspace or private directory unsafe   22 guard refused
  23 harness command failed   24 guard intervened / run not clean (75)   25 run records incomplete (74)
  26 raw results missing   27 sanitisation refused   28 public output invalid or exists   29 isolation check failed
  30 suite blocked (cannot be isolated)
The harness runs inside scripts/qwse_sandbox.py's bubblewrap sandbox (2026-11-21), a child of the guarded scope:
repository and private state hidden and read-only, only the workspace writable. Stray writes are thereby prevented;
the after-run checks stay as a second line.
Test mode (QWSE_THERMAL_TEST_SENSOR set): unit qwse-tgtest-<run>; QWSE_PRIVATE_SUITE_SNAPSHOT may name a synthetic
snapshot under this HOME's harness root (with the `fixture` suite or the real suite names), QWSE_PRIVATE_SUITE_PUBLIC_ROOT
a public root outside the repository, QWSE_PRIVATE_SUITE_TEST_HIDE extra hidden directories. Real runs accept none.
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import qwse_harness as qh          # noqa: E402
import qwse_private                # noqa: E402
import qwse_sandbox as qs          # noqa: E402
import rr1_benchmark_summary as bs  # noqa: E402

REPO = qh.REPO
PY = qh.PYTHON
NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,80}$")
SUITES = {k: (v["set"], v["entry"], "zh" if v["entry"].endswith("run_zh_dev.sh") else "py")
          for k, v in qh.SUITES.items()}   # suite -> (harness set, entry relative to the workspace, kind)
BLOCKED = {"reason_dev": qh.BLOCKED["reason_dev"], "ctx32k_dev_v2": qh.BLOCKED["ctx32k_token_check"]}
E = {"ok": 0, "usage": 2, "copy": 20, "workspace": 21, "guard": 22, "exec": 23, "intervened": 24, "records": 25,
     "raw": 26, "sanitise": 27, "public": 28, "isolation": 29, "blocked": 30}


class Fail(Exception):
    def __init__(self, kind, msg):
        super().__init__(msg)
        self.kind = kind


def sha(p: Path) -> str:
    return qh.sha(p)


def check_args(args: list[str], ws: Path) -> list[str]:
    """Harness arguments: no --tag (the wrapper sets it); the --model value may be an absolute path to an existing
    model file outside the workspace (read-only input); any other path-like value must be relative and resolve
    inside the workspace."""
    out, i = [], 0
    while i < len(args):
        a = args[i]
        if a == "--tag" or a.startswith("--tag="):
            raise Fail("usage", "--tag is set by the wrapper")
        if a == "--model":
            m = Path(args[i + 1])
            if not (m.is_absolute() and m.is_file() and m.suffix in (".jns", ".gguf")) or qh._inside(m, ws):
                raise Fail("usage", "--model must be an absolute path to an existing .jns/.gguf file")
            out += [a, str(m)]
            i += 2
            continue
        if "/" in a or a.startswith(".."):
            p = Path(a)
            if p.is_absolute() or ".." in p.parts or not qh._inside(ws / p, ws):
                raise Fail("usage", f"argument {a!r} is not a path inside the workspace")
        out.append(a)
        i += 1
    return out


def repo_snapshot(since: float) -> list[str]:
    """Repository files created or modified at or after `since` (the run's start)."""
    hits = []
    for dp, dns, fns in os.walk(REPO):
        if ".git" in dns:
            dns.remove(".git")
        for n in fns:
            p = os.path.join(dp, n)
            try:
                st = os.lstat(p)
            except OSError:
                continue
            if max(st.st_mtime, st.st_ctime) >= since:
                rel = os.path.relpath(p, REPO)
                # bytecode caches of the repository's own tools (thermal guard, wrapper) are not run output
                if "/__pycache__/" in f"/{rel}" and rel.endswith(".pyc"):
                    continue
                hits.append(rel)
    return hits


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    if "--" not in a or len(a[:a.index("--")]) not in (3, 4):
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return E["usage"]
    head, hargs = a[:a.index("--")], a[a.index("--") + 1:]
    suite, run_id, tag = head[:3]
    measure = head[3:] == ["--measure"]
    if head[3:] not in ([], ["--measure"]) or not NAME.match(run_id) or not NAME.match(tag) or ".." in tag:
        print("invalid suite arguments", file=sys.stderr)
        return E["usage"]
    test = bool(os.environ.get("QWSE_THERMAL_TEST_SENSOR"))
    rec = {"suite": suite, "run_id": run_id, "tag": tag, "test_mode": test, "started": time.strftime("%F %T"),
           "steps": {}, "exit": None}
    rd = None

    def finish(code_kind: str, msg: str | None = None) -> int:
        rec["exit"], rec["result"], rec["message"] = E[code_kind], code_kind, msg
        rec["ended"] = time.strftime("%F %T")
        if rd:
            try:
                qwse_private.write_record(rd, f"{run_id}.pipeline.json", (json.dumps(rec, indent=1) + "\n").encode())
            except qwse_private.RecordError as e:
                print(f"private pipeline record not written: {e}", file=sys.stderr)
                if code_kind == "ok":
                    code_kind = "records"
                    rec["exit"] = E["records"]
        print(f"[{rec['ended']}] private suite {suite} {run_id}: {code_kind}" + (f" ({msg})" if msg else ""),
              file=sys.stderr)
        return E[code_kind]

    try:
        if suite in BLOCKED:
            raise Fail("blocked", BLOCKED[suite])
        if suite == "fixture" and test:
            entry, kind = "benchmarks/harness/fixture_harness.py", "py"
        elif suite in SUITES:
            _, entry, kind = SUITES[suite]
        else:
            raise Fail("usage", f"unknown suite {suite!r}")
        # 2 snapshot
        try:
            if os.environ.get("QWSE_PRIVATE_SUITE_SNAPSHOT"):
                if not test:
                    raise Fail("copy", "QWSE_PRIVATE_SUITE_SNAPSHOT is accepted in test mode only")
                snap = Path(os.environ["QWSE_PRIVATE_SUITE_SNAPSHOT"])
                if snap.parent != qh.root() / "snapshots":
                    raise Fail("copy", "test snapshot must be under this HOME's harness snapshots")
                qh.verify_snapshot(snap)
            else:
                snap = qh.snapshot()
        except (qh.HarnessError, qwse_private.RecordError) as e:
            raise Fail("copy", str(e)) from None
        rec["steps"]["snapshot"] = {"path": snap.name, "manifest_sha256": sha(snap / "manifest.sha256")}
        # 3-5 workspace and isolation
        try:
            plan = json.loads((snap / "imports.json").read_text())
            ws = qh.workspace(snap, run_id, suite if plan.get("version") == 2 else None)
            rec["steps"]["isolation_before"] = qh.check(ws)["checks"]
            if not (ws / entry).is_file():
                raise Fail("copy", f"{entry} is not in the snapshot")
        except (qh.HarnessError, qwse_private.RecordError, OSError) as e:
            raise Fail("workspace", str(e)) from None
        # 7 private record directory
        try:
            rd = qwse_private.new_run_dir(run_id)
        except qwse_private.RecordError as e:
            raise Fail("workspace", str(e)) from None
        if kind == "zh":                                   # run_zh_dev.sh takes the model as its only positional argument
            if len(hargs) != 1:
                raise Fail("usage", "zh_dev takes exactly the model path")
            hargs = check_args(["--model", hargs[0]], ws)[1:]
        else:
            hargs = check_args(hargs, ws)
        # 6 controlled environment and the command
        try:
            env = qh.controlled_env(ws)
        except qh.HarnessError as e:
            raise Fail("workspace", str(e)) from None
        if kind == "zh":
            shim = ws / "cache" / "bin"
            shim.mkdir(mode=0o700)
            for n in ("python", "python3"):
                (shim / n).write_text(f"#!/bin/sh\nexec {PY} -S -s \"$@\"\n")
                os.chmod(shim / n, 0o700)
            env["PATH"] = f"{shim}:{env['PATH']}"
            models = [x for x in hargs if x.endswith((".jns", ".gguf"))]
            if len(hargs) != 1 or not models:
                raise Fail("usage", "zh_dev takes exactly the model path")
            cmd = ["/bin/bash", entry, hargs[0], tag]
        else:
            cmd = [PY, "-S", "-s", entry, *hargs, "--tag", tag]

        # preventive sandbox: the harness can write only to its workspace (and the run's Janas seed copy)
        model = next((hargs[i + 1] for i, x in enumerate(hargs[:-1]) if x == "--model"), None) or \
            next((x for x in hargs if x.endswith((".jns", ".gguf"))), None)
        seed = env.get("XDG_CACHE_HOME", "")
        rw_extra = [seed] if seed.startswith(str(qwse_private.home() / "QWSE_phase4_state") + "/") and \
            Path(seed).is_dir() else []
        hide = [h for h in os.environ.get("QWSE_PRIVATE_SUITE_TEST_HIDE", "").split(":") if h] if test else []
        try:
            bw = qs.bwrap_args(ws, repo=REPO, state_root=qh.root().parent, snapshot=snap,
                               ro_dirs=[str(Path(model).parent)] if model else [], rw_extra=rw_extra, hide=hide)
        except qs.SandboxError as e:
            raise Fail("workspace", f"sandbox: {e}") from None
        env = qs.sandbox_env(env)
        envv = [f"{k}={v}" for k, v in sorted(env.items())]
        payload = [*bw, "env", "-i", *envv, "/bin/bash", "-c", 'umask 077; exec "$@"', "_", *cmd]
        rec["steps"]["sandbox"] = {"tool": "bwrap", "writable": ["workspace"] + (["janas seed copy"] if rw_extra else []),
                                   "hidden": ["repository", "private state", "user runtime dir"] + (["test extra"] if hide else []),
                                   "read_only_dirs": 1 if model else 0}
        rec["steps"]["command"] = {"entry": entry, "kind": kind, "measure": measure, "n_args": len(hargs),
                                   "env_names": sorted(env)}
        if measure:     # the measurement stays OUTSIDE the sandbox (it writes the private records); same scope
            payload = ["env", f"QWSE_MEASURE_OUT={rd}", "QWSE_MEASURE_PROC_INTERVAL=2.0", PY,
                       str(REPO / "scripts" / "t0a_measure.py"), run_id, "--", *payload]
        # 8-10 thermal guard and the run
        unit = f"qwse-tgtest-{run_id}" if test else f"qwse-rr1-{run_id}"
        start = time.time() - 1.0
        g = subprocess.run(["bash", str(REPO / "scripts" / "rr1_guarded_scope.sh"), run_id, unit, str(rd),
                            "-p", "MemoryMax=11G", "--", *payload], cwd=ws)
        rec["steps"]["run"] = {"wrapper_exit": g.returncode, "unit": unit}
        # 15 (first part) isolation after the run: code untouched, write dirs clean, nothing in the repository
        try:
            rec["steps"]["isolation_after"] = qh.check(ws)["checks"]["files"]
        except qh.HarnessError as e:
            raise Fail("isolation", f"workspace changed outside its write directories: {e}") from None
        stray = [p for p in repo_snapshot(start)]
        if stray:
            rec["steps"]["repository_writes"] = stray[:20]
            raise Fail("isolation", f"{len(stray)} repository file(s) written during the run")
        outside = [str(p.relative_to(ws.parent)) for p in ws.parent.iterdir()
                   if p.name not in ("workspace", "workspace.manifest.sha256", "workspace.imports.json",
                                     "workspace.snapshot")]
        if outside:
            raise Fail("isolation", f"files written next to the workspace: {outside[:5]}")
        # the wrapper's exit code alone is ambiguous (a harness may itself exit 3, 74 or 75): decide from its records
        if not (rd / f"{run_id}.scope_exit").exists():
            raise Fail("guard", f"thermal guard refused the run (wrapper exit {g.returncode}, scope never started)")
        try:
            w = json.loads((rd / f"{run_id}.wrapper.json").read_text())
        except (OSError, ValueError):
            raise Fail("records", "wrapper record missing or unreadable") from None
        rec["steps"]["run"]["wrapper_record"] = {k: w.get(k) for k in ("command_rc", "guard_status", "records_ok",
                                                                        "stop_outcome", "wrapper_exit")}
        if w.get("intervention") or w.get("scope_active_after") or w.get("guard_active_after") \
                or w.get("cgroup_after") in ("nonempty", "unknown") or w.get("guard_exit_code") not in (0,):
            raise Fail("intervened", "thermal guard intervened or the run did not end cleanly")
        if not w.get("records_ok"):
            raise Fail("records", "run records incomplete")
        if w.get("command_rc") != 0 or g.returncode != 0:
            raise Fail("exec", f"harness command exited {w.get('command_rc')}")
        # 11 raw summaries of this run
        base = ws / "results" / tag
        raws = sorted(base.glob("*/summary.json")) if base.is_dir() else []
        if not raws:
            raise Fail("raw", f"no raw summary under workspace/results/{tag}/")
        found = []
        for p in raws:
            st = os.lstat(p)
            if p.is_symlink() or not qh._inside(p, ws / "results") or st.st_uid != os.getuid() or st.st_mtime < start:
                raise Fail("raw", f"{p.relative_to(ws)} does not belong to this run")
            found.append({"path": str(p.relative_to(ws)), "sha256": sha(p), "size": st.st_size})
        rec["steps"]["raw"] = found
        # 12-13 sanitise everything first, then publish all in one rename
        outs = []
        for item in found:
            raw = (ws / item["path"]).read_bytes()
            if hashlib.sha256(raw).hexdigest() != item["sha256"]:
                raise Fail("raw", f"{item['path']} changed after discovery")
            try:
                pub, excluded = bs.sanitize(raw)
            except bs.UnknownSchema as e:
                raise Fail("sanitise", f"{item['path']}: unknown raw schema: {e}") from None
            except bs.Malformed as e:
                raise Fail("sanitise", f"{item['path']}: malformed: {e}") from None
            text = (json.dumps(pub, indent=1) + "\n").encode()
            bs.validate_public(json.loads(text), bs.Ctx())
            outs.append((item, text, excluded))
        pub_root = bs.PUBLIC_ROOT
        if os.environ.get("QWSE_PRIVATE_SUITE_PUBLIC_ROOT"):          # test mode only, never inside the repository
            if not test or qh._inside(Path(os.environ["QWSE_PRIVATE_SUITE_PUBLIC_ROOT"]), REPO):
                raise Fail("public", "QWSE_PRIVATE_SUITE_PUBLIC_ROOT is a test-mode option outside the repository")
            pub_root = Path(os.environ["QWSE_PRIVATE_SUITE_PUBLIC_ROOT"])
        dest = pub_root / tag / run_id
        if dest.exists():
            raise Fail("public", f"{dest.name} exists under {tag}/: never overwritten")
        (pub_root / tag).mkdir(parents=True, exist_ok=True)
        stage = pub_root / tag / f".{run_id}.partial-{os.getpid()}"
        try:
            os.mkdir(stage, 0o755)
            names = []
            for item, text, _ in outs:
                sub = stage if len(outs) == 1 else stage / Path(item["path"]).parent.name
                sub.mkdir(exist_ok=True, mode=0o755)
                qwse_private.write_record(sub, "summary.json", text, mode=0o644)
                names.append(str((sub / "summary.json").relative_to(stage)))
            os.rename(stage, dest)                           # all public summaries appear together, or none
        except (OSError, qwse_private.RecordError) as e:
            for p in sorted(stage.rglob("*"), reverse=True) if stage.exists() else []:
                (p.rmdir if p.is_dir() else p.unlink)()
            if stage.exists():
                stage.rmdir()
            raise Fail("public", f"public output not written: {e}") from None
        published = []
        for (item, text, excluded), n in zip(outs, names):  # 13: verify what was written
            f = dest / n
            if sha(f) != hashlib.sha256(text).hexdigest():
                raise Fail("public", f"{f} differs from the validated document")
            bs.validate_public(json.loads(f.read_text()), bs.Ctx())
            published.append({"public": str(f.relative_to(pub_root)), "output_sha256": sha(f),
                              "input_sha256": item["sha256"], "raw": item["path"], "excluded_fields": excluded})
        rec["steps"]["published"] = published
        allowed = os.path.relpath(dest, REPO) + os.sep
        stray = [p for p in repo_snapshot(start) if not p.startswith(allowed)]
        if stray:
            rec["steps"]["repository_writes"] = stray[:20]
            raise Fail("isolation", f"{len(stray)} unexpected repository file(s) after publication")
        return finish("ok")
    except Fail as f:
        return finish(f.kind, str(f))


if __name__ == "__main__":
    sys.exit(main())
