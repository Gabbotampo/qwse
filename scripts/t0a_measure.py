"""Run one T0-a benchmark command while sampling memory (Phase 4, PERF_PROTOCOL; 2026-11-15).
Samples every 0.5 s: system RAM in use, swap in use, GTT in use (qwse_p4.memsample) and the RSS of the inference
server (janas-server or llama-server, found by name at each sample). Writes results/t0a_q36_35b/<name>.measure.json
with wall time, peak and mean per quantity, swap growth, disk free before and after, and the exit code.
Before starting it checks for foreign inference or quantisation processes; if any is running it waits and logs it
(it never stops another process).

  python scripts/t0a_measure.py NAME -- command args...

Schema v2 (2026-11-18): every earlier field is kept with the same name and meaning; added are "schema_version",
"process_memory" (qwse_p4.procmem: per-process Rss/Pss/SwapPss/VmSwap of the server, of its group and of the whole
measured command, by (pid, start time), from /proc) and "cgroup" (memory.peak / memory.swap.peak of the unit the
run is in, read before and after). Environment: QWSE_MEASURE_OUT (output directory instead of results/t0a_q36_35b),
QWSE_MEASURE_PROC_INTERVAL (seconds, default 1.0). An existing output file is never overwritten.
"""
import os
import json
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "phase4"))
from qwse_p4.memsample import GiB, sample  # noqa: E402
from qwse_p4.procmem import ProcGroupSampler, cgroup_memory  # noqa: E402

OUT = Path(os.environ["QWSE_MEASURE_OUT"]) if os.environ.get("QWSE_MEASURE_OUT") else ROOT / "results/t0a_q36_35b"
# process names (pgrep -x on the 15-character comm, so this wrapper's own command line never matches)
FOREIGN = ("janas-server", "llama-server", "llama-quantize", "llama-imatrix", "llama-perplexit", "janas-bench")


def pids(names) -> list[int]:
    out = []
    for n in names:
        r = subprocess.run(["pgrep", "-x", n], capture_output=True, text=True)
        out += [int(x) for x in r.stdout.split()]
    if names is FOREIGN:   # an Ollama model runner holds GPU memory; the Ollama daemon alone does not count
        r = subprocess.run(["pgrep", "-f", "ollama runner"], capture_output=True, text=True)
        out += [int(x) for x in r.stdout.split()]
    return sorted(set(out))


def main() -> int:
    name, cmd = sys.argv[1], sys.argv[sys.argv.index("--") + 1:]
    OUT.mkdir(parents=True, exist_ok=True)
    if (OUT / f"{name}.measure.json").exists():
        raise SystemExit(f"{OUT / (name + '.measure.json')} exists: not overwriting an earlier measurement")
    waited = 0
    while pids(FOREIGN):
        if waited == 0:
            print(f"{name}: foreign inference process running {pids(FOREIGN)}: waiting (not stopping it)", flush=True)
        time.sleep(60)
        waited += 60
    disk0 = shutil.disk_usage(ROOT).free
    samples, stop = [], threading.Event()

    def loop():
        while not stop.is_set():
            srv = pids(("janas-server", "llama-server", "janas-bench"))
            s = sample(srv[0] if srv else None)
            samples.append(s)
            stop.wait(0.5)

    t = threading.Thread(target=loop, daemon=True)
    base = sample(None)
    cg0 = cgroup_memory()
    t0 = time.time()
    t.start()
    proc = subprocess.Popen(cmd, cwd=ROOT)              # as subprocess.run, but the pid is needed for procmem
    pm = ProcGroupSampler(proc.pid, interval=float(os.environ.get("QWSE_MEASURE_PROC_INTERVAL", "1.0"))).start()
    rc = proc.wait()
    pm.stop()
    stop.set()
    t.join(5)
    wall = time.time() - t0
    rec = {"name": name, "command": cmd, "exit_code": rc, "wall_s": round(wall, 1), "waited_for_foreign_s": waited,
           "start": time.strftime("%F %T", time.localtime(t0)), "samples": len(samples),
           "disk_free_gb_before": round(disk0 / 1e9, 1), "disk_free_gb_after": round(shutil.disk_usage(ROOT).free / 1e9, 1)}
    for k in ("ram_used", "swap_used", "gtt_used", "rss"):
        v = [s[k] for s in samples if s[k] is not None]
        if v:
            rec[k + "_gib"] = {"peak": round(max(v) / GiB, 2), "mean": round(sum(v) / len(v) / GiB, 2)}
    rec["swap_growth_gib"] = round((max([s["swap_used"] for s in samples] or [base["swap_used"]]) - base["swap_used"]) / GiB, 2)
    rec["schema_version"] = 2
    rec["process_memory"] = pm.summary()
    rec["cgroup"] = {"before": cg0, "after": cgroup_memory()}
    (OUT / f"{name}.measure.json").write_text(json.dumps(rec, indent=1))
    print(json.dumps(rec), flush=True)
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
