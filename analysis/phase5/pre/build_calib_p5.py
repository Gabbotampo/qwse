"""P5-PRE calibration selections (calib-p5-v1), built only from the existing calib-v1 corpora (unchanged).

Sets: coding, agentic, tool_use (deterministic extraction from the agentic episodes), long_context (deterministic
concatenations), reasoning (no existing corpus: empty, reported). Every source corpus is checked against its
calib-v1 manifest sha256. Contamination check: every 13-word window and, for code, every 40-character window of
the DEV items of agent-dev-24, agent-dev-v1, code-hard (DEV seed), reason-dev (DEV seed), ctx32k-dev-v1/v2,
HumanEval DEV and zh-dev is looked up in every selection. Held-out files are never opened: any path under
benchmarks/sealed raises.

  python build_calib_p5.py OUT_DIR
"""
from __future__ import annotations

import builtins
import hashlib
import importlib.util
import io
import json
import re
import socket
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CAL = ROOT / "phase4/corpora/calib-v1"
CODING = ["code_py", "code_c_cpp", "code_rs", "code_ts_js", "code_bash", "repo_multifile"]
SEALED = str(ROOT / "benchmarks/sealed")
# deterministic boilerplate removal (v2): lines that only carry generic Python boilerplate shared by chance with DEV
# items (traceback caret markers; the unittest entry point). Found by the 40-character code-window check in v1.
BOILERPLATE = [re.compile(r"^\s*\^{3,}\s*$"), re.compile(r'^\s*if __name__ == ["\']__main__["\']:\s*$'),
               re.compile(r"^\s*unittest\.main\(\)\s*$")]


def clean(text: str) -> tuple[str, int]:
    keep, dropped = [], 0
    for line in text.split("\n"):
        if any(r.match(line) for r in BOILERPLATE):
            dropped += 1
        else:
            keep.append(line)
    out = "\n".join(keep)
    dropped += len(re.findall(r"\^{3,}", out))          # caret runs inside escaped tool responses
    return re.sub(r"\^{3,}", "", out), dropped
OPENED_SEALED = []


def _guard():
    real_open, real_io = builtins.open, io.open

    def guarded(file, *a, **k):
        if isinstance(file, (str, Path)) and SEALED in str(Path(file).resolve()):
            OPENED_SEALED.append(str(file))
            raise PermissionError(f"held-out access refused: {file}")
        return real_io(file, *a, **k)
    builtins.open = io.open = guarded

    def no_net(*a, **k):
        raise OSError("no network")
    socket.getaddrinfo = no_net


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def load(path: Path, name: str):
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from strings(v)
    elif isinstance(x, (list, tuple)):
        for v in x:
            yield from strings(v)


def word_windows(text, n=13):
    w = re.findall(r"\w+", text.lower())
    return {" ".join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}


def char_windows(text, n=40):
    t = re.sub(r"\s+", "", text)
    return {t[i:i + n] for i in range(max(0, len(t) - n + 1))}


def dev_texts():
    srcs = {}
    srcs["agent-dev-24"] = list(strings(load(ROOT / "benchmarks/agent/tasks_dev24.py", "tasks_dev24").TASKS))
    srcs["agent-dev-v1"] = list(strings(load(ROOT / "benchmarks/agent/tasks_dev.py", "tasks_dev").TASKS))
    srcs["code-hard-dev"] = list(strings(load(ROOT / "benchmarks/tasks/code_hard.py", "code_hard").TASKS))
    rd = load(ROOT / "benchmarks/tasks/reason_dev.py", "reason_dev")
    srcs["reason-dev-dev"] = list(strings(rd.build(rd.DEV_SEED)))
    srcs["ctx32k-dev-v1"] = list(strings(load(ROOT / "benchmarks/tasks/ctx32k_dev.py", "ctx32k_dev").TASKS))
    srcs["ctx32k-dev-v2"] = list(strings(load(ROOT / "benchmarks/tasks/ctx32k_dev_v2.py", "ctx32k_dev_v2").TASKS))
    srcs["humaneval-dev"] = list(strings(load(ROOT / "benchmarks/tasks/humaneval_dev.py", "humaneval_dev").TASKS))
    srcs["zh-dev"] = list(strings(load(ROOT / "benchmarks/tasks/zh_dev.py", "zh_dev").TASKS))
    return srcs


def main(out):
    _guard()
    out = Path(out)
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    man = json.loads((CAL / "manifest.json").read_text())
    prov = json.loads((CAL / "PROVENANCE.json").read_text())
    corpora, dropped = {}, {}
    for name in CODING + ["tools"]:
        b = (CAL / f"{name}.txt").read_bytes()
        assert sha(b) == man["categories"][name]["sha256"], f"{name} differs from its calib-v1 manifest"
        corpora[name], dropped[name] = clean(b.decode("utf-8"))
    sel = {}
    sel["coding"] = [(n, corpora[n]) for n in CODING]
    sel["agentic"] = [("tools", corpora["tools"])]
    # tool use: every <tool_call>…</tool_call> and <tool_response>…</tool_response> block, in order (deterministic)
    blocks = re.findall(r"<tool_call>.*?</tool_call>|<tool_response>.*?</tool_response>", corpora["tools"], re.S)
    sel["tool_use"] = [("tools:tool_blocks", "\n".join(blocks))]
    sel["long_context"] = [("long_ctx_01 = code_py + code_c_cpp", corpora["code_py"] + "\n\n" + corpora["code_c_cpp"]),
                           ("long_ctx_02 = code_rs + code_ts_js", corpora["code_rs"] + "\n\n" + corpora["code_ts_js"]),
                           ("long_ctx_03 = repo_multifile + code_bash", corpora["repo_multifile"] + "\n\n" + corpora["code_bash"])]
    sel["reasoning"] = []
    dev = dev_texts()
    dev_w = {k: set().union(*(word_windows(t) for t in v)) if v else set() for k, v in dev.items()}
    dev_c = {k: set().union(*(char_windows(t) for t in v)) if v else set() for k, v in dev.items()}
    report = {"set": "calib-p5-v3", "built_from": "calib-v1 (unchanged)", "sources_sha256": {n: man["categories"][n]["sha256"] for n in corpora},
              "dev_suites_checked": {k: len(v) for k, v in dev.items()}, "sealed_opened": OPENED_SEALED,
              "boilerplate_lines_dropped": dropped, "sets": {}}
    for cat, items in sel.items():
        report["sets"][cat] = []
        for label, text in items:
            ww, cw = word_windows(text), char_windows(text)
            hits = {k: len(ww & dev_w[k]) + len(cw & dev_c[k]) for k in dev}
            fn = re.sub(r"[^a-z0-9]+", "_", label.lower()).strip("_") + ".txt"
            (out / f"{cat}__{fn}").write_text(text, encoding="utf-8")
            report["sets"][cat].append({"label": label, "file": f"{cat}__{fn}", "chars": len(text), "sha256": sha(text.encode()),
                                        "dev_window_hits": hits, "clean": not any(hits.values())})
    report["provenance_categories"] = {n: prov["corpora"].get(n, {}).get("contamination_checks") for n in corpora}
    (out / "calib_p5_manifest.json").write_text(json.dumps(report, indent=1))
    for f in out.iterdir():
        f.chmod(0o600)
    print(json.dumps({c: [(x["label"], x["chars"], x["clean"], {k: v for k, v in x["dev_window_hits"].items() if v}) for x in v]
                      for c, v in report["sets"].items()} | {"dev": report["dev_suites_checked"], "sealed_opened": OPENED_SEALED}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
