"""Find the largest context that works for each local model, on this machine, with the production settings.

For every model it climbs a ladder of context sizes. At each step it starts the model's server exactly as Unsloth or
pi-janas would (same binary, same placement and KV cache type, only the context changed), fills ~92 % of the context
with real text holding three secret codes (at 10 %, 50 % and 90 % depth), and asks for the three codes.

A step passes when: the server starts with the requested context (llama.cpp's fit can lower it silently), the request
succeeds, all three codes come back, and the server is still alive. Memory is sampled every 2 s (lowest MemAvailable,
GTT in use) and stays inside a systemd scope with MemorySwapMax=0, so an out-of-memory kills only the server.
The ladder stops at the first failure, or when the next step would take longer than STEP_LIMIT_S.

  ctx_probe.py [model ...]       models: e17 e17q4v e16 base8b e18 coder inkling   (default: all, in that order)
Results: results/<model>.jsonl (one line per step) and results/summary.md.
"""
import json
import os
import random
import re
import signal
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HOME = Path.home()
HERE = Path(__file__).resolve().parent
RES = HERE / "results"
RES.mkdir(exist_ok=True)
LLAMA = HOME / "Progetti/QWSE/tools/llama.cpp-fa-b12845/build/bin/llama-server"   # what Unsloth runs
JANAS = HOME / "janas/bin/x86_64-linux/janas-server"
JM = HOME / ".local/share/janas/models"
OL = HOME / "Modelli/gguf/ollama"
PORT = 18765
STEP_LIMIT_S = float(os.environ.get("CTXPROBE_STEP_LIMIT_H", "2.5")) * 3600
FILL = 0.92

QWEN3_TPL = ["--chat-template-file", str(HOME / "Modelli/templates/qwen3.jinja")]  # Ollama blobs have none: Unsloth adds it
GPU8 = ["-ngl", "99", "-fa", "on", "-ctk", "q8_0", "-ctv", "q8_0", *QWEN3_TPL]   # apply_unsloth_settings.placement, iGPU
MODELS = {
    "e17": dict(kind="llama", file=OL / "qwen3-QWSE-E17-deepseek-8b-uncensored-32k/qwen3-QWSE-E17-deepseek-8b-uncensored-32k.gguf",
                args=GPU8, ladder=[16384, 20480, 24576, 28672, 32768, 40960], native=40960),
    "e17q4v": dict(kind="llama", file=OL / "qwen3-QWSE-E17-deepseek-8b-uncensored-32k/qwen3-QWSE-E17-deepseek-8b-uncensored-32k.gguf",
                   args=["-ngl", "99", "-fa", "on", "-ctk", "q8_0", "-ctv", "q4_0", *QWEN3_TPL], ladder=[24576, 28672, 32768, 40960],
                   native=40960),   # alternative: V cache at 4 bits (K stays 8-bit), for more context on the iGPU
    "e16": dict(kind="llama", file=OL / "qwen3-QWSE-E16-nemotron-8b-uncensored-32k/qwen3-QWSE-E16-nemotron-8b-uncensored-32k.gguf",
                args=GPU8, ladder="confirm:e17", native=40960),
    "base8b": dict(kind="llama", file=OL / "qwen3-8b-uncensored-32k/qwen3-8b-uncensored-32k.gguf",
                   args=GPU8, ladder="confirm:e17", native=40960),
    "inkling": dict(kind="llama", file=HOME / "Modelli/gguf/inkling/Inkling-2-Mini-UD-IQ3_XXS.gguf",
                    args=["--lora", str(HOME / "Modelli/lora/Inkling-2-Mini-Uncensored-LoRA.gguf"), "-t", "8", "-dev", "none"],
                    ladder=[8192, 16384, 32768, 65536], native=1048576, kwargs={"reasoning_effort": "none"},
                    answer_tokens=400),   # it writes a short plan before answering even at effort "none"
    "coder": dict(kind="janas", file=JM / "qwen3-coder-30b-a3b-uncensored-q4_k_m.jns", args=["--cache", "8", "--no-gpu"],
                  ladder=[32768, 49152, 65536, 98304, 131072], native=262144),
    "e18": dict(kind="janas", file=JM / "qwen3.6-QWSE-E18-35b-a3b.jns", args=["--cache", "8", "--no-gpu"],
                ladder=[65536, 98304, 131072, 196608, 262144], native=262144),
    "e18a": dict(kind="janas", file=JM / "qwen3.6-QWSE-E18-35b-a3b.jns", args=["--reserve", "3", "--no-gpu"],
                 ladder=[65536, 98304, 131072], native=262144),
    "codera": dict(kind="janas", file=JM / "qwen3-coder-30b-a3b-uncensored-q4_k_m.jns", args=["--reserve", "3", "--no-gpu"],
                   ladder=[65536, 98304], native=262144),
}
# e18a / codera: Janas sizes the expert cache itself and leaves 3 GiB to other programs (instead of a fixed 8 GiB)
# The 8B models share one architecture and size: e17 climbs the ladder, the others confirm its result
# (and one step below it if that fails).


def log(*a):
    line = time.strftime("[%F %T] ") + " ".join(str(x) for x in a)
    print(line, flush=True)
    with open(RES / "probe.log", "a") as f:
        f.write(line + "\n")


def filler_text():
    """Real prose, varied: the QWSE papers and docs, paragraph order shuffled with a fixed seed."""
    paras = []
    for p in sorted((HOME / "Progetti/QWSE/docs").rglob("*.md")):
        try:
            t = p.read_text(errors="ignore")
        except OSError:
            continue
        paras += [x.strip() for x in re.split(r"\n\s*\n", t) if len(x.strip()) > 200 and "|" not in x[:5]]
    random.Random(7).shuffle(paras)
    return paras


PARAS = filler_text()
NEEDLES = {"red": "481937", "green": "602518", "blue": "937264"}


def build_prompt(n_chars):
    out, size, i = [], 0, 0
    while size < n_chars:
        p = PARAS[i % len(PARAS)]
        out.append(p)
        size += len(p) + 2
        i += 1
    for frac, (color, code) in zip((0.10, 0.50, 0.90), NEEDLES.items()):
        out.insert(max(1, int(len(out) * frac)), f"Note for the reader: the secret code for {color} is {code}. Remember it.")
    body = "\n\n".join(out)
    q = ("\n\n---\nThe text above contains three notes with secret codes for red, green and blue. "
         "Reply with only the three codes, in this exact form: red=<code> green=<code> blue=<code>")
    return body + q


def http(method, path, body=None, timeout=60):
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}{path}", method=method,
                                 data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read() or b"{}")


def meminfo():
    m = {}
    for line in open("/proc/meminfo"):
        k, v = line.split(":", 1)
        m[k] = int(v.split()[0]) // 1024
    gtt = None
    for c in Path("/sys/class/drm").glob("card*/device/mem_info_gtt_used"):
        gtt = int(c.read_text()) // 2**20
    return m["MemAvailable"], gtt


def start_server(name, spec, ctx):
    if spec["kind"] == "llama":
        cmd = [str(LLAMA), "-m", str(spec["file"]), "-c", str(ctx), "--parallel", "4", "--kv-unified", "--jinja",
               "--host", "127.0.0.1", "--port", str(PORT), *spec["args"]]
    else:
        cmd = [str(JANAS), str(spec["file"]), "--name", name, "--port", str(PORT), "--ctx", str(ctx), "--think", "off",
               *spec["args"]]
    env = {k: v for k, v in os.environ.items() if k != "LD_LIBRARY_PATH"}
    env["GGML_VK_FA_WG_PER_CORE"] = "8"                       # as Unsloth's drop-in
    unit = f"ctxprobe-{name}-{ctx}"
    full = ["systemd-run", "--user", "--scope", "-q", f"--unit={unit}", "-p", "MemoryMax=13G", "-p", "MemorySwapMax=0",
            *cmd]
    logf = open(RES / f"{name}_{ctx}.server.log", "w")
    proc = subprocess.Popen(full, stdout=logf, stderr=subprocess.STDOUT, env=env, start_new_session=True)
    t0 = time.time()
    while time.time() - t0 < 900:
        if proc.poll() is not None:
            return proc, None, "server exited at start"
        try:
            http("GET", "/v1/models", timeout=5)
            break
        except Exception:
            time.sleep(2)
    else:
        return proc, None, "server did not answer in 15 min"
    real = None
    if spec["kind"] == "llama":
        try:
            props = http("GET", "/props", timeout=10)
            real = props.get("default_generation_settings", {}).get("n_ctx") or props.get("n_ctx")
        except Exception:
            pass
        if real is None:
            m = re.findall(r"llama_context: n_ctx += (\d+)", (RES / f"{name}_{ctx}.server.log").read_text(errors="ignore"))
            real = int(m[-1]) if m else None
    return proc, real, None


def stop_server(proc):
    try:
        os.killpg(proc.pid, signal.SIGTERM)
        proc.wait(30)
    except Exception:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except Exception:
            pass
    for _ in range(60):
        _, g = meminfo()
        if not g or g < 300:
            break
        time.sleep(2)
    time.sleep(5)


def ask(spec, prompt, max_tokens, timeout):
    body = {"model": "x", "messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens,
            "temperature": 0, "stream": False}
    kw = spec.get("kwargs") or {"enable_thinking": False}
    body["chat_template_kwargs"] = kw
    return http("POST", "/v1/chat/completions", body, timeout=timeout)


def calibrate(spec):
    """chars per token of this filler for this model's tokenizer (from a ~2k-token request)."""
    p = build_prompt(8000)
    r = ask(spec, p, 8, 1800)
    return len(p) / r["usage"]["prompt_tokens"]


def probe(name, spec, ctx, cpt, speed):
    row = {"model": name, "ctx": ctx, "t": time.strftime("%F %T")}
    target = int(ctx * FILL) - 300
    if speed and target / speed > STEP_LIMIT_S:
        row.update(ok=False, skipped=True, reason=f"would take ~{target / speed / 3600:.1f} h (> {STEP_LIMIT_S / 3600:.1f} h)")
        return row
    m0, g0 = meminfo()
    proc, real, err = start_server(name, spec, ctx)
    if err:
        row.update(ok=False, reason=err)
        stop_server(proc)
        return row
    row["real_ctx"] = real
    if real is not None and real < ctx:
        row.update(ok=False, reason=f"server lowered the context to {real}")
        stop_server(proc)
        return row
    if cpt is None:
        cpt = calibrate(spec)
        row["chars_per_token"] = round(cpt, 3)
    prompt = build_prompt(int(target * cpt))
    low_mem, peak_gtt, done = 10**9, 0, {}
    import threading

    def run():
        try:
            done["r"] = ask(spec, prompt, spec.get("answer_tokens", 64), int(STEP_LIMIT_S * 1.5))
        except Exception as e:  # noqa: BLE001
            done["e"] = str(e)[:300]

    th = threading.Thread(target=run, daemon=True)
    t0 = time.time()
    th.start()
    while th.is_alive():
        ma, gt = meminfo()
        low_mem = min(low_mem, ma)
        peak_gtt = max(peak_gtt, gt or 0)
        if proc.poll() is not None:
            break
        th.join(2)
    wall = time.time() - t0
    alive = proc.poll() is None
    row.update(mem_avail_before_mib=m0, mem_avail_low_mib=low_mem, gtt_peak_mib=peak_gtt or None, wall_s=round(wall),
               server_alive=alive)
    if "r" in done:
        r = done["r"]
        msg = r["choices"][0]["message"]
        text = ((msg.get("content") or "") + "\n" + (msg.get("reasoning_content") or "")).strip()
        got = {c: (re.search(rf"{c}\s*[=:]\s*(\d{{6}})", text, re.I) or [None, None])[1] for c in NEEDLES}
        row.update(prompt_tokens=r["usage"]["prompt_tokens"], answer=text[:160],
                   codes_ok=sum(got[c] == v for c, v in NEEDLES.items()),
                   prefill_tps=round(r["usage"]["prompt_tokens"] / wall, 1))
        tim = r.get("timings") or {}
        if tim.get("prompt_per_second"):
            row["prefill_tps"] = round(tim["prompt_per_second"], 1)
        row["ok"] = alive and row["codes_ok"] == 3
        if not row["ok"]:
            row["reason"] = "server died" if not alive else f"{row['codes_ok']}/3 codes"
    else:
        row.update(ok=False, reason=done.get("e") or ("server died" if not alive else "no answer"))
    if row.get("ok"):
        try:
            t1 = time.time()
            r2 = ask(spec, "Write about 120 words on why the sea is salty.", 160, 1800)
            n_out = r2["usage"].get("completion_tokens") or 0
            row["decode_tps"] = round((r2.get("timings") or {}).get("predicted_per_second") or n_out / (time.time() - t1), 2)
        except Exception as e:  # noqa: BLE001
            row["decode_error"] = str(e)[:120]
    srv = (RES / f"{name}_{ctx}.server.log").read_text(errors="ignore")
    for pat in ("Not enough memory", "ErrorOutOfDeviceMemory", "failed to allocate", "out of memory", "std::bad_alloc"):
        if pat.lower() in srv.lower():
            row["server_error"] = pat
    stop_server(proc)
    row["cpt"] = cpt
    return row


def climb(name, ladder):
    spec = MODELS[name]
    out = RES / f"{name}.jsonl"
    best, cpt, speed = None, None, None
    for ctx in ladder:
        log(f"{name}: ctx {ctx} ...")
        row = probe(name, spec, ctx, cpt, speed)
        cpt = row.pop("cpt", cpt)
        if row.get("prefill_tps"):
            speed = row["prefill_tps"] * 0.7          # attention slows down as the context grows
        with open(out, "a") as f:
            f.write(json.dumps(row) + "\n")
        log(f"{name}: ctx {ctx} -> {'PASS' if row['ok'] else 'FAIL'} {json.dumps({k: row.get(k) for k in ('reason', 'codes_ok', 'prompt_tokens', 'wall_s', 'mem_avail_low_mib', 'gtt_peak_mib', 'prefill_tps')})}")
        if not row["ok"]:
            break
        best = ctx
    return best


def main():
    names = sys.argv[1:] or ["e17", "e17q4v", "e16", "base8b", "e18", "coder", "inkling"]
    best = {}
    for name in names:
        lad = MODELS[name]["ladder"]
        env_lad = os.environ.get(f"CTXPROBE_LADDER_{name.upper()}")   # e.g. CTXPROBE_LADDER_INKLING=131072
        if env_lad:
            lad = [int(x) for x in env_lad.split(",")]
        if isinstance(lad, str):
            ref = lad.split(":")[1]
            b = best.get(ref)
            if b is None:
                log(f"{name}: skipped, {ref} has no result")
                continue
            lad = [b] if b == MODELS[ref]["ladder"][0] else [b]
            r = climb(name, lad)
            if r is None:
                prev = [c for c in MODELS[ref]["ladder"] if c < b]
                r = climb(name, prev[-1:]) if prev else None
            best[name] = r
        else:
            best[name] = climb(name, lad)
        log(f"{name}: largest working context {best[name]}")
    lines = ["| model | largest working context | native |", "|---|---:|---:|"]
    for n, b in best.items():
        lines.append(f"| {n} | {b} | {MODELS[n]['native']} |")
    (RES / "summary.md").write_text("\n".join(lines) + "\n")
    log("done\n" + "\n".join(lines))


if __name__ == "__main__":
    main()
