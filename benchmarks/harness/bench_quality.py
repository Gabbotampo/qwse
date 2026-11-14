"""Coding-quality benchmark runner.

  python benchmarks/harness/bench_quality.py --self-test
      Runs every exec task with its reference solution: all must pass, otherwise the tests are wrong.
  python benchmarks/harness/bench_quality.py --model models/working/X.gguf --tag baseline
      Generates answers with the pinned llama-server config and scores them.

Generation parameters are stored with the results. Defaults: greedy decoding (temperature 0), seed 42,
thinking disabled (empty <think></think> block), no system prompt, n_predict 1536.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, LlamaServer, chatml, environment_info, system_snapshot, write_json  # noqa: E402

LANG_TAGS = {
    "python": {"python", "py", "python3"},
    "c": {"c"},
    "cpp": {"cpp", "c++", "cc", "cxx"},
    "rust": {"rust", "rs"},
    "java": {"java"},
    "bash": {"bash", "sh", "shell", "zsh"},
    "typescript": {"typescript", "ts"},
    "javascript": {"javascript", "js", "node"},
}
FENCE = re.compile(r"```([\w+#-]*)[^\n]*\n(.*?)```", re.S)
IT_WORDS = {"il", "lo", "la", "gli", "le", "di", "che", "è", "per", "una", "un", "con", "non", "sono", "della",
            "questa", "funzione", "stringa", "caratteri", "se", "e", "si", "del", "nel", "come", "solo"}
EN_WORDS = {"the", "is", "of", "and", "to", "this", "that", "with", "function", "string", "characters",
            "we", "if", "it", "for", "only", "are", "in", "a"}


def load_tasks(path: Path):
    spec = importlib.util.spec_from_file_location("tasks", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.TASK_SET_VERSION, mod.TASKS


def extract_code(text: str, lang: str) -> str | None:
    blocks = FENCE.findall(text)
    if not blocks:
        return None
    tags = LANG_TAGS.get(lang, set())
    tagged = [b for t, b in blocks if t.lower() in tags]
    return (tagged or [max((b for _, b in blocks), key=len)])[0]


def prose_language(text: str) -> dict:
    prose = FENCE.sub(" ", text)
    words = re.findall(r"[a-zàèéìòù]+", prose.lower())
    it = sum(w in IT_WORDS for w in words)
    en = sum(w in EN_WORDS for w in words)
    return {"it_hits": it, "en_hits": en, "lang": "it" if it > en else "en" if en > it else "unknown"}


def run_sandboxed(workdir: Path, cmd: str, timeout: int = 120) -> dict:
    """Run cmd in workdir inside bubblewrap: read-only system, private /tmp, no network."""
    bw = ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
          "--bind", str(workdir), str(workdir), "--chdir", str(workdir), "--unshare-all",
          "--die-with-parent", "--new-session", "--setenv", "HOME", str(workdir),
          # explicit PATH: systemd --user units have a minimal PATH without ~/.cargo/bin and the Nix profile
          # (found 2026-11-08: every Rust task failed with "rustc: comando non trovato" in unit qwse-e6)
          "--setenv", "PATH", ":".join([str(Path.home() / ".cargo/bin"), str(Path.home() / ".nix-profile/bin"),
                                        "/usr/local/bin", "/usr/bin", "/usr/lib/jvm/default/bin"]),
          "--setenv", "RUSTUP_HOME", str(Path.home() / ".rustup"),
          "--setenv", "CARGO_HOME", str(Path.home() / ".cargo"),
          "--unsetenv", "LD_LIBRARY_PATH", "bash", "-c", cmd]
    # memory/task cap via a transient user cgroup: a generated Rust program allocated ~4.7 GB + swap and
    # triggered the global OOM killer (2026-11-09 10:31, repo_rs_calc on E6c)
    if shutil.which("systemd-run") and os.environ.get("XDG_RUNTIME_DIR"):
        bw = ["systemd-run", "--user", "--scope", "--quiet", "-p", "MemoryMax=1500M", "-p", "MemorySwapMax=0",
              "-p", "TasksMax=256", *bw]
    t0 = time.perf_counter()
    try:
        # errors="replace": generated programs may write binary to stdout (gzip output crashed two runs, 2026-11-08)
        p = subprocess.run(bw, capture_output=True, text=True, errors="replace", timeout=timeout)
        rc, out = p.returncode, (p.stdout + p.stderr)
    except subprocess.TimeoutExpired as exc:
        def _txt(b):
            return b.decode("utf-8", "replace") if isinstance(b, bytes) else (b or "")
        rc, out = -9, f"TIMEOUT after {timeout}s\n{_txt(exc.stdout)}{_txt(exc.stderr)}"
    return {"returncode": rc, "passed": rc == 0, "seconds": round(time.perf_counter() - t0, 2),
            "output": out[-4000:]}


# tolerant: "FILE: a/b.py", "FILE: `a/b.py`", "**FILE:** `a/b.py`", "### FILE: a/b.py (fixed)"
FILE_BLOCK = re.compile(r"FILE:[*\s]*`?([\w./-]+)`?[^\n]*\n+```[^\n]*\n(.*?)```", re.S)


def extract_files(text: str) -> dict[str, str]:
    """Multi-file answers: every changed file as a line `FILE: <path>` followed by a fenced block."""
    return {path: body for path, body in FILE_BLOCK.findall(text)}


def score_exec(task: dict, code, keep_dir: Path | None = None) -> dict:
    """code: str (single solution_file) or dict path -> content (multi_file tasks: repo files are written
    first, then the model's files overwrite them; only paths listed in task['editable'] are accepted)."""
    multi = task.get("multi_file", False)
    if code is None or (multi and not isinstance(code, dict)):
        return {"passed": False, "score": 0.0, "error": "no code block found"}
    with tempfile.TemporaryDirectory(prefix=f"qwse_{task['id']}_") as tmp:
        work = Path(tmp)
        if not multi:
            (work / task["solution_file"]).write_text(code)
        for name, content in task["files"].items():
            (work / name).parent.mkdir(parents=True, exist_ok=True)
            (work / name).write_text(content)
        if multi:
            for name, content in code.items():
                if name in task["editable"]:
                    (work / name).write_text(content)
        res = run_sandboxed(work, task["cmd"])
        if keep_dir:
            shutil.copytree(work, keep_dir, dirs_exist_ok=True)
    res["score"] = 1.0 if res["passed"] else 0.0
    return res


def score_rubric(task: dict, answer: str) -> dict:
    hits = [any(re.search(rx, answer, re.I | re.S) for rx in group) for group in task["rubric"]]
    return {"groups_matched": hits, "score": sum(hits) / len(hits), "passed": all(hits)}


def self_test(tasks) -> bool:
    """Positive control: references must pass. Negative control: the buggy code quoted in bugfix
    prompts must fail, otherwise the hidden tests do not detect the bug."""
    ok = True
    for t in tasks:
        if t["kind"] != "exec":
            continue
        r = score_exec(t, t["reference"])
        print(f"{'PASS' if r['passed'] else 'FAIL'} reference {t['id']} ({r.get('seconds')}s)")
        if not r["passed"]:
            ok = False
            print(r.get("output", r.get("error")))
        if t["category"] == "bugfix" or t.get("multi_file"):
            buggy = {} if t.get("multi_file") else extract_code(t["prompt"], t["lang"])
            b = score_exec(t, buggy)
            good = not b["passed"]
            ok &= good
            print(f"{'PASS' if good else 'FAIL'} negative  {t['id']} (buggy code rc={b['returncode']})")
    return ok


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", type=Path, default=ROOT / "benchmarks" / "tasks" / "coding_tasks.py")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--model", type=Path)
    ap.add_argument("--tag")
    ap.add_argument("--ngl", default="99")
    ap.add_argument("--ctx", type=int, default=32768)
    ap.add_argument("--n-predict", type=int, default=1536)
    ap.add_argument("--think", action="store_true")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--kind", choices=["exec", "rubric"], help="run only one kind of task")
    ap.add_argument("--temperature", type=float, default=0.0, help="0 = greedy (frozen baseline setting)")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--server-extra", default="",
                    help="extra llama-server args (e.g. a control vector for steering screens); recorded in summary")
    args = ap.parse_args()

    version, tasks = load_tasks(args.tasks)
    if args.only:
        tasks = [t for t in tasks if t["id"] in args.only]
    if args.kind:
        tasks = [t for t in tasks if t["kind"] == args.kind]
    if args.self_test:
        sys.exit(0 if self_test(tasks) else 1)

    gen = {"temperature": args.temperature, "seed": args.seed, "top_k": 20, "top_p": 0.95, "repeat_penalty": 1.0,
           "n_predict": args.n_predict, "think": args.think, "system_prompt": None,
           "server": {"ngl": args.ngl, "ctx": args.ctx, "flash_attn": "on", "kv_cache": "q8_0",
                      "extra": args.server_extra}}
    stamp = time.strftime("%Y%m%d-%H%M%S")
    suffix = ("_think" if args.think else "") + (f"_t{args.temperature:g}_s{args.seed}" if args.temperature > 0 else "")
    out_dir = ROOT / "results" / args.tag / f"quality_{stamp}{suffix}"
    out_dir.mkdir(parents=True, exist_ok=True)
    summary = {"tag": args.tag, "task_set": version, "model": str(args.model), "generation": gen,
               "env": environment_info(), "started": system_snapshot(), "tasks": []}
    with LlamaServer(args.model, ngl=args.ngl, ctx=args.ctx, extra=shlex.split(args.server_extra),
                     log_path=out_dir / "server.log") as srv:
        summary["load_seconds"] = srv.load_seconds
        for t in tasks:
            d = srv.complete(chatml(t["prompt"], think=args.think), args.n_predict,
                             temperature=gen["temperature"], seed=gen["seed"])
            answer = d["content"]
            (out_dir / f"{t['id']}.md").write_text(answer)
            if t["kind"] == "exec":
                tail = answer.split("</think>")[-1]
                code = extract_files(tail) if t.get("multi_file") else extract_code(tail, t["lang"])
                res = score_exec(t, code, keep_dir=out_dir / "workdirs" / t["id"])
                if t.get("require_prose_language"):
                    pl = prose_language(answer.split("</think>")[-1])
                    res["prose_language"] = pl
                    res["prose_ok"] = pl["lang"] == t["require_prose_language"]
            else:
                res = score_rubric(t, answer.split("</think>")[-1])
            tm = d["timings"]
            res.update({"id": t["id"], "lang": t["lang"], "category": t["category"], "kind": t["kind"],
                        "gen_tokens": tm["predicted_n"], "gen_tps": tm["predicted_per_second"],
                        "prompt_tokens": tm["prompt_n"], "prompt_tps": tm["prompt_per_second"],
                        "stopped_by_limit": d.get("stop_type") == "limit" or tm["predicted_n"] >= args.n_predict})
            res.pop("output", None) if res.get("passed") else None
            summary["tasks"].append(res)
            print(f"{t['id']:28s} score={res['score']:.2f} tok={tm['predicted_n']:4d} "
                  f"{tm['predicted_per_second']:.2f} tok/s", flush=True)
        summary["memory"] = srv.process_memory()
    s = summary["tasks"]
    summary["aggregate"] = {
        "exec_pass_rate": sum(r["passed"] for r in s if r["kind"] == "exec") / max(1, sum(r["kind"] == "exec" for r in s)),
        "rubric_mean": sum(r["score"] for r in s if r["kind"] == "rubric") / max(1, sum(r["kind"] == "rubric" for r in s)),
        "overall_mean": sum(r["score"] for r in s) / len(s),
        "total_gen_tokens": sum(r["gen_tokens"] for r in s),
        "mean_gen_tps": sum(r["gen_tps"] for r in s) / len(s),
    }
    write_json(out_dir / "summary.json", summary)
    print(json.dumps(summary["aggregate"], indent=2))
    print("saved", out_dir)


if __name__ == "__main__":
    main()
