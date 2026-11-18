"""Per-process memory of the inference server during a measured run (Phase 4, 2026-11-18; used by
scripts/t0a_measure.py, which keeps all its earlier fields unchanged).

Sources, per process, from /proc only (no new dependency; psutil, already used by memsample, finds processes):
  /proc/<pid>/smaps_rollup   Rss, Pss, Swap, SwapPss (kB)            preferred
  /proc/<pid>/status         VmRSS, VmSwap (kB)                       always read; the fallback for Rss/Swap when
                                                                      smaps_rollup is missing or unreadable
Scope (nothing outside the measured command's own process tree is ever counted):
  single   each target process (name in `names`, e.g. janas-server) on its own; peaks are per process
  group    the target processes and all their descendants, summed per sample. Pss and SwapPss split shared pages
           in proportion, so their sums do not count a shared page twice; the Rss sum is also given but can count
           shared pages more than once (flagged in the output)
  tree     every process of the measured command (the harness, the server, sandboxes), summed the same way
Processes are identified by (pid, start time), so a recycled pid is a new process. Processes that end during the
run are recorded as such. A value that could not be measured is null and listed under "missing", never 0.
"""
from __future__ import annotations

import os
import threading
import time
from pathlib import Path

KB = 1024
PROC = Path("/proc")


def _read_kv(path: Path, keys: tuple[str, ...]) -> dict[str, int]:
    out = {}
    for line in path.read_text().splitlines():
        k, _, rest = line.partition(":")
        if k in keys:
            out[k] = int(rest.split()[0]) * KB
    return out


def read_smaps_rollup(pid: int) -> dict[str, int]:
    return _read_kv(PROC / str(pid) / "smaps_rollup", ("Rss", "Pss", "Swap", "SwapPss"))


def read_status(pid: int) -> dict[str, int]:
    return _read_kv(PROC / str(pid) / "status", ("VmRSS", "VmSwap"))


def start_time(pid: int) -> int:
    """Field 22 of /proc/<pid>/stat (clock ticks since boot): with the pid it identifies a process uniquely."""
    s = (PROC / str(pid) / "stat").read_text()
    return int(s[s.rindex(")") + 2:].split()[19])


def children_map() -> dict[int, list[int]]:
    """ppid -> pids, from /proc/<pid>/stat (one pass)."""
    out: dict[int, list[int]] = {}
    for d in PROC.iterdir():
        if not d.name.isdigit():
            continue
        try:
            s = (d / "stat").read_text()
            ppid = int(s[s.rindex(")") + 2:].split()[1])
        except (OSError, ValueError, IndexError):
            continue
        out.setdefault(ppid, []).append(int(d.name))
    return out


def comm(pid: int) -> str:
    return (PROC / str(pid) / "comm").read_text().strip()


def descendants(root: int, cmap: dict[int, list[int]]) -> list[int]:
    out, todo = [], [root]
    while todo:
        p = todo.pop()
        out.append(p)
        todo.extend(cmap.get(p, []))
    return out


class ProcGroupSampler:
    """Samples the memory of `root`'s process tree every `interval` seconds in a background thread."""

    def __init__(self, root: int, names=("janas-server", "llama-server", "janas-bench"), interval: float = 1.0,
                 smaps_reader=read_smaps_rollup, status_reader=read_status):
        if interval <= 0:
            raise ValueError("interval must be positive")
        self.root, self.names, self.interval = root, tuple(names), interval
        self._smaps, self._status = smaps_reader, status_reader
        self.procs: dict[tuple[int, int], dict] = {}            # (pid, start) -> record
        self.samples = 0
        self.fallbacks: set[str] = set()
        self.peaks = {"single": {}, "group": {}, "tree": {}}
        self._stop = threading.Event()
        self._t = threading.Thread(target=self._run, daemon=True)
        self.t0 = self.t1 = None

    # one process ------------------------------------------------------------------------------------------
    def _measure(self, pid: int) -> dict | None:
        try:
            st = self._status(pid)
        except (OSError, ValueError):
            return None                                           # gone
        m = {"rss": st.get("VmRSS"), "vm_swap": st.get("VmSwap"), "pss": None, "swap_pss": None}
        try:
            sm = self._smaps(pid)
            m.update({"rss": sm.get("Rss", m["rss"]), "pss": sm.get("Pss"), "swap_pss": sm.get("SwapPss")})
        except (OSError, ValueError):
            self.fallbacks.add("status_without_smaps_rollup")    # Rss from VmRSS; Pss/SwapPss unavailable
        return m

    def sample_once(self) -> None:
        now = time.time()
        cmap = children_map()
        tree = descendants(self.root, cmap)
        targets, group = [], set()
        for p in tree:
            try:
                if comm(p) in self.names:
                    targets.append(p)
            except OSError:
                continue
        for p in targets:
            group.update(descendants(p, cmap))
        seen, sums = set(), {"group": {}, "tree": {}}
        for p in tree:
            try:
                key = (p, start_time(p))
            except (OSError, ValueError, IndexError):
                continue
            m = self._measure(p)
            if m is None:
                continue
            seen.add(key)
            rec = self.procs.setdefault(key, {"pid": p, "start_ticks": key[1], "first_seen": now, "comm": None,
                                              "target": False, "peak": {}})
            try:
                rec["comm"] = comm(p)
            except OSError:
                pass
            rec["last_seen"] = now
            rec["target"] = rec["target"] or p in targets
            for k, v in m.items():
                if v is not None:
                    rec["peak"][k] = max(rec["peak"].get(k, 0), v)
            for scope in ("tree",) + (("group",) if p in group else ()):
                s = sums[scope]
                s["n"] = s.get("n", 0) + 1
                for k, v in m.items():
                    if v is None:
                        s[k + "_missing"] = True
                    else:
                        s[k] = s.get(k, 0) + v
        for key, rec in self.procs.items():
            rec["alive"] = key in seen
        for scope in ("group", "tree"):
            s, pk = sums[scope], self.peaks[scope]
            pk["processes_max"] = max(pk.get("processes_max", 0), s.get("n", 0))
            for k in ("rss", "pss", "swap_pss", "vm_swap"):
                if k in s and not s.get(k + "_missing"):
                    pk[k] = max(pk.get(k, 0), s[k])
                elif s.get(k + "_missing"):
                    pk.setdefault(k + "_incomplete_samples", 0)
                    pk[k + "_incomplete_samples"] += 1
        self.samples += 1

    def _run(self):
        while not self._stop.is_set():
            try:
                self.sample_once()
            except Exception:  # noqa: BLE001 - a sampling error must never stop the measured run
                self.fallbacks.add("sample_error")
            self._stop.wait(self.interval)

    def start(self):
        self.t0 = time.time()
        self._t.start()
        return self

    def stop(self):
        self._stop.set()
        self._t.join(timeout=10)
        self.t1 = time.time()

    # summary ----------------------------------------------------------------------------------------------
    def summary(self) -> dict:
        GiB = 2 ** 30
        g = lambda v: None if v is None else round(v / GiB, 3)  # noqa: E731
        targets = [r for r in self.procs.values() if r["target"]]
        single = {k: g(max((r["peak"][k] for r in targets if k in r["peak"]), default=None))
                  for k in ("rss", "pss", "swap_pss", "vm_swap")}
        missing = [f"single.{k}" for k, v in single.items() if v is None]
        out = {"method": "per process: /proc/<pid>/smaps_rollup (Rss, Pss, Swap, SwapPss), /proc/<pid>/status "
                         "(VmRSS, VmSwap); group = target processes + descendants, tree = whole measured command; "
                         "group/tree sums of Pss and SwapPss do not double count shared pages, the Rss sum may",
               "target_names": list(self.names), "interval_s": self.interval, "samples": self.samples,
               "monitor_seconds": None if self.t0 is None or self.t1 is None else round(self.t1 - self.t0, 1),
               "fallbacks": sorted(self.fallbacks),
               "single_gib": single,
               "group_gib": {**{k: g(self.peaks["group"].get(k)) for k in ("rss", "pss", "swap_pss", "vm_swap")},
                             "processes_max": self.peaks["group"].get("processes_max", 0),
                             "rss_sum_may_double_count_shared": True},
               "tree_gib": {**{k: g(self.peaks["tree"].get(k)) for k in ("rss", "pss", "swap_pss", "vm_swap")},
                            "processes_max": self.peaks["tree"].get("processes_max", 0)},
               "processes": [{"pid": r["pid"], "start_ticks": r["start_ticks"], "comm": r["comm"], "target": r["target"],
                              "exited_during_run": not r.get("alive", False),
                              "seen_seconds": round(r["last_seen"] - r["first_seen"], 1),
                              "peak_gib": {k: g(v) for k, v in r["peak"].items()}} for r in self.procs.values()]}
        for scope in ("group", "tree"):
            for k in ("rss", "pss", "swap_pss", "vm_swap"):
                if out[f"{scope}_gib"][k] is None:
                    missing.append(f"{scope}.{k}")
                if self.peaks[scope].get(k + "_incomplete_samples"):
                    out[f"{scope}_gib"][k + "_incomplete_samples"] = self.peaks[scope][k + "_incomplete_samples"]
        out["missing"] = missing
        return out


def cgroup_memory() -> dict:
    """memory.peak / memory.swap.peak / current values of this process's cgroup v2 (the measured unit), or nulls."""
    out = {"path": None, "memory_peak": None, "memory_swap_peak": None, "memory_current": None,
           "memory_swap_current": None}
    try:
        rel = next(line.split(":", 2)[2] for line in Path("/proc/self/cgroup").read_text().splitlines()
                   if line.startswith("0::"))
        d = Path("/sys/fs/cgroup") / rel.lstrip("/")
        out["path"] = str(d)
        files = {"memory_peak": "memory.peak", "memory_swap_peak": "memory.swap.peak",
                 "memory_current": "memory.current", "memory_swap_current": "memory.swap.current"}
        for k, name in files.items():
            f = d / name
            if f.exists():
                out[k] = int(f.read_text().split()[0])
    except (OSError, StopIteration, ValueError):
        pass
    return out


if __name__ == "__main__":
    import json
    s = ProcGroupSampler(os.getpid(), names=("python3", "python"), interval=0.1)
    s.sample_once()
    print(json.dumps(s.summary(), indent=1))
