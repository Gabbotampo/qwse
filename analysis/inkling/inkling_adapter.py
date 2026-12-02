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
assistant prefill of the ChatML prompt (e.g. an empty think block) is not sent, and Inkling's reasoning, if any, is not
part of the returned text.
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
TURN = re.compile(r"<\|im_start\|>(system|user|assistant)\n(.*?)(?:<\|im_end\|>\n?|$)", re.S)


def to_messages(prompt: str) -> tuple[list[dict], str]:
    msgs = [{"role": r, "content": c} for r, c in TURN.findall(prompt)]
    prefill = ""
    if msgs and msgs[-1]["role"] == "assistant" and not prompt.rstrip().endswith("<|im_end|>"):
        prefill = msgs.pop()["content"]           # the open assistant turn the harness continues
    return msgs, prefill


def main() -> int:
    a = sys.argv[1:]
    port = int(a[a.index("--port") + 1]); ctx = int(a[a.index("--ctx") + 1]) if "--ctx" in a else 32768
    back = port + 1
    log = open(Path(os.environ.get("QWSE_INKLING_LOG", "/dev/null")), "a")
    cmd = [str(BIN), "-m", str(MODEL), "--lora", str(LORA), "--jinja", "-c", str(ctx), "-np", "1", "-t", "8",
           "-fa", "on", "-ctk", "q8_0", "-ctv", "q8_0", "--cache-ram", "0", "--host", "127.0.0.1", "--port", str(back)]
    env = {k: v for k, v in os.environ.items() if k != "LD_LIBRARY_PATH"}
    proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env)
    signal.signal(signal.SIGTERM, lambda *_: (proc.terminate(), sys.exit(0)))
    t0 = time.time()
    while True:
        if proc.poll() is not None:
            print("inkling server exited", file=sys.stderr); return 1
        try:
            if requests.get(f"http://127.0.0.1:{back}/health", timeout=2).json().get("status") == "ok":
                break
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
            msgs, prefill = to_messages(req["prompt"])
            body = {"messages": msgs, "max_tokens": req.get("max_tokens"), "temperature": req.get("temperature", 0),
                    "top_p": req.get("top_p", 1.0), "top_k": req.get("top_k", 0), "seed": req.get("seed", 42),
                    "stop": [s for s in req.get("stop") or [] if "im_" not in s] or None, "cache_prompt": True}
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
                            "dropped_prefill_chars": len(prefill), "messages": len(msgs)}
            text = ch["message"].get("content") or ""
            self.send(200, {"choices": [{"text": text, "finish_reason": ch.get("finish_reason")}], "usage": u})

    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    try:
        srv.serve_forever()
    finally:
        proc.terminate()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
