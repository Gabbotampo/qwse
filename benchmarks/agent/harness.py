"""agent-v1: isolated coding-agent benchmark (Phase 3, F).

The model works on a small unknown repository through tools, in Qwen3's native tool-calling format (ChatML,
<tool_call> JSON, <tool_response>), exactly as Ollama would present tools to it:
  list_files, read_file, write_file, edit_file (exact replacement), run (shell in the sandbox), finish.
The SAME harness, system prompt, tools, limits, sampling and seeds are used for every model.

Grading never trusts the model: after the episode the original visible tests are restored (so editing the
tests cannot help), the hidden tests are copied in and the task's grade command runs in the sandbox
(bubblewrap, no network, cgroup memory cap). Success = grade command exits 0.

  python benchmarks/agent/harness.py --self-test
  QWSE_LLAMA_BIN=local python benchmarks/agent/harness.py --model M.gguf --tag agent_e16 --seed 1
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "harness"))
sys.path.insert(0, str(HERE))
from bench_quality import run_sandboxed  # noqa: E402
from common import ROOT, LlamaServer, environment_info, write_json  # noqa: E402

import tasks_js_c  # noqa: E402
import tasks_py_a  # noqa: E402
import tasks_py_b  # noqa: E402

TASK_SET_VERSION = "agent-v1"
TASKS = tasks_py_a.TASKS + tasks_py_b.TASKS + tasks_js_c.TASKS

LIMITS = {"max_turns": 24, "max_gen_tokens_turn": 4096, "max_gen_tokens_total": 40000, "max_prompt_tokens": 30000,
          "wall_seconds": 4500, "run_timeout": 90, "grade_timeout": 240, "tool_output_chars": 6000}
SAMPLING = {"temperature": 0.6, "top_k": 20, "top_p": 0.95}

SYSTEM = (
    "You are an autonomous coding agent working inside a software repository. You act only through the tools. "
    "Work like a careful engineer: explore the repository, read the relevant files, briefly state a plan, make "
    "focused changes, run the tests, analyse failures and fix them. Do not change tests unless the task asks for "
    "it. Keep changes minimal. When the task is complete and verified, call `finish`. Paths are relative to the "
    "repository root. The machine has no network access.")

TOOLS = [
    {"name": "list_files", "description": "List all files of the repository (recursively).",
     "parameters": {"type": "object", "properties": {}, "required": []}},
    {"name": "read_file", "description": "Read a text file.",
     "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "write_file", "description": "Create or overwrite a file with the given content.",
     "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}},
                    "required": ["path", "content"]}},
    {"name": "edit_file", "description": "Replace an exact occurrence of old_text with new_text in a file. old_text "
                                         "must match the file exactly and be unique, unless replace_all is true "
                                         "(then every occurrence is replaced).",
     "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "old_text": {"type": "string"},
                                                     "new_text": {"type": "string"},
                                                     "replace_all": {"type": "boolean"}},
                    "required": ["path", "old_text", "new_text"]}},
    {"name": "run", "description": "Run a shell command in the repository root (bash, 90 s timeout, no network). "
                                   "Returns the exit code and the last part of the output.",
     "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}},
    {"name": "finish", "description": "Declare the task complete.",
     "parameters": {"type": "object", "properties": {"summary": {"type": "string"}}, "required": ["summary"]}},
]


def system_prompt() -> str:
    """Qwen3 chat template, tools section (verbatim structure of the official template)."""
    tools = "\n".join(json.dumps({"type": "function", "function": t}) for t in TOOLS)
    return (f"{SYSTEM}\n\n# Tools\n\nYou may call one or more functions to assist with the user query.\n\n"
            f"You are provided with function signatures within <tools></tools> XML tags:\n<tools>\n{tools}\n</tools>\n\n"
            "For each function call, return a json object with function name and arguments within <tool_call></tool_call> "
            "XML tags:\n<tool_call>\n{\"name\": <function-name>, \"arguments\": <args-json-object>}\n</tool_call>")


# ---------------------------------------------------------------------------------------------------------------- repo
def materialize(task: dict, dest: Path, with_solution: bool = False) -> None:
    if dest.exists():
        shutil.rmtree(dest)
    for rel, content in task["repo"].items():
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        (dest / rel).write_text(content)
    if with_solution:
        apply_solution(task, dest)


def apply_solution(task: dict, dest: Path) -> None:
    for rel, content in task["solution"].items():
        if rel.endswith("@patch"):
            p = dest / rel[:-6]
            s = p.read_text()
            for old, new in content:
                assert old in s, (task["id"], rel, old)
                s = s.replace(old, new)
            p.write_text(s)
        else:
            (dest / rel).parent.mkdir(parents=True, exist_ok=True)
            (dest / rel).write_text(content)


def snapshot(root: Path) -> dict:
    out = {}
    for p in sorted(root.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and p.suffix not in (".pyc", ".o") and p.stat().st_size < 200_000:
            try:
                out[str(p.relative_to(root))] = p.read_text()
            except UnicodeDecodeError:
                out[str(p.relative_to(root))] = "<binary>"
    return out


def grade(task: dict, work: Path) -> dict:
    """Restore the original visible tests, add the hidden tests, run the grade command."""
    for rel, content in task["repo"].items():
        if re.match(r"(tests?|test)/", rel) or rel.startswith("tests/"):
            (work / rel).parent.mkdir(parents=True, exist_ok=True)
            (work / rel).write_text(content)
    for rel, content in task["hidden"].items():
        (work / rel).parent.mkdir(parents=True, exist_ok=True)
        (work / rel).write_text(content)
    r = run_sandboxed(work, task["grade_cmd"], timeout=LIMITS["grade_timeout"])
    return {"passed": r["passed"], "returncode": r["returncode"], "seconds": r["seconds"], "output": r["output"][-2000:]}


def self_test() -> int:
    tmp = ROOT / "results" / "_agent_selftest"
    bad = 0
    for t in TASKS:
        w = tmp / t["id"] / "initial"
        materialize(t, w)
        g0 = grade(t, w)
        w2 = tmp / t["id"] / "solution"
        materialize(t, w2, with_solution=True)
        vis = run_sandboxed(w2, t["test_cmd"], timeout=LIMITS["grade_timeout"])
        g1 = grade(t, w2)
        ok = (not g0["passed"]) and g1["passed"] and vis["passed"]
        bad += not ok
        print(f"{t['id']:28s} initial_fails={not g0['passed']} solution_passes={g1['passed']} "
              f"visible_after_solution={vis['passed']} ({g1['seconds']} s) {'OK' if ok else 'FAIL'}")
        if not ok:
            print(g1["output"][-1500:], vis["output"][-800:])
    shutil.rmtree(tmp)
    print("self-test", "PASSED" if bad == 0 else f"FAILED ({bad})")
    return bad


# ---------------------------------------------------------------------------------------------------------------- tools
def safe_path(work: Path, rel: str) -> Path:
    p = (work / rel).resolve()
    if work.resolve() not in p.parents and p != work.resolve():
        raise ValueError(f"path outside the repository: {rel}")
    return p


def call_tool(work: Path, name: str, args: dict, stats: dict) -> str:
    lim = LIMITS["tool_output_chars"]
    if name == "list_files":
        files = [str(p.relative_to(work)) for p in sorted(work.rglob("*"))
                 if p.is_file() and "__pycache__" not in p.parts and not p.name.endswith((".pyc", ".o"))]
        return "\n".join(files) or "(empty)"
    if name == "read_file":
        p = safe_path(work, args["path"])
        if not p.is_file():
            return f"error: no such file: {args['path']}"
        s = p.read_text(errors="replace")
        return s if len(s) <= lim else s[:lim] + f"\n... [truncated, {len(s)} characters in total]"
    if name == "write_file":
        p = safe_path(work, args["path"])
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(args["content"])
        stats["writes"] += 1
        return f"wrote {args['path']} ({len(args['content'])} characters)"
    if name == "edit_file":
        p = safe_path(work, args["path"])
        if not p.is_file():
            return f"error: no such file: {args['path']}"
        s = p.read_text()
        n = s.count(args["old_text"])
        if n == 0 or (n > 1 and not args.get("replace_all")):
            stats["failed_edits"] += 1
            hint = " (it must match exactly once, or set replace_all)" if n > 1 else ""
            return f"error: old_text found {n} times in {args['path']}{hint}"
        p.write_text(s.replace(args["old_text"], args["new_text"], -1 if args.get("replace_all") else 1))
        stats["writes"] += 1
        return f"edited {args['path']} ({n if args.get('replace_all') else 1} replacement(s))"
    if name == "run":
        r = run_sandboxed(work, args["command"], timeout=LIMITS["run_timeout"])
        stats["runs"] += 1
        stats["run_results"].append(r["returncode"])
        out = r["output"]
        out = out if len(out) <= lim else "...[earlier output truncated]\n" + out[-lim:]
        return f"exit code {r['returncode']}\n{out}"
    raise KeyError(name)


TOOL_CALL = re.compile(r"<tool_call>\s*(.*?)\s*</tool_call>", re.S)


def parse_calls(text: str) -> tuple[list, list]:
    calls, errors = [], []
    for raw in TOOL_CALL.findall(text):
        try:
            obj = json.loads(raw)
            calls.append((obj["name"], obj.get("arguments") or {}))
        except (json.JSONDecodeError, KeyError, TypeError) as exc:
            errors.append(f"{type(exc).__name__}: {exc}")
    return calls, errors


# ---------------------------------------------------------------------------------------------------------------- episode
def episode(srv: LlamaServer, task: dict, work: Path, seed: int) -> dict:
    materialize(task, work)
    before = snapshot(work)
    prompt = (f"<|im_start|>system\n{system_prompt()}<|im_end|>\n"
              f"<|im_start|>user\n{task['issue']}<|im_end|>\n<|im_start|>assistant\n")
    stats = {"writes": 0, "failed_edits": 0, "runs": 0, "run_results": [], "invalid_calls": 0, "tool_calls": {},
             "unknown_tools": 0}
    turns, gen_tokens, gen_ms, prompt_ms, t0 = [], 0, 0.0, 0.0, time.perf_counter()
    reason = "max_turns"
    for turn in range(LIMITS["max_turns"]):
        budget = min(LIMITS["max_gen_tokens_turn"], LIMITS["max_gen_tokens_total"] - gen_tokens)
        if budget <= 0:
            reason = "token_budget"
            break
        if time.perf_counter() - t0 > LIMITS["wall_seconds"]:
            reason = "wall_time"
            break
        d = srv.complete(prompt, budget, seed=seed * 1000 + turn, cache_prompt=True, timeout=3600, **SAMPLING)
        text = d.get("content", "")
        tm = d.get("timings", {})
        gen_tokens += tm.get("predicted_n", 0)
        gen_ms += tm.get("predicted_ms", 0.0)
        prompt_ms += tm.get("prompt_ms", 0.0)
        n_prompt = d.get("tokens_evaluated", 0) or (tm.get("prompt_n", 0) + d.get("tokens_cached", 0))
        prompt += text + "<|im_end|>\n"
        calls, errors = parse_calls(text)
        turns.append({"turn": turn, "gen_tokens": tm.get("predicted_n"), "calls": [c[0] for c in calls],
                      "parse_errors": errors, "prompt_tokens": n_prompt, "stopped": d.get("stop_type")})
        stats["invalid_calls"] += len(errors)
        if not calls and not errors:
            reason = "no_tool_call"
            break
        responses, finished = [], False
        for name, args in calls:
            stats["tool_calls"][name] = stats["tool_calls"].get(name, 0) + 1
            if name == "finish":
                finished = True
                break
            try:
                res = call_tool(work, name, args, stats)
            except KeyError as exc:
                stats["unknown_tools"] += 1
                res = f"error: unknown tool or missing argument {exc}"
            except Exception as exc:  # noqa: BLE001 - reported to the model, as an agent framework would
                res = f"error: {type(exc).__name__}: {exc}"
            responses.append(res)
        for e in errors:
            responses.append(f"error: invalid tool call ({e}). Use valid JSON inside <tool_call></tool_call>.")
        if finished:
            reason = "finish"
            break
        prompt += ("<|im_start|>user\n" + "\n".join(f"<tool_response>\n{r}\n</tool_response>" for r in responses)
                   + "<|im_end|>\n<|im_start|>assistant\n")
        if n_prompt > LIMITS["max_prompt_tokens"]:
            reason = "context_full"
            break
    wall = time.perf_counter() - t0
    after = snapshot(work)
    (work.parent / f"{task['id']}.transcript.txt").write_text(prompt)
    g = grade(task, work)
    sol_files = {k.removesuffix("@patch") for k in task["solution"]}
    changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    diff_lines = sum(1 for k in changed for l in difflib.unified_diff(
        before.get(k, "").splitlines(), after.get(k, "").splitlines(), lineterm="")
        if l.startswith(("+", "-")) and not l.startswith(("+++", "---")))
    rr = stats.pop("run_results")
    return {"id": task["id"], "category": task["category"], "passed": g["passed"], "grade": g, "reason": reason,
            "turns": len(turns), "turn_log": turns, "gen_tokens": gen_tokens, "gen_s": round(gen_ms / 1000, 1),
            "prompt_s": round(prompt_ms / 1000, 1), "wall_s": round(wall, 1),
            "gen_tok_s": round(gen_tokens / gen_ms * 1000, 3) if gen_ms else None,
            "files_changed": changed, "files_outside_solution": [f for f in changed if f not in sol_files],
            "tests_modified": [f for f in changed if re.match(r"tests?/", f)], "diff_lines": diff_lines,
            "recovered_after_failing_run": any(c != 0 for c in rr) and bool(rr) and rr[-1] == 0, **stats}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--model", type=Path)
    ap.add_argument("--tag")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--server-extra", default="", help="extra llama-server args (runtime only, e.g. speculative)")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    import shlex
    out = ROOT / "results" / args.tag / f"seed{args.seed}"
    out.mkdir(parents=True, exist_ok=True)
    tasks = [t for t in TASKS if not args.only or t["id"] in args.only]
    summary = {"task_set": TASK_SET_VERSION, "model": str(args.model), "seed": args.seed, "limits": LIMITS,
               "sampling": SAMPLING, "server_extra": args.server_extra, "env": environment_info(), "results": []}
    with LlamaServer(args.model, ngl="99", ctx=32768, extra=shlex.split(args.server_extra)) as srv:
        srv.complete("<|im_start|>user\nHi<|im_end|>\n<|im_start|>assistant\n", 4)
        for i, t in enumerate(tasks):
            r = episode(srv, t, out / "work" / t["id"], seed=args.seed * 100 + i)
            summary["results"].append(r)
            print(f"{t['id']:28s} passed={r['passed']} reason={r['reason']} turns={r['turns']} tokens={r['gen_tokens']} "
                  f"wall={r['wall_s']}s", flush=True)
            res = summary["results"]
            summary["passed"] = sum(x["passed"] for x in res)
            summary["n"] = len(res)
            summary["gen_tokens"] = sum(x["gen_tokens"] for x in res)
            summary["wall_s"] = round(sum(x["wall_s"] for x in res), 1)
            write_json(out / "summary.json", summary)
    print(f"{args.tag} seed {args.seed}: {summary['passed']}/{summary['n']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
