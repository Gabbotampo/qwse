"""Memory sampler for the Phase 4 performance protocol: system RAM in use, swap in use, GPU GTT in use and the RSS
of a process tree, sampled at a fixed interval in a background thread, with named phases (load, warmup, prefill,
decode, ...) so that each phase gets its own peak and mean.

  with MemSampler(pid=server_pid, interval=0.25) as m:
      m.phase("load");    ...start server...
      m.phase("prefill"); ...send prompt...
  m.summary()  ->  {phase: {"ram_used_gib": {peak, mean}, "swap_used_gib": ..., "gtt_used_gib": ..., "rss_gib": ...}}
"""
from __future__ import annotations

import threading
import time
from pathlib import Path

GTT_GLOB = "/sys/class/drm/card*/device/mem_info_gtt_used"
GiB = 2 ** 30


def meminfo() -> dict[str, int]:
    out = {}
    for line in Path("/proc/meminfo").read_text().splitlines():
        k, v = line.split(":", 1)
        out[k] = int(v.split()[0]) * 1024
    return out


def gtt_used() -> int | None:
    for f in sorted(Path("/").glob(GTT_GLOB.lstrip("/"))):
        try:
            return int(f.read_text())
        except (OSError, ValueError):
            continue
    return None


def tree_rss(pid: int) -> int | None:
    try:
        import psutil
        p = psutil.Process(pid)
        return sum(x.memory_info().rss for x in [p, *p.children(recursive=True)])
    except Exception:  # noqa: BLE001 - process gone or psutil missing: no RSS column
        return None


def sample(pid: int | None = None) -> dict:
    m = meminfo()
    return {"t": time.monotonic(), "ram_used": m["MemTotal"] - m["MemAvailable"],
            "swap_used": m["SwapTotal"] - m["SwapFree"], "gtt_used": gtt_used(),
            "rss": tree_rss(pid) if pid else None}


class MemSampler:
    def __init__(self, pid: int | None = None, interval: float = 0.25):
        if interval <= 0:
            raise ValueError("interval must be positive")
        self.pid, self.interval = pid, interval
        self.samples: list[dict] = []
        self._phase = "start"
        self._stop = threading.Event()
        self._t = threading.Thread(target=self._run, daemon=True)

    def _run(self):
        while not self._stop.is_set():
            s = sample(self.pid)
            s["phase"] = self._phase
            self.samples.append(s)
            self._stop.wait(self.interval)

    def phase(self, name: str):
        self._phase = name
        s = sample(self.pid)       # one sample at every boundary, so short phases are never empty
        s["phase"] = name
        self.samples.append(s)

    def __enter__(self):
        self.baseline = sample(self.pid)
        self._t.start()
        return self

    def __exit__(self, *exc):
        self._stop.set()
        self._t.join(timeout=5)

    def summary(self) -> dict:
        out = {}
        for ph in dict.fromkeys(s["phase"] for s in self.samples):
            ss = [s for s in self.samples if s["phase"] == ph]
            rec = {"samples": len(ss), "seconds": round(ss[-1]["t"] - ss[0]["t"], 3)}
            for k in ("ram_used", "swap_used", "gtt_used", "rss"):
                v = [s[k] for s in ss if s[k] is not None]
                if v:
                    rec[k + "_gib"] = {"peak": round(max(v) / GiB, 3), "mean": round(sum(v) / len(v) / GiB, 3)}
            out[ph] = rec
        out["_baseline"] = {k: (round(v / GiB, 3) if isinstance(v, int) else v) for k, v in self.baseline.items()
                            if k != "t"}
        out["_swap_growth_gib"] = round((max(s["swap_used"] for s in self.samples) - self.baseline["swap_used"]) / GiB, 3)
        return out
