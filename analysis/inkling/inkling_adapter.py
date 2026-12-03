#!/usr/bin/env python3
"""Chat-template adapter: runs Inkling-2-Mini (external model) under the frozen QWSE harnesses without changing them.

The harnesses write Qwen ChatML prompts and send them as raw continuations; with a model path ending in .jns they
start `$QWSE_JANAS_SERVER <model> --port P --ctx C ...` and call its /v1/completions (benchmarks/harness/common.py).
This script stands in for janas-server: it starts Inkling's own llama-server (the configuration of
~/Programmi/inkling/run_inkling.sh: unsloth UD-IQ3_XXS + the uncensored LoRA, CPU, 8 threads) on port P+1, splits the
ChatML prompt back into chat messages, and sends them to /v1/chat/completions, so Inkling sees its own chat template.
Sampling (temperature, top_p, top_k, seed), max tokens and stops are passed through unchanged.

  QWSE_JANAS_SERVER=analysis/inkling/inkling_adapter.py python benchmarks/harness/bench_quality.py --model analysis/inkling/inkling.jns ...

Differences from a Qwen run, recorded in every response's usage.adapter: Inkling's own template (not ChatML), the
assistant prefill of the ChatML prompt (e.g. an empty think block) is not sent, the Qwen-style tool protocol written in
the prompt (<tools>, <tool_call>, <tool_response>) is translated to Inkling's native tool calls and back, Inkling runs with reasoning effort
"none" (its template's default is 0.9; the Qwen models run these suites without thinking), and any reasoning it still
produces is not part of the returned text. A first code-hard attempt at the default effort spent all 4096 tokens on
reasoning and returned empty answers (kept as results/t1_inkling_code_hard/*_effort-default-aborted).
"""
from __future__ import annotations

import json
import os
import re
import signal
import subprocess
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import requests

BIN = Path.home() / "Programmi/llama.cpp-inkling/build/bin/llama-server"
MODEL = Path.home() / "Modelli/gguf/inkling/Inkling-2-Mini-UD-IQ3_XXS.gguf"
LORA = Path.home() / "Modelli/lora/Inkling-2-Mini-Uncensored-LoRA.gguf"
EFFORT = os.environ.get("QWSE_INKLING_EFFORT", "none")
TURN = re.compile(r"<\|im_start\|>(system|user|assistant)\n(.*?)(?:<\|im_end\|>\n?|$)", re.S)


TOOLS_BLOCK = re.compile(r"<tools>\n(.*?)\n</tools>", re.S)
CALL = re.compile(r"<tool_call>\s*(.*?)\s*</tool_call>", re.S)
RESP = re.compile(r"<tool_response>\n?(.*?)\n?</tool_response>", re.S)


def to_messages(prompt: str) -> tuple[list[dict], str, list]:
    """ChatML prompt of the harness -> Inkling chat messages, with the Qwen-style tool protocol translated:
    the <tools> block in the system prompt becomes real tool declarations, <tool_call> blocks in assistant turns become
    structured tool calls, and <tool_response> blocks in user turns become tool messages (matched in order)."""
    turns = TURN.findall(prompt)
    prefill = ""
    if turns and turns[-1][0] == "assistant" and not prompt.rstrip().endswith("<|im_end|>"):
        prefill = turns.pop()[1]
    msgs, tools, pending, n = [], [], [], 0
    for role, content in turns:
        if role == "system":
            blocks = TOOLS_BLOCK.findall(content)
            if blocks:
                tools = [json.loads(l) for l in blocks[-1].splitlines() if l.strip()]
                cut = content.find("# Tools") if "# Tools" in content else content.find("You are provided with function signatures")
                content = content[:cut].strip() if cut > 0 else content
            msgs.append({"role": "system", "content": content})
        elif role == "assistant":
            calls = []
            for raw in CALL.findall(content):
                try:
                    c = json.loads(raw)
                except ValueError:
                    continue
                n += 1
                calls.append({"id": f"call_{n}", "type": "function",
                              "function": {"name": c.get("name", ""), "arguments": json.dumps(c.get("arguments", {}), ensure_ascii=False)}})
            text = CALL.sub("", content).strip()
            m = {"role": "assistant", "content": text}
            if calls:
                m["tool_calls"] = calls
            msgs.append(m)
            pending = [c["id"] for c in calls]
        else:
            resps = RESP.findall(content)
            if resps:
                for r in resps:
                    msgs.append({"role": "tool", "tool_call_id": pending.pop(0) if pending else f"call_{n}", "content": r})
                rest = RESP.sub("", content).strip()
                if rest:
                    msgs.append({"role": "user", "content": rest})
            else:
                msgs.append({"role": "user", "content": content})
    return msgs, prefill, tools


def from_message(m: dict) -> str:
    """Inkling's reply -> the harness's text: content followed by each tool call as a Qwen-style <tool_call> block."""
    out = (m.get("content") or "").strip()
    for c in m.get("tool_calls") or []:
        f = c.get("function", {})
        try:
            args = json.loads(f.get("arguments") or "{}")
        except ValueError:
            args = f.get("arguments")
        out += ("\n" if out else "") + "<tool_call>\n" + json.dumps({"name": f.get("name"), "arguments": args}, ensure_ascii=False) + "\n</tool_call>"
    return out


def main() -> int:
    a = sys.argv[1:]
    port = int(a[a.index("--port") + 1]); ctx = int(a[a.index("--ctx") + 1]) if "--ctx" in a else 32768
    back = port + 1
    log = open(Path(os.environ.get("QWSE_INKLING_LOG", "/dev/null")), "a")
    cmd = [str(BIN), "-m", str(MODEL), "--lora", str(LORA), "--jinja", "-c", str(ctx), "-np", "1", "-t", "8",
           "-fa", "on", "-ctk", "q8_0", "-ctv", "q8_0", "--cache-ram", "0", "--host", "127.0.0.1", "--port", str(back)]
    env = {k: v for k, v in os.environ.items() if k != "LD_LIBRARY_PATH"}
    # the previous run's server may still be shutting down on the same port: wait until the port is free, so the
    # health check below cannot be answered by a dying server (agent-dev of 2026-12-02 failed that way)
    import socket
    # a backend orphaned by a killed adapter keeps the port for ever (agent-dev seed 2 of 2026-12-03 failed so):
    # stop any llama-server still serving this backend port before waiting
    left = subprocess.run(["pgrep", "-f", f"llama-server .*--port {back}( |$)"], capture_output=True, text=True).stdout.split()
    for pid in left:
        try:
            os.kill(int(pid), signal.SIGTERM)
        except (OSError, ValueError):
            pass
    for _ in range(240):
        try:
            socket.create_connection(("127.0.0.1", back), timeout=1).close()
            time.sleep(0.5)
        except OSError:
            break
    else:
        print(f"port {back} still busy", file=sys.stderr); return 1
    def die_with_parent():  # the backend gets SIGTERM if the adapter is killed, so it never outlives it
        import ctypes
        ctypes.CDLL("libc.so.6").prctl(1, signal.SIGTERM)  # PR_SET_PDEATHSIG
    proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env, preexec_fn=die_with_parent)
    signal.signal(signal.SIGTERM, lambda *_: (proc.terminate(), sys.exit(0)))
    t0 = time.time()
    while True:
        if proc.poll() is not None:
            print("inkling server exited", file=sys.stderr); return 1
        try:
            if requests.get(f"http://127.0.0.1:{back}/health", timeout=2).json().get("status") == "ok":
                time.sleep(1)
                if proc.poll() is None:          # healthy and still ours
                    break
                print("inkling server exited", file=sys.stderr); return 1
        except (requests.RequestException, ValueError):
            pass
        if time.time() - t0 > 900:
            proc.terminate(); return 1
        time.sleep(0.5)

    class H(BaseHTTPRequestHandler):
        def log_message(self, *x):
            pass

        def send(self, code, obj):
            b = json.dumps(obj).encode()
            self.send_response(code); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

        def do_GET(self):
            if self.path.startswith("/v1/models"):
                return self.send(200, {"object": "list", "data": [{"id": "qwse", "object": "model"}]})
            self.send(404, {"error": "not found"})

        def do_POST(self):
            if not self.path.startswith("/v1/completions"):
                return self.send(404, {"error": "not found"})
            req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            msgs, prefill, tools = to_messages(req["prompt"])
            body = {"messages": msgs, "max_tokens": req.get("max_tokens"), "temperature": req.get("temperature", 0),
                    "top_p": req.get("top_p", 1.0), "top_k": req.get("top_k", 0), "seed": req.get("seed", 42),
                    "stop": [s for s in req.get("stop") or [] if "im_" not in s] or None, "cache_prompt": True,
                    # Inkling's template defaults to reasoning effort 0.9; the QWSE suites run the Qwen models without
                    # thinking, so Inkling runs with effort "none" (QWSE_INKLING_EFFORT overrides)
                    "chat_template_kwargs": {"reasoning_effort": EFFORT}}
            if tools:
                body["tools"] = tools
            t = time.perf_counter()
            try:
                r = requests.post(f"http://127.0.0.1:{back}/v1/chat/completions", json=body, timeout=7200)
                r.raise_for_status()
            except requests.RequestException as e:
                return self.send(500, {"error": str(e)})
            d = r.json(); wall = time.perf_counter() - t
            ch = d["choices"][0]; u = d.get("usage", {}); tm = d.get("timings", {})
            u["janas"] = {"output_seconds": (tm.get("predicted_ms") or wall * 1000) / 1000,
                          "input_seconds": (tm.get("prompt_ms") or 0) / 1000}
            u["adapter"] = {"model": "Inkling-2-Mini UD-IQ3_XXS + uncensored LoRA", "template": "Inkling's own (jinja)",
                            "dropped_prefill_chars": len(prefill), "messages": len(msgs),
                            "reasoning_effort": EFFORT, "tools": len(tools)}
            text = from_message(ch["message"])
            self.send(200, {"choices": [{"text": text, "finish_reason": ch.get("finish_reason")}], "usage": u})

    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    try:
        srv.serve_forever()
    finally:
        proc.terminate()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
