"""Shared helpers for QWSE benchmarks: server lifecycle, system probes, prompt format."""

from __future__ import annotations

import json
import os
import platform
import signal
import subprocess
import time
from pathlib import Path

import psutil
import requests

ROOT = Path(__file__).resolve().parents[2]
SERVER_SCRIPT = ROOT / "scripts" / "run_llama_server.sh"
# Phase 3 (2026-11-14): a model file ending in .jns runs on the user's Janas engine (janas-server, CPU, experts
# streamed from SSD) instead of llama-server. Same prompts and sampling; the response is mapped to llama-server's.
JANAS_SERVER = Path(os.environ.get("QWSE_JANAS_SERVER", Path.home() / "janas/bin/x86_64-linux/janas-server"))
JANAS_ARGS = os.environ.get("QWSE_JANAS_ARGS", "--quality high --no-store --keep 2").split()
GTT_USED = Path("/sys/class/drm/card1/device/mem_info_gtt_used")
VRAM_USED = Path("/sys/class/drm/card1/device/mem_info_vram_used")
OLLAMA_URL = "http://127.0.0.1:11434"


def chatml(user: str, system: str | None = None, think: bool = False) -> str:
    """Build a Qwen3 ChatML prompt. With think=False the empty think block disables reasoning,
    exactly like Qwen3's official template does for enable_thinking=False."""
    parts = []
    if system:
        parts.append(f"<|im_start|>system\n{system}<|im_end|>\n")
    parts.append(f"<|im_start|>user\n{user}<|im_end|>\n<|im_start|>assistant\n")
    if not think:
        parts.append("<think>\n\n</think>\n\n")
    return "".join(parts)


def read_int(path: Path) -> int | None:
    try:
        return int(path.read_text().strip())
    except OSError:
        return None


def system_snapshot() -> dict:
    vm = psutil.virtual_memory()
    sw = psutil.swap_memory()
    return {
        "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "mem_total": vm.total,
        "mem_available": vm.available,
        "swap_used": sw.used,
        "gtt_used": read_int(GTT_USED),
        "vram_used": read_int(VRAM_USED),
        "load_avg": os.getloadavg(),
        "cpu_freq_mhz": psutil.cpu_freq().current if psutil.cpu_freq() else None,
        "ac_online": read_int(next(Path("/sys/class/power_supply").glob("AC*/online"), Path("/nonexistent"))),
        "governor": Path("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor").read_text().strip(),
    }


def environment_info() -> dict:
    def cmd(*a: str) -> str:
        try:
            return subprocess.run(a, capture_output=True, text=True, timeout=10).stdout.strip()
        except Exception as exc:  # noqa: BLE001 - best effort probe
            return f"<{exc}>"

    return {
        "kernel": platform.release(),
        "ollama_version": cmd("ollama", "--version"),
        "llama_server_version": cmd("/usr/lib/ollama/llama-server", "--version") or "see stderr",
        "cpu": cmd("sh", "-c", "lscpu | grep 'Model name' | cut -d: -f2").strip(),
        "python": platform.python_version(),
    }


def ollama_loaded() -> list[str]:
    try:
        r = requests.get(f"{OLLAMA_URL}/api/ps", timeout=5)
        return [m["name"] for m in r.json().get("models", [])]
    except requests.RequestException:
        return []


def ollama_stop_all() -> None:
    for name in ollama_loaded():
        subprocess.run(["ollama", "stop", name], check=False)
    for _ in range(30):
        if not ollama_loaded():
            return
        time.sleep(1)
    raise RuntimeError("Ollama did not unload its models")


class LlamaServer:
    """Context manager running the Ollama-bundled llama-server on a GGUF file."""

    def __init__(self, model: Path, port: int = 18080, ngl: str = "auto", ctx: int = 32768,
                 extra: list[str] | None = None, log_path: Path | None = None):
        self.model, self.port, self.ngl, self.ctx = Path(model), port, str(ngl), ctx
        self.extra = extra or []
        self.log_path = log_path or ROOT / "logs" / f"llama_server_{port}.log"
        self.proc: subprocess.Popen | None = None
        self.load_seconds: float | None = None
        self.url = f"http://127.0.0.1:{port}"

    def __enter__(self) -> "LlamaServer":
        ollama_stop_all()
        self.idle_snapshot = system_snapshot()
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        log = open(self.log_path, "w")
        env = {k: v for k, v in os.environ.items() if k != "LD_LIBRARY_PATH"}
        t0 = time.perf_counter()
        self.janas = self.model.suffix == ".jns"
        if self.janas:
            cmd = [str(JANAS_SERVER), str(self.model), "--port", str(self.port), "--ctx", str(self.ctx),
                   "--name", "qwse", *JANAS_ARGS, *self.extra]
        else:
            cmd = [str(SERVER_SCRIPT), str(self.model), str(self.port), self.ngl, str(self.ctx), *self.extra]
        log.write(" ".join(cmd) + "\n")
        log.flush()
        self.proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env, start_new_session=True)
        while True:
            if self.proc.poll() is not None:
                raise RuntimeError(f"server exited, see {self.log_path}")
            try:
                if self.janas:
                    if requests.get(f"{self.url}/v1/models", timeout=2).status_code == 200:
                        break
                elif requests.get(f"{self.url}/health", timeout=2).json().get("status") == "ok":
                    break
            except (requests.RequestException, ValueError):
                pass
            if time.perf_counter() - t0 > 600:
                raise TimeoutError("llama-server did not become healthy in 600 s")
            time.sleep(0.25)
        self.load_seconds = time.perf_counter() - t0
        self.loaded_snapshot = system_snapshot()
        return self

    def process_memory(self) -> dict:
        p = psutil.Process(self.proc.pid)
        procs = [p, *p.children(recursive=True)]
        rss = sum(x.memory_info().rss for x in procs)
        try:
            full = [x.memory_full_info() for x in procs]
            uss = sum(f.uss for f in full)
            swap = sum(getattr(f, "swap", 0) for f in full)
        except psutil.AccessDenied:
            uss = swap = None
        return {"rss": rss, "uss": uss, "swap": swap, "gtt_used": read_int(GTT_USED)}

    def complete(self, prompt: str, n_predict: int, temperature: float = 0.0, seed: int = 42,
                 timeout: int = 1800, **kw) -> dict:
        body = {"prompt": prompt, "n_predict": n_predict, "temperature": temperature, "seed": seed,
                "cache_prompt": False, "top_k": kw.pop("top_k", 20), "top_p": kw.pop("top_p", 0.95),
                "repeat_penalty": 1.0, "stop": ["<|im_end|>", "<|im_start|>"], **kw}
        if getattr(self, "janas", False):
            return self._complete_janas(body, timeout)
        r = requests.post(f"{self.url}/completion", json=body, timeout=timeout)
        r.raise_for_status()
        return r.json()

    def _complete_janas(self, body: dict, timeout: int) -> dict:
        """Raw continuation through Janas's /v1/completions, returned in llama-server's shape."""
        req = {"model": "qwse", "prompt": body["prompt"], "max_tokens": body["n_predict"],
               "temperature": body["temperature"], "top_p": body["top_p"], "top_k": body["top_k"],
               "seed": body["seed"], "stop": body["stop"]}
        t0 = time.perf_counter()
        r = requests.post(f"{self.url}/v1/completions", json=req, timeout=timeout)
        r.raise_for_status()
        wall = time.perf_counter() - t0
        d = r.json()
        ch = d["choices"][0]
        u = d.get("usage", {})
        j = u.get("janas", {})
        n_out, n_in = u.get("completion_tokens", 0), u.get("prompt_tokens", 0)
        cached = (u.get("prompt_tokens_details") or {}).get("cached_tokens", 0) or 0
        out_s = j.get("output_seconds") or max(wall - (j.get("input_seconds") or 0.0), 1e-9)
        in_s = j.get("input_seconds") or 0.0
        n_read = max(n_in - cached, 0)
        return {"content": ch.get("text", ""),
                "stop_type": "limit" if ch.get("finish_reason") == "length" else "eos",
                "tokens_cached": cached, "tokens_evaluated": n_in,
                "timings": {"predicted_n": n_out, "predicted_ms": out_s * 1000,
                            "predicted_per_second": n_out / out_s if out_s else 0.0,
                            "prompt_n": n_read, "prompt_ms": in_s * 1000,
                            "prompt_per_second": n_read / in_s if in_s else 0.0},
                "janas_usage": u}

    def __exit__(self, *exc) -> None:
        if self.proc and self.proc.poll() is None:
            os.killpg(self.proc.pid, signal.SIGTERM)
            try:
                self.proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                os.killpg(self.proc.pid, signal.SIGKILL)


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False))
