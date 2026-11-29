"""P0 supervisor (prototype, 2026-11-24). P0 is NOT authorised; this file has only been exercised by synthetic tests.

Runs ONE command (the future P0 janas-bench command) as its own process group and supervises it:
  - an absolute wall limit on a monotonic clock (default 1200 s): SIGTERM to the command's process group and its
    verified descendants at (limit - grace - margin), SIGKILL at the latest at the limit;
  - a 2-s thermal recorder (CSV). The sensor is identified and read with the FROZEN thermal guard's own functions
    (scripts/thermal_guard.py: discover_sensor, read_celsius, Freshness, INTERVAL_S, STALE_S), imported read-only.
    The recorder only records: it never stops anything. Thermal protection stays entirely with the frozen guard,
    which must supervise the scope this supervisor runs in (scripts/rr1_guarded_scope.sh);
  - on SIGTERM/SIGHUP/SIGINT to itself (for example the guard stopping the scope) it forwards SIGTERM to the command
    group at once and escalates to SIGKILL after the grace period;
  - the command gets PR_SET_PDEATHSIG(SIGKILL): if this supervisor dies, the command dies with it;
  - signals go only to the command's process group (while the command is still its leader, with its recorded start
    time) and to descendants found through /proc parent links whose start time matches: never by name, never to
    any other process.

Records (all in the private OUT directory, created exclusively, 0600): supervisor.json, thermal.csv, command.log.

  python p0_supervisor.py --out DIR --workdir DIR [--max-seconds 1200] [--grace 30] [--sensor-file F] -- command...
"""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import qwse_private  # noqa: E402  (private record directories: same rules as the rr1 records)
import thermal_guard as tg  # noqa: E402  (frozen; read-only use of its sensor functions and constants)

MAX_TOTAL_S = 1200.0                 # the 20-minute absolute limit of P0
GRACE_S = 30.0                       # orderly-stop period before SIGKILL
MARGIN_S = 2 * tg.INTERVAL_S         # the loop's tick can delay a signal by at most one sample period
SAMPLE_S = tg.INTERVAL_S             # the same 2 s as the guard
POLL_S = 0.25
SCAN_EVERY = 4                       # descendant scan every 4 polls (1 s): light on /proc
CSV_HEADER = "wall_utc,mono_s,seq,status,tctl_c,detail,cpu_mhz_mean,gpu_edge_c,ram_current_b,swap_current_b\n"
PR_SET_PDEATHSIG = 1
_LIBC = ctypes.CDLL(None, use_errno=True)


def now_utc():
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()) + f".{int(time.time() * 1000) % 1000:03d}Z"


def proc_stat(pid):
    """(ppid, pgid, starttime) of a live, non-zombie pid, or None."""
    try:
        s = Path(f"/proc/{pid}/stat").read_text()
        v = s[s.rindex(")") + 2:].split()
        if v[0] == "Z":
            return None
        return int(v[1]), int(v[2]), int(v[19])
    except (OSError, ValueError, IndexError):
        return None


def descendants(root):
    kids = {}
    for p in Path("/proc").iterdir():
        if p.name.isdigit():
            s = proc_stat(int(p.name))
            if s:
                kids.setdefault(s[0], []).append((int(p.name), s[2]))
    out, todo = {}, [root]
    while todo:
        for pid, start in kids.get(todo.pop(), []):
            if pid not in out:
                out[pid] = start
                todo.append(pid)
    return out


def cpu_mhz_mean():
    vals = []
    for f in Path("/sys/devices/system/cpu").glob("cpu[0-9]*/cpufreq/scaling_cur_freq"):
        try:
            vals.append(int(f.read_text()) / 1000)
        except (OSError, ValueError):
            pass
    return round(sum(vals) / len(vals)) if vals else None


def gpu_edge_c():
    """Diagnostic only (amdgpu 'edge', a different sensor from Tctl, never used for any decision)."""
    for h in Path("/sys/class/hwmon").glob("hwmon*"):
        try:
            if (h / "name").read_text().strip() == "amdgpu":
                return int((h / "temp1_input").read_text()) / 1000
        except (OSError, ValueError):
            pass
    return None


def cgroup_memory():
    """This process's cgroup v2 memory limit, peak and events (memory.max, memory.peak, memory.events), or None."""
    try:
        rel = next(l[3:] for l in Path("/proc/self/cgroup").read_text().splitlines() if l.startswith("0::"))
        base = Path("/sys/fs/cgroup") / rel.lstrip("/")
        out = {"cgroup": rel}
        for name in ("memory.max", "memory.peak", "memory.current",
                     "memory.swap.max", "memory.swap.peak", "memory.swap.current"):
            try:
                out[name] = (base / name).read_text().strip()
            except OSError:
                out[name] = None
        try:
            out["memory.events"] = dict(l.split() for l in (base / "memory.events").read_text().splitlines())
        except OSError:
            out["memory.events"] = None
        return out
    except (OSError, StopIteration, ValueError):
        return None


def cgroup_now():
    """(RAM bytes, swap bytes) currently charged to this process's cgroup, '' where unavailable (P0-D6)."""
    try:
        rel = next(l[3:] for l in Path("/proc/self/cgroup").read_text().splitlines() if l.startswith("0::"))
        base = Path("/sys/fs/cgroup") / rel.lstrip("/")
    except (OSError, StopIteration):
        return "", ""
    vals = []
    for name in ("memory.current", "memory.swap.current"):
        try:
            vals.append((base / name).read_text().strip())
        except OSError:
            vals.append("")
    return tuple(vals)


class Supervisor:
    def __init__(self, cmd, out, workdir, max_seconds=MAX_TOTAL_S, grace=GRACE_S, sensor_file=None, env=None,
                 clock=time.monotonic, sleep=time.sleep, cpu=cpu_mhz_mean, gpu=gpu_edge_c, fault=None, mem=cgroup_now):
        self.cmd, self.out, self.workdir = list(cmd), Path(out), Path(workdir)
        self.max_seconds, self.grace = float(max_seconds), float(grace)
        if self.grace + MARGIN_S >= self.max_seconds:
            raise ValueError("grace + margin must be below the limit")
        self.sensor_file, self.env = sensor_file, env
        self.clock, self.sleep, self.cpu, self.gpu, self.fault, self.mem = clock, sleep, cpu, gpu, fault, mem
        self.signalled = None
        self.rec = {"schema": 1, "max_seconds": self.max_seconds, "grace_s": self.grace, "margin_s": MARGIN_S,
                    "sample_s": SAMPLE_S, "cmd": self.cmd, "workdir": str(self.workdir), "events": [],
                    "thresholds_from": "scripts/thermal_guard.py (frozen; the recorder applies none)"}

    # -- records
    def _open_excl(self, name, text=True):
        fd = os.open(self.out / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        return os.fdopen(fd, "w" if text else "wb", buffering=1 if text else -1)

    def event(self, kind, **kw):
        self.rec["events"].append({"t_mono": round(self.clock() - self.t0, 3), "wall_utc": now_utc(), "event": kind, **kw})

    # -- signals to the command only
    def _targets(self):
        self.known.update(descendants(self.child.pid))
        t = {"pids": dict(self.known)}
        s = proc_stat(self.child.pid)
        if s is not None and s[1] == self.child.pid and s[2] == self.child_start:
            t["group"] = self.child.pid
        return t

    def _send(self, sig, t):
        sent = []
        if "group" in t:
            try:
                os.killpg(t["group"], sig)
                sent.append(["group", t["group"]])
            except ProcessLookupError:
                pass
        for pid, start in t["pids"].items():
            s = proc_stat(pid)
            if s is None or s[2] != start or ("group" in t and s[1] == t["group"]):
                continue
            try:
                os.kill(pid, sig)
                sent.append(["pid", pid])
            except ProcessLookupError:
                pass
        if sent:
            self.event("signal", signal=signal.Signals(sig).name, targets=sent)
        return sent

    def _alive_left(self, t):
        left = {pid: st for pid, st in t["pids"].items() if (proc_stat(pid) or (0, 0, None))[2] == st}
        if self.child.poll() is None:
            left[self.child.pid] = self.child_start
        return left

    # -- thermal recorder (frozen guard functions; records only)
    def _sample(self, csvf):
        self.seq += 1
        t = self.clock()
        status, val, detail = "ok", "", ""
        try:
            path = self.sensor_file or self.sensor_path
            c = tg.read_celsius(path)
            self.fresh.check(t, c)
            val = f"{c:.3f}"
        except tg.SensorError as e:
            status = "stale" if "not updating" in str(e) else "error"
            detail = str(e).replace(",", ";")[:200]
            self.rec["sensor_errors"] += 1
        cpu, gpu = self.cpu(), self.gpu()
        ram, swap = self.mem()
        csvf.write(f"{now_utc()},{t - self.t0:.3f},{self.seq},{status},{val},{detail},"
                   f"{'' if cpu is None else cpu},{'' if gpu is None else gpu},{ram},{swap}\n")
        self.rec["samples"] += 1

    def _missed(self, csvf, n):
        for _ in range(n):
            self.seq += 1
            csvf.write(f"{now_utc()},{self.clock() - self.t0:.3f},{self.seq},missed,,sample slot missed,,,,\n")
        self.rec["missed_samples"] += n

    def _on_signal(self, signum, _frame):
        self.signalled = self.signalled or signal.Signals(signum).name

    def run(self):
        qwse_private.check_dir(self.out)                  # private, 0700, outside the repository
        qwse_private.check_dir(self.workdir)
        old = {s: signal.signal(s, self._on_signal) for s in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT)}
        self.t0 = self.clock()
        self.rec.update(started_wall_utc=now_utc(), samples=0, missed_samples=0, sensor_errors=0, outcome=None,
                        cgroup_memory_start=cgroup_memory())
        self.seq, self.child, self.known, self.ticks = 0, None, {}, 0
        try:
            if self.sensor_file:
                self.sensor_path, self.rec["sensor"] = None, {"test_sensor_file": str(self.sensor_file)}
            else:
                s = tg.discover_sensor()
                self.sensor_path, self.rec["sensor"] = s["path"], s
            self.fresh = tg.Freshness(tg.STALE_S)
            with self._open_excl("thermal.csv") as csvf, self._open_excl("command.log", text=False) as logf:
                csvf.write(CSV_HEADER)
                parent = os.getpid()

                def setup():
                    os.setsid()
                    _LIBC.prctl(PR_SET_PDEATHSIG, int(signal.SIGKILL), 0, 0, 0)
                    if os.getppid() != parent:
                        os._exit(70)
                self.child = subprocess.Popen(self.cmd, cwd=str(self.workdir), stdout=logf, stderr=subprocess.STDOUT,
                                              stdin=subprocess.DEVNULL, env=self.env, preexec_fn=setup)
                st = None
                for _ in range(200):
                    st = proc_stat(self.child.pid)
                    if st is not None or self.child.poll() is not None:
                        break
                    time.sleep(0.005)
                self.child_start = st[2] if st else None
                self.rec["child"] = {"pid": self.child.pid, "pgid": self.child.pid, "starttime": self.child_start}
                self.event("started", pid=self.child.pid)
                term_at = self.max_seconds - self.grace - MARGIN_S
                next_sample, kill_at, reason = 0.0, None, None
                while True:
                    el = self.clock() - self.t0
                    if self.fault:
                        self.fault(el)                    # test hook: raises to simulate a supervisor error
                    if el >= next_sample:
                        late = int((el - next_sample) // SAMPLE_S)
                        if late:
                            self._missed(csvf, late)
                        self._sample(csvf)
                        next_sample += (late + 1) * SAMPLE_S
                    if self.ticks % SCAN_EVERY == 0:              # about once a second: they may outlive the command
                        self.known.update(descendants(self.child.pid))
                    self.ticks += 1
                    if self.child.poll() is not None:
                        break
                    if reason is None and self.signalled:
                        reason = f"external_signal:{self.signalled}"
                        self._send(signal.SIGTERM, self._targets())
                        kill_at = min(el + self.grace, self.max_seconds)   # never beyond the limit (P0-D7)
                    if reason is None and el >= term_at:
                        reason = "timeout"
                        self._send(signal.SIGTERM, self._targets())
                        kill_at = min(el + self.grace, self.max_seconds)
                    if kill_at is not None and el >= kill_at and self.child.poll() is None:
                        self._send(signal.SIGKILL, self._targets())
                        kill_at = float("inf")
                    self.sleep(POLL_S)
                rc = self.child.wait()
                left = self._alive_left({"pids": dict(self.known)})
                if left:                                  # descendants that outlived the command: stopped too
                    self.event("leftover_descendants", pids=sorted(left))
                    self._send(signal.SIGTERM, {"pids": left})
                    for _ in range(40):
                        if not self._alive_left({"pids": left}):
                            break
                        time.sleep(0.05)
                    if self._alive_left({"pids": left}):
                        self._send(signal.SIGKILL, {"pids": left})
                self.rec["outcome"] = reason or (f"external_signal:{self.signalled}" if self.signalled else "completed")
                self.rec["child_exit"] = rc
                self.rec["elapsed_s"] = round(self.clock() - self.t0, 3)
            return self._finish()
        except BaseException as e:                        # supervisor error: the command never outlives it
            self.rec["outcome"] = f"supervisor_error:{type(e).__name__}: {e}"[:300]
            if self.child is not None and self.child.poll() is None:
                t = self._targets()
                self._send(signal.SIGTERM, t)
                for _ in range(40):
                    if self.child.poll() is not None:
                        break
                    time.sleep(0.05)
                if self.child.poll() is None or self._alive_left(t):
                    self._send(signal.SIGKILL, t)
                self.child.wait()
            self._finish()
            if isinstance(e, (KeyboardInterrupt, SystemExit)):
                raise
            return 125
        finally:
            for s, h in old.items():
                signal.signal(s, h)

    def _finish(self):
        self.rec["ended_wall_utc"] = now_utc()
        mem = cgroup_memory()
        self.rec["cgroup_memory_end"] = mem
        ev = (mem or {}).get("memory.events") or {}
        start = ((self.rec.get("cgroup_memory_start") or {}).get("memory.events") or {})
        killed = int(ev.get("oom_kill", 0)) - int(start.get("oom_kill", 0))
        if killed > 0:                                    # MemoryMax reached: recorded, never retried or raised
            self.rec["memory_limit_event"] = {"oom_kill": killed, "memory.max": (mem or {}).get("memory.max")}
        m = mem or {}
        self.rec["memory"] = {                            # P0-D6: the RAM limit and the swap use, kept apart
            "ram": {"limit_memory.max": m.get("memory.max"), "peak": m.get("memory.peak"),
                    "current_at_end": m.get("memory.current")},
            "swap": {"limit_memory.swap.max": m.get("memory.swap.max"), "peak": m.get("memory.swap.peak"),
                     "current_at_end": m.get("memory.swap.current")},
            "note": "memory.max limits RAM only; swap use is diagnostic and changes no parameter"}
        if self.child is not None:
            time.sleep(0.05)
            self.rec["processes_left"] = sorted(self._alive_left({"pids": dict(self.known)}))
        for name in ("thermal.csv", "command.log"):
            p = self.out / name
            if p.exists():
                self.rec.setdefault("artefacts", {})[name] = hashlib.sha256(p.read_bytes()).hexdigest()
        data = (json.dumps(self.rec, indent=1) + "\n").encode()
        qwse_private.write_record(self.out, "supervisor.json", data)
        o = self.rec["outcome"] or ""
        if o == "completed":
            rc = self.rec.get("child_exit", 0)
            return 128 - rc if rc < 0 else rc             # killed by a signal (e.g. the OOM killer): 128 + n
        if o == "timeout":
            return 124
        if o.startswith("external_signal"):
            return 128 + int(getattr(signal, self.signalled))
        return 125


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--max-seconds", type=float, default=MAX_TOTAL_S)
    ap.add_argument("--grace", type=float, default=GRACE_S)
    ap.add_argument("--sensor-file", help="test only: a millidegree file instead of the verified k10temp Tctl")
    ap.add_argument("cmd", nargs=argparse.REMAINDER)
    a = ap.parse_args(argv)
    cmd = a.cmd[1:] if a.cmd and a.cmd[0] == "--" else a.cmd
    if not cmd:
        ap.error("no command")
    if a.max_seconds > MAX_TOTAL_S:
        ap.error(f"--max-seconds above the P0 limit {MAX_TOTAL_S:.0f}")
    return Supervisor(cmd, a.out, a.workdir, a.max_seconds, a.grace, a.sensor_file).run()


if __name__ == "__main__":
    raise SystemExit(main())
