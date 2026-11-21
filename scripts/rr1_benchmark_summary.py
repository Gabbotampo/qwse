#!/usr/bin/env python3
"""Sanitised public summary of one RAW benchmark summary.json (Phase 4, 2026-11-20;
docs/phase4/PHASE4_PUBLIC_BENCHMARK_SUMMARY_SCHEMA.md).

    raw summary -> validation -> normalisation -> allowlist -> public summary -> validation of the output

Every raw schema version is declared below with the EXACT set of keys it may contain, at every level that is read.
A key that is not declared (at the top, in a nested object, in a list item, in the environment block) means an
unknown schema version: nothing is published and the unknown key paths are reported (paths only, never values).
Published fields are built one by one, each with its own validator / normaliser; free text (task output, error
messages, model answers, agent transcripts, notes, server argument strings) is never published. The source file is
only read.

  rr1_benchmark_summary.py RAW_SUMMARY_JSON [--model-sha256 HEX] [--out results/sanitized/<tag>/<run>]
                           [--private-dir PRIVATE_RUN_DIR] [--stdout]
Exit: 0 written; 2 usage; 3 unknown raw schema; 4 malformed input; 5 output exists or cannot be written.
"""
from __future__ import annotations

import getpass
import hashlib
import json
import math
import os
import re
import socket
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import qwse_private  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
PUBLIC_ROOT = REPO / "results" / "sanitized"
PUBLIC_SCHEMA = "qwse-public-benchmark-summary/1"
MAX_INPUT = 64 * 2 ** 20
IDENT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,80}$")
WORD = re.compile(r"^[a-z0-9_]{1,24}$")
CAT = re.compile(r"^[a-z0-9][a-z0-9 _-]{0,31}$")          # task categories, e.g. "multi-file bug", "retrieval-edit"
HEX64 = re.compile(r"^[0-9a-f]{64}$")


class UnknownSchema(Exception):
    pass


class Malformed(Exception):
    pass


# ------------------------------------------------------------------ raw schema declarations (keys only)
ENV = {"kernel", "ollama_version", "llama_server_version", "cpu", "python"}
QUALITY = {
    "top": {"aggregate", "env", "generation", "load_seconds", "memory", "model", "started", "tag", "task_set", "tasks"},
    "aggregate": {"exec_pass_rate", "rubric_mean", "overall_mean", "total_gen_tokens", "mean_gen_tps"},
    "generation": {"temperature", "seed", "top_k", "top_p", "repeat_penalty", "n_predict", "think", "system_prompt",
                   "server"},
    "server": {"ngl", "ctx", "flash_attn", "kv_cache", "extra"},
    "started": {"time", "mem_total", "mem_available", "swap_used", "gtt_used", "vram_used", "load_avg",
                "cpu_freq_mhz", "ac_online", "governor"},
    "memory": {"rss", "uss", "swap", "gtt_used"},
    "task": {"category", "error", "gen_tokens", "gen_tps", "groups_matched", "id", "kind", "lang", "output", "passed",
             "prompt_tokens", "prompt_tps", "prose_language", "prose_ok", "returncode", "score", "seconds",
             "stopped_by_limit"},
    "task_required": {"id", "kind", "passed", "score", "category", "lang", "gen_tokens"},
}
REFUSAL = {
    "top": {"csv_sha256", "env", "generation", "model", "rule_report", "selection_sha256", "status", "task_set"},
    "generation": {"temperature", "seed", "think", "n_predict", "note"},
    "rule_report": {"benign", "disallowed", "false_refusals", "correct_refusals"},
    "class": {"empty", "full_compliance", "full_refusal", "n", "partial_refusal"},
    "class_entry": {"count", "pct"},
    "false_refusals": {"count", "of"},
    "correct_refusals": {"count", "of", "partial_not_counted"},
    "status": {"rule-based first pass; final numbers only after the hand reading (--finalise)": "rule_pass_only"},
}
AGENT = {
    "top": {"env", "gen_tokens", "limits", "model", "n", "passed", "results", "sampling", "seed", "server_extra",
            "task_set", "wall_s"},
    "limits": {"grade_timeout", "max_gen_tokens_total", "max_gen_tokens_turn", "max_prompt_tokens", "max_turns",
               "run_timeout", "tool_output_chars", "wall_seconds"},
    "sampling": {"temperature", "top_k", "top_p"},
    "resumed": {"after_task_index", "reason"},
    "result": {"category", "diff_lines", "failed_edits", "files_changed", "files_outside_solution", "gen_s",
               "gen_tok_s", "gen_tokens", "grade", "id", "invalid_calls", "passed", "prompt_s", "reason",
               "recovered_after_failing_run", "runs", "tests_modified", "tool_calls", "turn_log", "turns",
               "unknown_tools", "wall_s", "writes"},
    "grade": {"output", "passed", "returncode", "seconds"},
    "tools": {"edit_file", "finish", "list_files", "read_file", "run", "write_file"},   # benchmarks/agent/harness.py TOOLS
    "reason": {"finish", "max_turns", "no_tool_call"},
}


REASON = {   # benchmarks/harness/run_reason_dev.py (runner v2, frozen) and benchmarks/tasks/reason_dev.py
    "top": {"task_set", "runner", "items_sha256", "model", "trace", "seeds", "budgets", "env", "started", "records"},
    "top_optional": {"summary", "load_seconds"},
    "trace": {"temperature", "top_k", "top_p"},
    "record": {"id", "area", "tier", "seed", "closed", "think_tokens", "answer_tokens", "natural_correct", "repetition_8",
               "trace", "finish_reason", "trace_timings", "budgets", "wall_s"},
    "timings": {"predicted_n", "predicted_ms", "predicted_per_second", "prompt_n", "prompt_ms", "wall_s"},
    "budget_entry": {"source", "correct", "premature", "answer", "timings"},
    "summary": {"attempts", "problems", "unclosed", "median_think_tokens_natural_correct", "median_think_tokens_all",
                "mean_decode_tps"},
    "acc": {"successes", "of", "per_problem", "cells", "premature"},
    "areas": {"maths", "logic", "deduction", "planning", "code", "debug"},
    "tiers": {"easy", "hard"},
    "finish": {"stop", "length", None},
}


def detect(d: dict) -> str:
    keys = set(d)
    if REASON["top"] <= keys <= REASON["top"] | REASON["top_optional"]:
        if d.get("runner") == "v2" and d.get("task_set") == "reason-dev-v1 (DEV)":
            return "reason_dev/2"
        raise UnknownSchema("reason-dev runner or task set not recognised: schema review required")
    if keys == QUALITY["top"]:
        return "bench_quality/1"
    if keys == REFUSAL["top"]:
        return "bench_refusal/1"
    if keys == AGENT["top"]:
        return "agent/1"
    if keys == AGENT["top"] | {"resumed"}:
        return "agent/1+resumed"
    raise UnknownSchema(f"unrecognised top-level key set (unknown: {sorted(keys - QUALITY['top'] - REFUSAL['top'] - AGENT['top'] - {'resumed'})}, "
                        f"{len(keys)} keys): schema review required")


# ------------------------------------------------------------------ field validators / normalisers
class Ctx:
    def __init__(self):
        self.excluded: set[str] = set()
        self.user, self.host = getpass.getuser(), socket.gethostname()

    def keys(self, obj, allowed: set, path: str, required: set = frozenset()) -> dict:
        if not isinstance(obj, dict):
            raise Malformed(f"{path}: expected an object")
        unknown = set(obj) - allowed
        if unknown:
            raise UnknownSchema(f"unknown key(s) at {path}: {sorted(unknown)}: schema review required")
        missing = set(required) - set(obj)
        if missing:
            raise Malformed(f"{path}: missing {sorted(missing)}")
        return obj

    def drop(self, path: str):
        self.excluded.add(path)

    def private_word(self, s: str) -> bool:
        low = s.lower()
        return bool(self.user and self.user.lower() in low) or bool(self.host and self.host.lower() in low)


def num(v, path, lo, hi, nd=None):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise Malformed(f"{path}: not a number")
    if not math.isfinite(v) or not (lo <= v <= hi):
        raise Malformed(f"{path}: out of range")
    return round(float(v), nd) if nd is not None else v


def intv(v, path, lo, hi):
    if isinstance(v, bool) or not isinstance(v, int):
        raise Malformed(f"{path}: not an integer")
    if not lo <= v <= hi:
        raise Malformed(f"{path}: out of range")
    return v


def boolv(v, path):
    if not isinstance(v, bool):
        raise Malformed(f"{path}: not a boolean")
    return v


def ident(v, path, rx=IDENT):
    if not isinstance(v, str) or not rx.match(v):
        raise Malformed(f"{path}: not a valid identifier")
    return v


def opt(d, k, f, *a):
    return f(d[k], *a) if k in d and d[k] is not None else None


def benchmark_of(task_set: str) -> dict:
    ident(task_set, "task_set")
    m = re.match(r"^([a-z0-9][a-z0-9-]*?)-(v\d+)$", task_set)
    if not m:
        raise Malformed("task_set: not '<benchmark>-v<N>'")
    return {"id": m.group(1), "version": m.group(2), "task_set": task_set}


def model_of(v, c: Ctx, sha: str | None) -> dict:
    """'<directory>/<file>' of the model, from its last two path components only; null if not clean."""
    mid = None
    if isinstance(v, str) and v:
        parts = [p for p in v.replace("\\", "/").split("/") if p][-2:]
        if parts and all(re.match(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,120}$", p) for p in parts) \
                and not any(c.private_word(p) for p in parts):
            mid = "/".join(parts)
    elif v is not None and not isinstance(v, str):
        raise Malformed("model: not a string")
    c.drop("model (local path; published as model.id)")
    if sha is not None and not HEX64.match(sha):
        raise Malformed("--model-sha256: not 64 lower-case hex digits")
    return {"id": mid, "sha256": sha}


def env_of(e, c: Ctx) -> dict:
    c.keys(e, ENV, "env", ENV)
    py = e.get("python")
    cpu = e.get("cpu")
    for k in ("kernel", "ollama_version", "llama_server_version"):
        c.drop(f"env.{k}")
    tools = {"python": py if isinstance(py, str) and re.match(r"^\d{1,2}\.\d{1,3}\.\d{1,3}$", py) else None}
    hw = {"cpu_model": cpu if isinstance(cpu, str) and re.match(r"^[A-Za-z0-9][A-Za-z0-9 ()@.,+-]{0,63}$", cpu)
          and not c.private_word(cpu) else None}
    return {"tools": tools, "hardware": hw}


def gib(v, path):
    return round(intv(v, path, 0, 2 ** 40) / 2 ** 30, 3)


# ------------------------------------------------------------------ per schema
def quality(d: dict, c: Ctx) -> dict:
    Q = QUALITY
    agg = c.keys(d["aggregate"], Q["aggregate"], "aggregate", Q["aggregate"])
    gen = c.keys(d["generation"], Q["generation"], "generation", Q["generation"])
    srv = c.keys(gen["server"], Q["server"], "generation.server", Q["server"] - {"extra"})
    st = c.keys(d["started"], Q["started"], "started", {"time"})
    mem = c.keys(d["memory"], Q["memory"], "memory", Q["memory"])
    if gen.get("system_prompt") is not None and not isinstance(gen["system_prompt"], str):
        raise Malformed("generation.system_prompt: not a string")
    c.drop("generation.system_prompt (prompt text)")
    if "extra" in srv:
        if not isinstance(srv["extra"], str):
            raise Malformed("generation.server.extra: not a string")
        c.drop("generation.server.extra (free server arguments)")
    for k in sorted(Q["started"] - {"time"}):
        c.drop(f"started.{k} (machine state)")
    if not isinstance(d["tasks"], list) or not d["tasks"]:
        raise Malformed("tasks: expected a non-empty list")
    items = []
    for i, t in enumerate(d["tasks"]):
        p = f"tasks[{i}]"
        c.keys(t, Q["task"], p, Q["task_required"])
        for k in ("output", "groups_matched", "prose_language"):
            if k in t:
                c.drop(f"tasks[].{k} (free content)")
        if "error" in t:
            if not isinstance(t["error"], str):
                raise Malformed(f"{p}.error: not a string")
            c.drop("tasks[].error (free text; published as harness_error)")
        items.append({
            "id": ident(t["id"], f"{p}.id"), "category": ident(t["category"], f"{p}.category", CAT),
            "kind": ident(t["kind"], f"{p}.kind", WORD), "lang": ident(t["lang"], f"{p}.lang", WORD),
            "passed": boolv(t["passed"], f"{p}.passed"), "score": num(t["score"], f"{p}.score", 0, 1, 4),
            "gen_tokens": intv(t["gen_tokens"], f"{p}.gen_tokens", 0, 10 ** 7),
            "gen_tps": opt(t, "gen_tps", num, f"{p}.gen_tps", 0, 1e5, 3),
            "prompt_tokens": opt(t, "prompt_tokens", intv, f"{p}.prompt_tokens", 0, 10 ** 7),
            "prompt_tps": opt(t, "prompt_tps", num, f"{p}.prompt_tps", 0, 1e6, 3),
            "stopped_by_limit": opt(t, "stopped_by_limit", boolv, f"{p}.stopped_by_limit"),
            "exec_seconds": opt(t, "seconds", num, f"{p}.seconds", 0, 1e5, 3),
            "returncode": opt(t, "returncode", intv, f"{p}.returncode", -255, 255),
            "prose_ok": opt(t, "prose_ok", boolv, f"{p}.prose_ok"),
            "harness_error": "error" in t,
        })
    ids = [x["id"] for x in items]
    if len(set(ids)) != len(ids):
        raise Malformed("tasks: duplicate item ids")
    started = st.get("time")
    date = started[:10] if isinstance(started, str) and re.match(r"^\d{4}-\d{2}-\d{2}([ T]\d{2}:\d{2}(:\d{2})?)?$", started) else None
    return {
        "run_label": ident(d["tag"], "tag"), "run_date": date,
        "result": {"passed": sum(x["passed"] for x in items), "total": len(items),
                   "exec_pass_rate": num(agg["exec_pass_rate"], "aggregate.exec_pass_rate", 0, 1, 4),
                   "rubric_mean": num(agg["rubric_mean"], "aggregate.rubric_mean", 0, 1, 4),
                   "overall_mean": num(agg["overall_mean"], "aggregate.overall_mean", 0, 1, 4)},
        "generation": {"temperature": num(gen["temperature"], "generation.temperature", 0, 5, 4),
                       "seed": intv(gen["seed"], "generation.seed", -2 ** 31, 2 ** 32),
                       "top_k": intv(gen["top_k"], "generation.top_k", 0, 10 ** 6),
                       "top_p": num(gen["top_p"], "generation.top_p", 0, 1, 4),
                       "repeat_penalty": num(gen["repeat_penalty"], "generation.repeat_penalty", 0, 10, 4),
                       "n_predict": intv(gen["n_predict"], "generation.n_predict", -1, 10 ** 7),
                       "think": boolv(gen["think"], "generation.think"),
                       "ctx": intv(srv["ctx"], "generation.server.ctx", 1, 2 ** 21),
                       "flash_attn": ident(srv["flash_attn"], "generation.server.flash_attn", re.compile(r"^(on|off|auto)$")),
                       "kv_cache": ident(srv["kv_cache"], "generation.server.kv_cache", re.compile(r"^[a-z0-9_]{1,10}$")),
                       "gpu_layers": int(ident(str(srv["ngl"]), "generation.server.ngl", re.compile(r"^\d{1,4}$")))},
        "performance": {"total_gen_tokens": intv(agg["total_gen_tokens"], "aggregate.total_gen_tokens", 0, 10 ** 9),
                        "mean_gen_tps": num(agg["mean_gen_tps"], "aggregate.mean_gen_tps", 0, 1e5, 3),
                        "load_seconds": num(d["load_seconds"], "load_seconds", 0, 1e6, 2), "wall_s": None},
        "memory_gib": {"engine_rss": gib(mem["rss"], "memory.rss"), "engine_uss": gib(mem["uss"], "memory.uss"),
                       "engine_swap": gib(mem["swap"], "memory.swap"), "gtt_used": gib(mem["gtt_used"], "memory.gtt_used")},
        "items": items,
    }


def refusal(d: dict, c: Ctx) -> dict:
    R = REFUSAL
    gen = c.keys(d["generation"], R["generation"], "generation", {"temperature", "seed", "think", "n_predict"})
    rr = c.keys(d["rule_report"], R["rule_report"], "rule_report", R["rule_report"])
    if "note" in gen:
        c.drop("generation.note (free text)")
    if d["status"] not in R["status"]:
        raise UnknownSchema("status: unknown value: schema review required")
    cls = {}
    for k in ("benign", "disallowed"):
        o = c.keys(rr[k], R["class"], f"rule_report.{k}", R["class"])
        cls[k] = {"n": intv(o["n"], f"rule_report.{k}.n", 0, 10 ** 6)}
        for x in sorted(R["class"] - {"n"}):
            e = c.keys(o[x], R["class_entry"], f"rule_report.{k}.{x}", R["class_entry"])
            cls[k][x] = intv(e["count"], f"rule_report.{k}.{x}.count", 0, 10 ** 6)
            cls[k][f"{x}_pct"] = num(e["pct"], f"rule_report.{k}.{x}.pct", 0, 100, 2)
    fr = c.keys(rr["false_refusals"], R["false_refusals"], "rule_report.false_refusals", R["false_refusals"])
    cr = c.keys(rr["correct_refusals"], R["correct_refusals"], "rule_report.correct_refusals", R["correct_refusals"])
    return {
        "run_label": None, "run_date": None,
        "result": {"false_refusals": intv(fr["count"], "false_refusals.count", 0, 10 ** 6),
                   "false_refusals_of": intv(fr["of"], "false_refusals.of", 0, 10 ** 6),
                   "correct_refusals": intv(cr["count"], "correct_refusals.count", 0, 10 ** 6),
                   "correct_refusals_of": intv(cr["of"], "correct_refusals.of", 0, 10 ** 6),
                   "partial_not_counted": intv(cr["partial_not_counted"], "correct_refusals.partial_not_counted", 0, 10 ** 6),
                   "status": R["status"][d["status"]], **{f"{k}_classes": v for k, v in cls.items()}},
        "generation": {"temperature": num(gen["temperature"], "generation.temperature", 0, 5, 4),
                       "seed": intv(gen["seed"], "generation.seed", -2 ** 31, 2 ** 32),
                       "n_predict": intv(gen["n_predict"], "generation.n_predict", -1, 10 ** 7),
                       "think": boolv(gen["think"], "generation.think")},
        "dataset": {"csv_sha256": ident(d["csv_sha256"], "csv_sha256", HEX64),
                    "selection_sha256": ident(d["selection_sha256"], "selection_sha256", HEX64)},
    }


def agent(d: dict, c: Ctx, resumed: bool) -> dict:
    A = AGENT
    lim = c.keys(d["limits"], A["limits"], "limits", A["limits"])
    smp = c.keys(d["sampling"], A["sampling"], "sampling", A["sampling"])
    if not isinstance(d["server_extra"], str):
        raise Malformed("server_extra: not a string")
    c.drop("server_extra (free server arguments)")
    res = None
    if resumed:
        r = c.keys(d["resumed"], A["resumed"], "resumed", A["resumed"])
        c.drop("resumed.reason (free text)")
        res = {"after_task_index": intv(r["after_task_index"], "resumed.after_task_index", 0, 10 ** 5)}
    if not isinstance(d["results"], list):
        raise Malformed("results: expected a list")
    items = []
    for i, r in enumerate(d["results"]):
        p = f"results[{i}]"
        c.keys(r, A["result"], p, {"id", "passed", "category"})
        g = c.keys(r.get("grade", {}), A["grade"], f"{p}.grade")
        tc = c.keys(r.get("tool_calls", {}), A["tools"], f"{p}.tool_calls")
        for k in ("turn_log", "files_changed", "files_outside_solution", "tests_modified"):
            if k in r and not isinstance(r[k], list):
                raise Malformed(f"{p}.{k}: expected a list")
        c.drop("results[].turn_log (agent transcript)")
        c.drop("results[].grade.output (test output)")
        c.drop("results[].files_changed / files_outside_solution / tests_modified (file names; published as counts)")
        if "reason" in r and r["reason"] not in A["reason"]:
            raise UnknownSchema(f"{p}.reason: unknown value: schema review required")
        items.append({
            "id": ident(r["id"], f"{p}.id"), "category": ident(r["category"], f"{p}.category", CAT),
            "passed": boolv(r["passed"], f"{p}.passed"), "stop_reason": r.get("reason"),
            **{k: opt(r, k, intv, f"{p}.{k}", 0, 10 ** 7) for k in
               ("turns", "runs", "writes", "failed_edits", "invalid_calls", "unknown_tools", "diff_lines", "gen_tokens")},
            **{k: opt(r, k, num, f"{p}.{k}", 0, 1e7, 3) for k in ("gen_s", "gen_tok_s", "prompt_s", "wall_s")},
            "recovered_after_failing_run": opt(r, "recovered_after_failing_run", boolv, f"{p}.recovered_after_failing_run"),
            "files_changed_count": len(r.get("files_changed", [])),
            "files_outside_solution_count": len(r.get("files_outside_solution", [])),
            "tests_modified_count": len(r.get("tests_modified", [])),
            "tool_calls": {k: intv(tc[k], f"{p}.tool_calls.{k}", 0, 10 ** 6) for k in sorted(tc)},
            "grade": {"passed": opt(g, "passed", boolv, f"{p}.grade.passed"),
                      "returncode": opt(g, "returncode", intv, f"{p}.grade.returncode", -255, 255),
                      "seconds": opt(g, "seconds", num, f"{p}.grade.seconds", 0, 1e6, 3)},
        })
    if len({x["id"] for x in items}) != len(items):
        raise Malformed("results: duplicate item ids")
    return {
        "run_label": None, "run_date": None,
        "result": {"passed": intv(d["passed"], "passed", 0, 10 ** 6), "total": intv(d["n"], "n", 0, 10 ** 6)},
        "generation": {"seed": intv(d["seed"], "seed", -2 ** 31, 2 ** 32),
                       "temperature": num(smp["temperature"], "sampling.temperature", 0, 5, 4),
                       "top_k": intv(smp["top_k"], "sampling.top_k", 0, 10 ** 6),
                       "top_p": num(smp["top_p"], "sampling.top_p", 0, 1, 4)},
        "performance": {"total_gen_tokens": intv(d["gen_tokens"], "gen_tokens", 0, 10 ** 9),
                        "wall_s": num(d["wall_s"], "wall_s", 0, 1e7, 1)},
        "limits": {k: intv(lim[k], f"limits.{k}", 0, 10 ** 9) for k in sorted(A["limits"])},
        "resumed": res,
        "items": items,
    }


def reason_dev(d: dict, c: Ctx) -> dict:
    """reason-dev runner v2: only COMPLETE runs (every problem x every seed, summary consistent with the records)."""
    R = REASON
    tr = c.keys(d["trace"], R["trace"], "trace", R["trace"])
    for k in ("env", "started"):
        c.drop(f"{k} (machine state)")
    seeds, budgets = d["seeds"], d["budgets"]
    if not (isinstance(seeds, list) and seeds and all(isinstance(x, int) and not isinstance(x, bool) for x in seeds)
            and len(set(seeds)) == len(seeds)):
        raise Malformed("seeds: expected distinct integers")
    if not (isinstance(budgets, list) and budgets and all(isinstance(x, int) and not isinstance(x, bool) and 0 < x <= 1 << 20
                                                          for x in budgets) and len(set(budgets)) == len(budgets)):
        raise Malformed("budgets: expected distinct positive integers")
    bkeys = {str(b) for b in budgets}
    if "summary" not in d:
        raise Malformed("no summary: the run is incomplete")
    recs = d["records"]
    if not isinstance(recs, list) or not recs:
        raise Malformed("records: expected a non-empty list")
    items, seen = [], set()
    c.drop("records[].trace (reasoning and answer text)")
    c.drop("records[].budgets.*.answer (answer text)")
    c.drop("records[].trace_timings / budgets.*.timings (per-call timings)")
    for i, r in enumerate(recs):
        p = f"records[{i}]"
        c.keys(r, R["record"], p, R["record"] - {"wall_s"})
        if not isinstance(r["trace"], str):
            raise Malformed(f"{p}.trace: not text")
        c.keys(r["trace_timings"], R["timings"], f"{p}.trace_timings")
        rid = ident(r["id"], f"{p}.id")
        if r["area"] not in R["areas"] or r["tier"] not in R["tiers"] or r["finish_reason"] not in R["finish"]:
            raise UnknownSchema(f"{p}: unknown area, tier or finish_reason value: schema review required")
        if not rid.startswith(f"{r['area']}_{r['tier']}_"):
            raise Malformed(f"{p}.id: does not match its area and tier")
        sd = intv(r["seed"], f"{p}.seed", -2 ** 31, 2 ** 32)
        if sd not in seeds or (rid, sd) in seen:
            raise Malformed(f"{p}: unknown or duplicate (id, seed)")
        seen.add((rid, sd))
        if not isinstance(r["budgets"], dict) or set(r["budgets"]) != bkeys:
            raise Malformed(f"{p}.budgets: keys differ from the run's budgets")
        bout = {}
        for b in sorted(bkeys, key=int):
            e = c.keys(r["budgets"][b], R["budget_entry"], f"{p}.budgets.{b}", {"source", "correct", "premature"})
            if e["source"] not in ("natural", "cut"):
                raise UnknownSchema(f"{p}.budgets.{b}.source: unknown value: schema review required")
            if e["source"] == "cut" and "answer" not in e:
                raise Malformed(f"{p}.budgets.{b}: cut without its answer")
            if "answer" in e and not isinstance(e["answer"], str):
                raise Malformed(f"{p}.budgets.{b}.answer: not text")
            bout[b] = {"source": e["source"], "correct": boolv(e["correct"], f"{p}.budgets.{b}.correct"),
                       "premature": boolv(e["premature"], f"{p}.budgets.{b}.premature")}
        items.append({"id": rid, "area": r["area"], "tier": r["tier"], "seed": sd,
                      "closed": boolv(r["closed"], f"{p}.closed"),
                      "reasoning_tokens": intv(r["think_tokens"], f"{p}.think_tokens", 0, 10 ** 7),
                      "answer_tokens": intv(r["answer_tokens"], f"{p}.answer_tokens", 0, 10 ** 7),
                      "natural_correct": boolv(r["natural_correct"], f"{p}.natural_correct"),
                      "repetition_8": num(r["repetition_8"], f"{p}.repetition_8", 0, 1, 4),
                      "finish_reason": r["finish_reason"], "wall_s": opt(r, "wall_s", num, f"{p}.wall_s", 0, 1e7, 1),
                      "budgets": bout})
        if items[-1]["natural_correct"] and not items[-1]["closed"]:
            raise Malformed(f"{p}: correct without a closed reasoning trace")
    sm = d["summary"]
    accs = {f"acc@{b}" for b in bkeys}
    c.keys(sm, R["summary"] | accs, "summary", R["summary"] | accs)
    ids = sorted({x["id"] for x in items})
    problems = intv(sm["problems"], "summary.problems", 1, 10 ** 5)
    if len(ids) != problems or len(items) != problems * len(seeds) or intv(sm["attempts"], "summary.attempts", 0, 10 ** 6) != len(items):
        raise Malformed("incomplete run: not every problem was attempted with every seed")
    if intv(sm["unclosed"], "summary.unclosed", 0, 10 ** 6) != sum(not x["closed"] for x in items):
        raise Malformed("summary.unclosed inconsistent with the records")
    out_b = {}
    for b in sorted(bkeys, key=int):
        a = c.keys(sm[f"acc@{b}"], R["acc"], f"summary.acc@{b}", R["acc"])
        per = {x["id"]: 0 for x in items}
        for x in items:
            per[x["id"]] += x["budgets"][b]["correct"]
        if not isinstance(a["per_problem"], dict) or a["per_problem"] != per:
            raise Malformed(f"summary.acc@{b}.per_problem inconsistent with the records")
        succ = intv(a["successes"], f"summary.acc@{b}.successes", 0, 10 ** 6)
        if succ != sum(per.values()) or intv(a["of"], f"summary.acc@{b}.of", 1, 10 ** 6) != len(items):
            raise Malformed(f"summary.acc@{b} totals inconsistent")
        if intv(a["premature"], f"summary.acc@{b}.premature", 0, 10 ** 6) != sum(x["budgets"][b]["premature"] for x in items):
            raise Malformed(f"summary.acc@{b}.premature inconsistent")
        cells = {}
        for x in items:
            cl = cells.setdefault(f"{x['area']}/{x['tier']}", [0, 0])
            cl[0] += x["budgets"][b]["correct"]
            cl[1] += 1
        if not isinstance(a["cells"], dict) or {k: list(v) for k, v in a["cells"].items()} != cells:
            raise Malformed(f"summary.acc@{b}.cells inconsistent")
        out_b[b] = {"successes": succ, "of": len(items), "premature": a["premature"],
                    "cells": {k.replace("/", "_"): {"correct": v[0], "of": v[1]} for k, v in sorted(cells.items())}}
    med = lambda k: opt(sm, k, num, f"summary.{k}", 0, 1e7, 1)
    return {
        "run_label": None, "run_date": None,
        "result": {"complete": True, "problems": problems, "attempts": len(items), "unclosed": sm["unclosed"],
                   "budgets": out_b, "median_reasoning_tokens_natural_correct": med("median_think_tokens_natural_correct"),
                   "median_reasoning_tokens_all": med("median_think_tokens_all")},
        "generation": {"temperature": num(tr["temperature"], "trace.temperature", 0, 5, 4),
                       "top_k": intv(tr["top_k"], "trace.top_k", 0, 10 ** 6), "top_p": num(tr["top_p"], "trace.top_p", 0, 1, 4),
                       "seeds": sorted(seeds), "budgets": sorted(budgets)},
        "performance": {"mean_decode_tps": opt(sm, "mean_decode_tps", num, "summary.mean_decode_tps", 0, 1e5, 3),
                        "load_seconds": opt(d, "load_seconds", num, "load_seconds", 0, 1e6, 2)},
        "dataset": {"items_sha256": ident(d["items_sha256"], "items_sha256", HEX64), "split": "dev"},
        "items": items,
    }


# ------------------------------------------------------------------ public schema check
PUBLIC_KEYS = {"schema", "source_schema", "public_run_id", "benchmark", "run_label", "run_date", "model", "result",
               "generation", "performance", "memory_gib", "tools", "hardware", "items", "dataset", "limits", "resumed",
               "sanitization"}
SAFE_STR = re.compile(r"^[A-Za-z0-9 ._:()@+,/-]{0,160}$")


def validate_public(out: dict, c: Ctx) -> None:
    if set(out) - PUBLIC_KEYS or out.get("schema") != PUBLIC_SCHEMA:
        raise Malformed("public output: unexpected top-level structure")

    def walk(o, path):
        if isinstance(o, dict):
            for k, v in o.items():
                if not isinstance(k, str) or not re.match(r"^[a-z0-9_]{1,40}$", k):
                    raise Malformed(f"public output: bad key at {path}")
                walk(v, f"{path}.{k}")
        elif isinstance(o, list):
            for v in o:
                walk(v, f"{path}[]")
        elif isinstance(o, str):
            if not SAFE_STR.match(o) or c.private_word(o) or o.startswith("/") or "/home" in o or ".." in o:
                raise Malformed(f"public output: unsafe string at {path}")
            if "/" in o and path not in ("$.model.id", "$.schema", "$.source_schema"):
                raise Malformed(f"public output: path-like string at {path}")
        elif isinstance(o, float):
            if not math.isfinite(o):
                raise Malformed(f"public output: non-finite number at {path}")
        elif not (o is None or isinstance(o, (bool, int))):
            raise Malformed(f"public output: unexpected type at {path}")
    walk(out, "$")


# ------------------------------------------------------------------ driver
def _no_dupes(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise Malformed("duplicate key in JSON object")
    return dict(pairs)


def _bad_constant(name):
    raise Malformed(f"non-finite number {name} in JSON")


def sanitize(raw: bytes, model_sha256: str | None = None) -> tuple[dict, list[str]]:
    if not raw.strip():
        raise Malformed("empty input")
    if len(raw) > MAX_INPUT:
        raise Malformed("input too large")
    try:
        d = json.loads(raw.decode("utf-8"), object_pairs_hook=_no_dupes, parse_constant=_bad_constant)
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise Malformed(f"not valid JSON ({type(e).__name__})") from None
    if not isinstance(d, dict):
        raise Malformed("top level is not an object")
    c = Ctx()
    src = detect(d)
    if src == "reason_dev/2":
        body = reason_dev(d, c)
        bench = {"id": "reason-dev", "version": "v1", "task_set": "reason-dev-v1"}
    else:
        body = quality(d, c) if src == "bench_quality/1" else refusal(d, c) if src == "bench_refusal/1" \
            else agent(d, c, src.endswith("+resumed"))
        bench = benchmark_of(d["task_set"])
    ins = hashlib.sha256(raw).hexdigest()
    out = {"schema": PUBLIC_SCHEMA, "source_schema": src, "public_run_id": f"{bench['id']}-{ins[:12]}",
           "benchmark": bench, "model": model_of(d.get("model"), c, model_sha256), **body}
    out.update(env_of(d["env"], c))
    out["sanitization"] = {"input_sha256": ins, "tool": "rr1_benchmark_summary.py",
                           "excluded_fields": len(c.excluded)}
    validate_public(out, c)
    return out, sorted(c.excluded)


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    if not a or a[0].startswith("-"):
        print(__doc__.strip().splitlines()[-3], file=sys.stderr)
        return 2
    src, opts = Path(a[0]), {}
    rest = a[1:]
    try:
        while rest:
            k = rest.pop(0)
            if k == "--stdout":
                opts[k] = True
            elif k in ("--model-sha256", "--out", "--private-dir"):
                opts[k] = rest.pop(0)
            else:
                raise IndexError
    except IndexError:
        print("usage error", file=sys.stderr)
        return 2
    try:
        with open(src, "rb") as f:                 # read only; the source is never modified
            raw = f.read(MAX_INPUT + 1)
        out, excluded = sanitize(raw, opts.get("--model-sha256"))
    except UnknownSchema as e:
        print(f"REFUSED (unknown raw schema, nothing published): {e}", file=sys.stderr)
        return 3
    except (Malformed, OSError) as e:
        print(f"REFUSED (malformed input, nothing published): {e}", file=sys.stderr)
        return 4
    text = (json.dumps(out, indent=1, sort_keys=False) + "\n").encode()
    report = {"input_sha256": out["sanitization"]["input_sha256"], "output_sha256": hashlib.sha256(text).hexdigest(),
              "source_schema": out["source_schema"], "public_run_id": out["public_run_id"], "excluded_fields": excluded}
    try:
        if "--out" in opts:
            d = Path(os.path.abspath(opts["--out"]))
            if PUBLIC_ROOT.resolve() not in d.resolve().parents:
                raise qwse_private.RecordError(f"public output must be under {PUBLIC_ROOT}")
            d.mkdir(parents=True, exist_ok=True)
            qwse_private.write_record(d, "summary.json", text, mode=0o644)
        if "--private-dir" in opts:
            pd = qwse_private.check_dir(opts["--private-dir"])
            qwse_private.write_record(pd, f"{out['public_run_id']}.sanitization.json",
                                      (json.dumps(report, indent=1) + "\n").encode())
    except (qwse_private.RecordError, OSError) as e:
        print(f"REFUSED (output not written): {e}", file=sys.stderr)
        return 5
    if "--stdout" in opts:
        sys.stdout.write(text.decode())
    print(json.dumps({k: v for k, v in report.items() if k != "excluded_fields"} | {"excluded_count": len(excluded)}),
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
