"""P5 thermal watcher (v1 authorised 2026-11-22; v2 hardened 2026-11-23, not started): waits for safe conditions,
then runs, in order and once each, the three authorised P5-PRE activities:
  A census   analysis/phase5/pre/census_run.py            (F1-like donor census, 361 small tensors x 4 donors)
  B gate_up  analysis/phase5/pre/gateup_run.py            (KAT/Sage layer 0 expert 0 gate/up layout check)
  C merger   analysis/phase5/pre/merger/test_streaming_merger.py (the synthetic merger tests)

Sensor and thresholds come from the project's frozen thermal guard (scripts/thermal_guard.py, pinned): the verified
k10temp "Tctl" of the Ryzen 7 4800H, read with its validation (missing, hung, non-numeric, NaN or out-of-range
readings raise), its stale-sensor rule and its Evaluator (>= 90 C warning, >= 95 C for >= 10 s stop, >= 100 C
immediate stop). Nothing here redefines those values.

Readiness (every 30 s; three consecutive good checks, re-checked before every phase):
  valid Tctl < 80 C; no compilation process (cargo, rustc, javac, cc1, gcc, clang, ld, ninja, make, buildslot.sh,
  horizon_native_*); load1 < 4; no other process above 50 % CPU over the interval; MemAvailable >= 4 GiB; swap
  traffic <= 256 KiB/s over the interval; the F2 runner locked with its full sha256; every pinned file intact;
  no F2 or other P5 activity running. Any probe error makes the check fail. A Tctl >= 90 C while waiting is logged
  as an explicit thermal warning event (no QWSE activity is running then, so there is nothing to stop).
During a phase (every 2 s): warning events at >= 90 C; stop at >= 95 C for 10 s or >= 100 C; any invalid or stale
reading also stops the phase (fail-safe: no heavy activity without thermal control). A stop signals only the
launched process group and its verified descendants (never a process chosen by name): SIGTERM, then SIGKILL after
the grace period. The child is started with PR_SET_PDEATHSIG, so it is terminated if the watcher dies; a SIGTERM or
SIGHUP to the watcher stops the child first. A stopped or failed phase is never resumed and no later phase starts.
State: ~/.local/state/qwse/phase5-watcher/ (state.json written atomically, checks.jsonl, phase output dirs, an
exclusive flock). A state left by a crash or reboot (boot id recorded), or a corrupt state, is marked failed or
interrupted and nothing restarts automatically.
The watcher reads the F2 runner only to hash it; it writes only under its state directory and to the four P5 report
files.

  python p5_thermal_watcher.py run          # the watcher (started in tmux; only on explicit authorisation)
  python p5_thermal_watcher.py status
"""
from __future__ import annotations

import ctypes
import fcntl
import hashlib
import json
import math
import os
import re
import signal
import statistics as st
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PRE = ROOT / "analysis/phase5/pre"
DOCS = ROOT / "docs/phase5/pre"
STATE_DIR = Path.home() / ".local/state/qwse/phase5-watcher"
RUNNER = ROOT / "analysis/phase4/lineage_forensics/f2/f2_run.py"
RUNNER_LOCKED_SHA = "d1dd228caf6a6b67846ea2ff7ab08eeed37133c75df443d26f99247ee9b28b39"
TG_PATH = ROOT / "scripts/thermal_guard.py"
TG_SHA = "c1ba00a7b1d6785dad3b90d790fcd2c0f43b6e4a37d115ee1c277f39f5b7c6fc"   # frozen (FROZEN_test-safety-v3)
H = Path.home() / ".local/state/qwse/phase5-pre"

sys.path.insert(0, str(TG_PATH.parent))
import thermal_guard as tg  # noqa: E402  (frozen; imported read-only for its sensor, validation and Evaluator)

# integrity pins, kept apart by kind; every one is checked before each phase
PIN_CODE = {
    RUNNER: RUNNER_LOCKED_SHA,
    ROOT / "analysis/phase4/lineage_forensics/v2/range_client.py": "4ccb7ef64fb3a0e23b279f794cc849598ec35da62848fed0269c65543e1cc8c4",
    TG_PATH: TG_SHA,
    ROOT / "scripts/qwse_private.py": "a727d388c953c8e9fa170d305dbe284f2439c6efda56a96efa05a981cf8cb443",
    PRE / "census_run.py": "d776689d7b6960562eb21a21381b55bef02f8b2999c4f937a9d9d6fe92d023f4",
    PRE / "gateup_run.py": "78185b6174ff0573906277e516ca91bbbd205fa1542c68b865f7969e9cac4ab4",
    PRE / "merger/streaming_merger.py": "6d2e9bad20849e6f42772f99e5953923151b4d519f62ec6859f7bebf633ca36c",
}
PIN_TESTS = {
    PRE / "merger/test_streaming_merger.py": "0f0d8d21a1399232203b8eeb5a4cb331c81e4629c0912b33c266b698e59237bf",
}
PIN_MANIFESTS = {
    PRE / "census_plan.json": "c4e443e0f2c9c423d87d17d8ea5cc6605ed6e859f881deec66e702499272281e",
    PRE / "donor_manifests.json": "67c83472dcd9f227b6b99c45afb30915cea73a34d99ce482c4eb6c7ff990e724",
    PRE / "gateup_slice_plan.json": "f51ef9fadfc128561c31dc7998f42d1b30c805ee095de84e81b70b54d2c6a958",
}
PIN_ARTEFACTS = {                                                       # inputs produced by earlier runs
    H / "headers_20261122T194357Z/kat_headers.json": "9705511232a27a530775173db871a824a504477918b25a8984c440a2eea0c85a",
    H / "headers_20261122T194357Z/sage_headers.json": "9d7473b6d7f0ce2a48ab7982c98205de042b0802fe6dd81ba36c4d29d97ac382",
    H / "headers_20261122T194357Z/ornith_headers.json": "7bd10d49891bd253d839d7b217c59da1f82392adf99ee8c9e0932b8b66ebaf27",
    H / "headers_20261122T194357Z/huihui_aw_headers.json": "38ed7f1ff0a070b49349129dbf814f8cbf92024148e92d22e6fea692601699f6",
}
PINS = {**PIN_CODE, **PIN_TESTS, **PIN_MANIFESTS, **PIN_ARTEFACTS}
COMPILERS = re.compile(r"^(cargo|rustc|javac|cc1|cc1plus|cc1obj|gcc|g\+\+|clang|clang\+\+|ld|ld\.lld|lld|mold|ninja|make|gmake|horizon_native_.*)$")
CMDLINE_COMPILE = re.compile(r"buildslot\.sh|cargo (test|build|run|check|bench)")
OTHER_ACTIVITY = re.compile(r"f2_run\.py|f2[abc]_go\.sh|census_run\.py|gateup_run\.py|test_streaming_merger\.py")
NICE = ["nice", "-n", "19", "ionice", "-c3"]
READY_C = 80.0                       # readiness threshold of the P5 brief (below tg.WARN_C)
TERM_GRACE = {"persistent": 30.0, "immediate": 10.0, "sensor": 10.0, "watcher_exit": 10.0}
PR_SET_PDEATHSIG = 1


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


# ------------------------------------------------------------------------------------------------ system probes
_SENSOR = {}


def read_tctl():
    """The frozen guard's verified sensor and validated reading (raises tg.SensorError)."""
    if "path" not in _SENSOR:
        _SENSOR.update(tg.discover_sensor())
    return tg.read_celsius(_SENSOR["path"])


def validate_celsius(v):
    """The guard's range rule, applied to every reading (also injected ones): a finite number in (1, 125) C."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise tg.SensorError(f"sensor value not numeric: {v!r}")
    v = float(v)
    if not math.isfinite(v) or not (tg.VALID_MIN_C < v < tg.VALID_MAX_C):
        raise tg.SensorError(f"sensor value out of range: {v!r}")
    return v


def read_procs():
    """pid -> (comm, cmdline, cpu ticks)."""
    out = {}
    for p in Path("/proc").iterdir():
        if not p.name.isdigit():
            continue
        try:
            stat = (p / "stat").read_text()
            comm = stat[stat.index("(") + 1:stat.rindex(")")]
            v = stat[stat.rindex(")") + 2:].split()
            cmd = (p / "cmdline").read_bytes().replace(b"\0", b" ").decode("utf-8", "replace").strip()
            out[int(p.name)] = (comm, cmd, int(v[11]) + int(v[12]))
        except (OSError, ValueError, IndexError):
            pass
    return out


def proc_stat(pid):
    """(ppid, pgid, starttime) of a live pid, or None."""
    try:
        s = Path(f"/proc/{pid}/stat").read_text()
        v = s[s.rindex(")") + 2:].split()
        return int(v[1]), int(v[2]), int(v[19])
    except (OSError, ValueError, IndexError):
        return None


def descendants(root):
    """pid -> starttime of every live descendant of root, from the /proc parent links."""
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


def read_meminfo():
    m = {}
    for line in Path("/proc/meminfo").read_text().splitlines():
        k, v = line.split(":", 1)
        m[k] = int(v.split()[0]) * 1024
    return m


def read_swap_pages():
    v = {}
    for line in Path("/proc/vmstat").read_text().splitlines():
        k, x = line.split()
        if k in ("pswpin", "pswpout"):
            v[k] = int(x)
    return v.get("pswpin", 0) + v.get("pswpout", 0)


def read_load1():
    return float(Path("/proc/loadavg").read_text().split()[0])


def read_boot_id():
    return Path("/proc/sys/kernel/random/boot_id").read_text().strip()


_LIBC = ctypes.CDLL(None, use_errno=True)                             # loaded before any fork


def _child_setup(parent):
    """Runs in the child before exec: own session, and SIGTERM if the watcher dies."""
    os.setsid()
    _LIBC.prctl(PR_SET_PDEATHSIG, int(signal.SIGTERM), 0, 0, 0)
    if os.getppid() != parent:                                        # watcher already gone
        os._exit(70)


@dataclass
class Env:
    tctl: object = read_tctl
    procs: object = read_procs
    meminfo: object = read_meminfo
    swap_pages: object = read_swap_pages
    load1: object = read_load1
    boot_id: object = read_boot_id
    pins: dict = field(default_factory=lambda: dict(PINS))
    runner: Path = RUNNER
    clk_tck: int = os.sysconf("SC_CLK_TCK")
    clock: object = time.monotonic
    sleep: object = time.sleep


# ------------------------------------------------------------------------------------------------ phases
@dataclass
class Phase:
    key: str
    state: str
    cmd: object          # callable(out_dir) -> list[str]
    verify: object       # callable(out_dir, exit_code, stdout_path) -> (ok, info)
    report: object       # callable(out_dir, info) -> Path of the written report
    cwd: Path = ROOT
    env_extra: object = None


def _census_cmd(out):
    return NICE + [sys.executable, "-I", "-B", str(PRE / "census_run.py"), str(out / "run")]


def _gateup_cmd(out):
    return NICE + [sys.executable, "-I", "-B", str(PRE / "gateup_run.py"), str(out / "run")]


def _merger_cmd(out):
    return NICE + [sys.executable, "-I", "-B", "-W", "error::ResourceWarning", str(PRE / "merger/test_streaming_merger.py"), "-v"]


def _verify_census(out, rc, log):
    s = json.loads((out / "run/summary.json").read_text())
    plan = json.loads((PRE / "census_plan.json").read_text())
    want = {t: m["bytes"] for t, m in plan["models"].items()}
    ok = (rc == 0 and s["status"] == "completed" and s["tensor_records"] == 4 * 361 and s["get_requests"] == 524
          and s["body_bytes_read"] == 209163264 and s["session_dead"] is None
          and all(s["spent"].get(t) == b for t, b in want.items()) and s["spent"].get("__total__") == 209163264
          and len((out / "run/donor_tensors.jsonl").read_text().splitlines()) == 1444
          and len((out / "run/donor_pairs.jsonl").read_text().splitlines()) == 361)
    return ok, s


def _verify_gateup(out, rc, log):
    s = json.loads((out / "run/gateup_result.json").read_text())
    ok = (rc == 0 and s["status"] == "completed" and s.get("get_requests") == 2 and s.get("body_bytes_read") == 12582912
          and s.get("spent", {}).get("kat") == 6291456 and s.get("spent", {}).get("sage") == 6291456
          and s.get("local_aw_bytes") == 6291456 and s.get("session_dead") is None
          and set(s.get("donors", {})) == {"kat", "sage"})
    return ok, s


def _verify_merger(out, rc, log):
    text = Path(log).read_text(errors="replace")
    ok = rc == 0 and re.search(r"^Ran 9 tests? in", text, re.M) is not None and re.search(r"^OK\s*$", text, re.M) is not None
    peak = re.search(r"traced peak ([\d.]+) MiB", text)
    return ok, {"tests_ran": len(re.findall(r" \.\.\. ok$", text, re.M)), "log_tail": text[-3000:],
                "traced_peak_mib": float(peak.group(1)) if peak else None}


# ------------------------------------------------------------------------------------------------ reports
def _preserve(path: Path):
    return f"\n\n---\n\n## Earlier content of this file (superseded {now()})\n\n" + path.read_text() if path.exists() else ""


def _report_census(out, s, docs=DOCS):
    rows = [json.loads(l) for l in (out / "run/donor_tensors.jsonl").read_text().splitlines()]
    pairs = [json.loads(l) for l in (out / "run/donor_pairs.jsonl").read_text().splitlines()]
    refs = ["q36", "huihui", "aw", "base", "q35i", "ctl_grpo", "ctl_sherry"]
    donors = ["kat", "sage", "ornith", "huihui_aw"]
    fam = lambda n: re.sub(r"model\.language_model\.(layers\.\d+\.)?", "", n).replace(".weight", "")
    lines = [f"# Phase 5 P5-PRE — F1-like donor census (executed {time.strftime('%Y-%m-%d', time.gmtime())}; auto-generated by p5_thermal_watcher.py, numbers only)",
             "", "Labels: [V] computed from the run records. **Interpretation is pending a manual review**; nothing here is a lineage conclusion.", "",
             "## 1. Run [V]", "", f"- Output: `{out}/run/` (summary sha256 `{sha256(out / 'run/summary.json')}`).",
             f"- Status `{s['status']}`; records {s['tensor_records']} / {s['expected']}; GET {s['get_requests']} (+ the same number of HEAD);"
             f" body bytes {s['body_bytes_read']}; session dead: {s['session_dead']}.",
             f"- Spent per donor: {json.dumps({k: v for k, v in s['spent'].items()})} (plan: 52 290 816 each, 209 163 264 total).",
             f"- Tctl {s['tctl_start']} → max {s['tctl_max']} °C ({s['tctl_samples']} samples); max RSS {s['max_rss']} B; runner `{s['runner_sha256']}`.", "",
             "## 2. Bit equality with the F1 reference hashes (361 tensors per donor) [V]", "",
             "| donor | " + " | ".join(f"= {r}" for r in refs) + " | equal to none |", "|---|" + "---:|" * (len(refs) + 1)]
    for d in donors:
        rs = [r for r in rows if r["model"] == d]
        lines.append(f"| {d} | " + " | ".join(str(sum(1 for r in rs if ref in r["equal_to"])) for ref in refs) + f" | {sum(1 for r in rs if not r['equal_to'])} |")
    lines += ["", "## 3. Tensors equal to Qwen3.6 by family [V]", "", "| family (n) | " + " | ".join(donors) + " |", "|---|" + "---:|" * len(donors)]
    fams = sorted({fam(r["tensor"]) for r in rows})
    for f in fams:
        n = sum(1 for r in rows if r["model"] == "kat" and fam(r["tensor"]) == f)
        lines.append(f"| {f} ({n}) | " + " | ".join(str(sum(1 for r in rows if r["model"] == d and fam(r["tensor"]) == f and "q36" in r["equal_to"])) for d in donors) + " |")
    lines += ["", "## 4. Donor-to-donor statistics over the 361 tensors (medians) [V]", "", "| pair | bit-identical | equal elements | rel | cos |", "|---|---:|---:|---:|---:|"]
    for p in pairs[0]["pairs"] if pairs else []:
        v = [x["pairs"][p] for x in pairs]
        md = lambda k: st.median(y[k] for y in v if y[k] is not None)
        lines.append(f"| {p} | {sum(y['bit_identical'] for y in v)} | {md('equal_elements'):.4f} | {md('rel'):.3e} | {md('cos'):.6f} |")
    lines += ["", "## 5. Limits", "", "- Distances to Qwen3.6 and the other references are **not** computable: F1 kept only their hashes; they were not re-read.",
              "- 361 small tensors only (norms, routers, DeltaNet small tensors): lineage markers, not expert content.",
              "- Ornith is included only as a forensic reference, not as a merge candidate."]
    path = docs / "PHASE5_F1LIKE_CENSUS_REPORT.md"
    text = "\n".join(lines) + "\n" + _preserve(path)
    return text, path


def _report_gateup(out, s, docs=DOCS):
    lines = [f"# Phase 5 P5-PRE — KAT / Sage gate/up layout check (executed {time.strftime('%Y-%m-%d', time.gmtime())}; auto-generated by p5_thermal_watcher.py)",
             "", "Labels: [V] computed from the run record. Thresholds pre-registered in the plan: high >= 0.9, near zero |cos| <= 0.1.", "",
             f"- Output `{out}/run/gateup_result.json` (sha256 `{sha256(out / 'run/gateup_result.json')}`); status `{s['status']}`.",
             f"- Remote: GET {s.get('get_requests')}, body bytes {s.get('body_bytes_read')}, spent {json.dumps(s.get('spent'))}; local AgentWorld bytes {s.get('local_aw_bytes')} (slice sha256 equal to the F2-A records).",
             f"- Tctl {s.get('tctl_start')} → {s.get('tctl_end')} °C.", "",
             "| donor | cos(gate, A_gate) | cos(gate, A_up) | cos(up, A_up) | cos(up, A_gate) | cos(down, A_down) | decision |", "|---|---:|---:|---:|---:|---:|---|"]
    for d, v in s.get("donors", {}).items():
        c = v["cos"]
        lines.append(f"| {d} | {c['gate~A_gate']:.4f} | {c['gate~A_up']:.4f} | {c['up~A_up']:.4f} | {c['up~A_gate']:.4f} | {c['down~A_down']:.4f} | **{v['decision']}** |")
    lines += ["", "Relative distances and slice hashes are in the result file. This checks only the value layout of one expert of one layer; "
              "it is not evidence of semantic compatibility, and no task vector, delta or variant was produced."]
    path = docs / "PHASE5_KAT_SAGE_GATE_UP_REPORT.md"
    return "\n".join(lines) + "\n" + _preserve(path), path


def _report_merger(out, s, docs=DOCS):
    lines = [f"# Phase 5 P5-PRE — synthetic streaming merger (executed {time.strftime('%Y-%m-%d', time.gmtime())}; auto-generated by p5_thermal_watcher.py)",
             "", "Synthetic arrays only; no real weight, checkpoint, delta or calibration data.", "",
             f"- Prototype `streaming_merger.py` `{PINS[PRE / 'merger/streaming_merger.py']}`; tests `{PINS[PRE / 'merger/test_streaming_merger.py']}`.",
             f"- Tests passed: {s['tests_ran']} / 9; traced memory peak of the streaming test: {s['traced_peak_mib']} MiB.",
             f"- Full log: `{out}/stdout.log` (sha256 `{sha256(out / 'stdout.log')}`).", "", "```", s["log_tail"].strip(), "```", "",
             "Passing synthetic tests says nothing about the quality of a real merge and authorises none."]
    path = docs / "PHASE5_SYNTHETIC_MERGER_REPORT.md"
    return "\n".join(lines) + "\n" + _preserve(path), path


def production_phases():
    return [Phase("census", "RUNNING_CENSUS", _census_cmd, _verify_census, _report_census),
            Phase("gate_up", "RUNNING_GATE_UP", _gateup_cmd, _verify_gateup, _report_gateup),
            Phase("synthetic_merger", "RUNNING_SYNTHETIC_MERGER", _merger_cmd, _verify_merger, _report_merger,
                  cwd=PRE / "merger", env_extra=lambda out: {"QWSE_TEST_TMP": str(out / "tmp")})]



# ------------------------------------------------------------------------------------------------ watcher
STATE_KEYS = {"state", "phases"}
PHASE_STATUSES = {"pending", "running", "completed", "failed", "stopped_thermal", "interrupted"}


class Watcher:
    def __init__(self, state_dir=STATE_DIR, env=None, phases=None, interval=30.0, poll=tg.INTERVAL_S,
                 report_paths=None, exec_report=None, max_checks=None, term_grace=None):
        self.dir = Path(state_dir)
        self.env = env or Env()
        self.phases = phases if phases is not None else production_phases()
        self.interval, self.poll, self.max_checks = interval, poll, max_checks
        self.term_grace = dict(TERM_GRACE, **(term_grace or {}))
        self.allowed_files = set(report_paths if report_paths is not None else
                                 [DOCS / "PHASE5_F1LIKE_CENSUS_REPORT.md", DOCS / "PHASE5_KAT_SAGE_GATE_UP_REPORT.md",
                                  DOCS / "PHASE5_SYNTHETIC_MERGER_REPORT.md", DOCS / "PHASE5_PRE_EXECUTION_REPORT.md"])
        self.exec_report = Path(exec_report) if exec_report else DOCS / "PHASE5_PRE_EXECUTION_REPORT.md"
        self.prev_procs, self.prev_swap, self.prev_t = None, None, None
        self.lock_fd = None
        self.wait_level = "ok"                                        # last thermal level seen while waiting

    # -- writes are confined to the state directory and the four report files
    def _allowed(self, path):
        p = Path(path).resolve()
        return p in {Path(x).resolve() for x in self.allowed_files} or str(p).startswith(str(self.dir.resolve()) + os.sep)

    def write(self, path, text, append=False):
        if not self._allowed(path):
            raise PermissionError(f"watcher may not write {path}")
        path = Path(path)
        if append:
            with open(path, "a") as fh:
                fh.write(text)
                fh.flush()
                os.fsync(fh.fileno())
            return
        tmp = path.with_name(f".{path.name}.tmp")
        with open(tmp, "w") as fh:
            fh.write(text)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)

    def save(self, state):
        state["updated"] = now()
        self.write(self.dir / "state.json", json.dumps(state, indent=1))

    def log(self, row):
        self.write(self.dir / "checks.jsonl", json.dumps(row) + "\n", append=True)

    def event(self, kind, **kw):
        row = {"t": now(), "event": kind, **kw}
        self.log(row)
        print(json.dumps(row), flush=True)

    # -- lock and recovery
    def acquire(self):
        self.dir.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.lock_fd = os.open(self.dir / "watcher.lock", os.O_RDWR | os.O_CREAT, 0o600)
        try:
            fcntl.flock(self.lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            os.close(self.lock_fd)
            self.lock_fd = None
            return False
        return True

    def release(self):
        if self.lock_fd is not None:
            fcntl.flock(self.lock_fd, fcntl.LOCK_UN)
            os.close(self.lock_fd)
            self.lock_fd = None

    def _boot_id(self):
        try:
            return self.env.boot_id()
        except Exception as e:                                        # noqa: BLE001
            return f"unknown ({type(e).__name__})"

    def load_or_init(self):
        f = self.dir / "state.json"
        if not f.exists():
            stray = [p.name for p in self.dir.iterdir() if p.is_dir()]
            if stray:                                                 # outputs without state: state lost
                st_ = {"state": "FAILED", "reason": f"state lost: phase outputs present without state.json {stray}",
                       "phases": {}, "requires": "full verification before any resumption"}
                self.save(st_)
                return None
            st_ = {"state": "WAITING_FOR_THERMAL", "started": now(), "pid": os.getpid(), "boot_id": self._boot_id(),
                   "waiting_seconds": 0.0, "thermal_warnings": 0,
                   "phases": {p.key: {"status": "pending"} for p in self.phases}}
            self.save(st_)
            return st_
        try:
            st_ = json.loads(f.read_text())
            if not isinstance(st_, dict) or not STATE_KEYS <= set(st_) or not isinstance(st_["phases"], dict) \
                    or any(not isinstance(v, dict) or v.get("status") not in PHASE_STATUSES for v in st_["phases"].values()):
                raise ValueError("state does not have the expected structure")
        except (OSError, ValueError) as e:
            self.save({"state": "FAILED", "reason": f"corrupt or unreadable state: {e}", "phases": {},
                       "requires": "full verification before any resumption"})
            return None
        if st_.get("state") in ("COMPLETED", "FAILED", "PAUSED_THERMAL"):
            return None                                               # terminal: never restarted automatically
        boot = self._boot_id()
        why = "reboot" if st_.get("boot_id") and st_.get("boot_id") != boot else "crash or kill"
        st_["state"], st_["reason"] = "FAILED", f"previous watcher (pid {st_.get('pid')}) ended in state {st_.get('state')} ({why})"
        for v in st_.get("phases", {}).values():
            if v.get("status") == "running":
                v["status"] = "interrupted"
        st_["requires"] = "full verification before any resumption"
        self.save(st_)
        return None

    # -- readings
    def reading(self):
        """A validated Tctl, or tg.SensorError for anything else (probe exception, wrong type, NaN, out of range)."""
        try:
            v = self.env.tctl()
        except tg.SensorError:
            raise
        except Exception as e:                                        # noqa: BLE001
            raise tg.SensorError(f"sensor read failed: {type(e).__name__}: {e}") from None
        return validate_celsius(v)

    # -- readiness
    def integrity(self):
        problems = []
        for p, h in self.env.pins.items():
            try:
                if sha256(p) != h:
                    problems.append(f"hash {p}")
            except OSError as e:
                problems.append(f"missing {p}: {e}")
        try:
            lines = [l for l in Path(self.env.runner).read_text().splitlines() if l.startswith("AUTHORISED_SESSIONS")]
            if lines != ["AUTHORISED_SESSIONS: frozenset = frozenset()"]:
                problems.append(f"runner not locked: {lines}")
        except OSError as e:
            problems.append(f"runner unreadable: {e}")
        return problems

    def _probe(self, name, fn, reasons):
        try:
            return fn()
        except Exception as e:                                        # noqa: BLE001
            reasons.append(f"probe {name} failed: {type(e).__name__}")
            return None

    def check(self, own_pids=()):
        row = {"t": now()}
        reasons = []
        try:
            row["tctl"] = self.reading()
            if row["tctl"] >= READY_C:
                reasons.append(f"Tctl {row['tctl']}")
            level = "stop-level" if row["tctl"] >= tg.PERSIST_C else "warn" if row["tctl"] >= tg.WARN_C else "ok"
        except tg.SensorError as e:
            row["tctl_error"] = str(e)
            reasons.append("Tctl unreadable")
            level = "sensor-error"
        row["thermal"] = level
        if level != self.wait_level and level != "ok":                # explicit, edge-triggered thermal events
            self.event("thermal_warning" if level in ("warn", "stop-level") else "sensor_error", context="waiting",
                       tctl=row.get("tctl"), level=level, detail=row.get("tctl_error"),
                       action="none: no QWSE activity is running; readiness not met")
        self.wait_level = level
        load = self._probe("load1", self.env.load1, reasons)
        if load is not None:
            row["load1"] = load
            if load >= 4:
                reasons.append(f"load1 {load}")
        mem = self._probe("meminfo", self.env.meminfo, reasons)
        if mem is not None:
            row["memavail_mib"] = mem.get("MemAvailable", 0) // 2**20
            if mem.get("MemAvailable", 0) < 4 * 2**30:
                reasons.append(f"MemAvailable {row['memavail_mib']} MiB")
        t = self.env.clock()
        procs = self._probe("procs", self.env.procs, reasons)
        swap = self._probe("swap", self.env.swap_pages, reasons)
        me = {os.getpid(), *own_pids}
        if procs is not None:
            comp = sorted({c for pid, (c, cmd, _) in procs.items() if pid not in me and (COMPILERS.match(c) or CMDLINE_COMPILE.search(cmd))})
            if comp:
                reasons.append(f"compilation: {comp[:6]}")
            other = sorted({cmd.split()[1] if len(cmd.split()) > 1 else c for pid, (c, cmd, _) in procs.items()
                            if pid not in me and OTHER_ACTIVITY.search(cmd)})
            if other:
                reasons.append(f"other F2/P5 activity: {other[:4]}")
        if procs is None or swap is None or self.prev_procs is None:
            if procs is not None and swap is not None:
                reasons.append("no CPU/swap baseline yet")
        else:
            dt = max(t - self.prev_t, 1e-3)
            hot = sorted(((100 * (v[2] - self.prev_procs[pid][2]) / self.env.clk_tck / dt, v[0]) for pid, v in procs.items()
                          if pid in self.prev_procs and pid not in me), reverse=True)
            row["top_cpu"] = [[round(c, 1), n] for c, n in hot[:3]]
            if hot and hot[0][0] > 50:
                reasons.append(f"process above 50 % CPU: {row['top_cpu'][0]}")
            rate = (swap - self.prev_swap) * 4096 / dt
            row["swap_bps"] = round(rate)
            if rate > 256 * 1024:
                reasons.append(f"swap traffic {round(rate / 1024)} KiB/s")
        if procs is not None and swap is not None:
            self.prev_procs, self.prev_swap, self.prev_t = procs, swap, t
        else:
            self.prev_procs = self.prev_swap = self.prev_t = None
        integ = self._probe("integrity", self.integrity, reasons)
        if integ:
            reasons.append(f"integrity: {integ[:3]}")
        row["ok"], row["reasons"] = not reasons, reasons
        return row

    def wait_ready(self, state, label):
        good, n = 0, 0
        while good < 3:
            if self.max_checks is not None and n >= self.max_checks:
                return False
            row = self.check()
            n += 1
            good = good + 1 if row["ok"] else 0
            if row.get("thermal") in ("warn", "stop-level"):
                state["thermal_warnings"] = state.get("thermal_warnings", 0) + 1
            row.update(state=state["state"], next=label, consecutive_ok=good)
            self.log(row)
            if good < 3:
                self.env.sleep(self.interval)
                state["waiting_seconds"] = state.get("waiting_seconds", 0) + self.interval
        state["ready_at"] = row["t"]
        return True

    # -- stopping the launched activity only
    def stop_child(self, proc, grace, why):
        """SIGTERM, then SIGKILL after `grace`, to the launched process group and its verified descendants only."""
        signalled = []

        def targets():
            t = {}
            s = proc_stat(proc.pid)
            if s is not None and s[1] == proc.pid:                    # our child is still its own group leader
                t["group"] = proc.pid
            t["pids"] = {pid: start for pid, start in descendants(proc.pid).items()}
            return t

        def send(sig, t):
            if "group" in t:
                try:
                    os.killpg(t["group"], sig)
                    signalled.append([sig.name, "group", t["group"]])
                except ProcessLookupError:
                    pass
            for pid, start in t["pids"].items():
                s = proc_stat(pid)
                if s is None or s[2] != start:                        # gone, or the pid was reused
                    continue
                if "group" in t and s[1] == t["group"]:
                    continue                                          # already covered by the group signal
                try:
                    os.kill(pid, sig)
                    signalled.append([sig.name, "pid", pid])
                except ProcessLookupError:
                    pass

        t0 = targets()
        send(signal.SIGTERM, t0)
        deadline = self.env.clock() + grace
        while proc.poll() is None and self.env.clock() < deadline:
            self.env.sleep(0.1)
        left = {pid: s for pid, s in t0["pids"].items() if (proc_stat(pid) or (0, 0, None))[2] == s}
        alive = proc.poll() is None
        if alive or left:
            # the group is signalled again only while the child or a verified member of that group still exists,
            # so a pgid can never be confused with a reused pid
            grp = "group" in t0 and (alive or any((proc_stat(pid) or (0, -1, 0))[1] == t0["group"] for pid in left))
            send(signal.SIGKILL, {"group": t0["group"], "pids": left} if grp else {"pids": left})
        try:
            proc.wait(5)
        except subprocess.TimeoutExpired:
            pass
        self.event("stop", reason=why, signalled=signalled, child=proc.pid)
        return signalled

    # -- running a phase under the thermal policy
    def run_phase(self, ph, state):
        out = self.dir / f"{ph.key}_{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}"
        out.mkdir(mode=0o700)
        pstate = state["phases"][ph.key]
        pstate.update(status="running", out_dir=str(out), started=now())
        state["state"] = ph.state
        self.save(state)
        env = dict(os.environ)
        if ph.env_extra:
            env.update(ph.env_extra(out))
            Path(env["QWSE_TEST_TMP"]).mkdir(mode=0o700, exist_ok=True) if "QWSE_TEST_TMP" in env else None
        logf = out / "stdout.log"
        ev, fresh = tg.Evaluator(), tg.Freshness(tg.STALE_S)
        stopped, temps, warnings, proc = None, [], 0, None
        try:
            with open(logf, "w") as fh:
                parent = os.getpid()
                proc = subprocess.Popen(ph.cmd(out), cwd=str(ph.cwd), stdout=fh, stderr=subprocess.STDOUT, env=env,
                                        preexec_fn=lambda: _child_setup(parent))
                pstate.update(child_pid=proc.pid)
                self.save(state)
                last = "ok"
                while proc.poll() is None:
                    self.env.sleep(self.poll)
                    if proc.poll() is not None:
                        break
                    t = self.env.clock()
                    try:
                        c = self.reading()
                        fresh.check(t, c)
                    except tg.SensorError as e:                       # fail-safe: no activity without thermal control
                        temps.append(None)
                        stopped = ("sensor", f"sensor error during the phase: {e}")
                        self.stop_child(proc, self.term_grace["sensor"], stopped[1])
                        break
                    temps.append(c)
                    level, why = ev.step(t, c)
                    if level == "warn":
                        warnings += 1
                        if last != "warn":
                            self.event("thermal_warning", context=ph.key, tctl=c, detail=why)
                    elif level == "stop":
                        kind = "immediate" if c >= tg.IMMEDIATE_C else "persistent"
                        stopped = (kind, why)
                        self.event("thermal_stop", context=ph.key, tctl=c, detail=why)
                        self.stop_child(proc, self.term_grace[kind], why)
                        break
                    last = level
                rc = proc.wait()
        except BaseException as e:                                    # watcher exception or signal: stop the child first
            if proc is not None and proc.poll() is None:
                self.stop_child(proc, self.term_grace["watcher_exit"], f"watcher exiting: {type(e).__name__}")
            pstate.update(status="interrupted", ended=now(), reason=f"watcher exited during the phase: {type(e).__name__}: {e}")
            state["state"], state["reason"] = "FAILED", f"watcher exited during phase {ph.key}"
            self.save(state)
            raise
        self.prev_procs = self.prev_swap = self.prev_t = None             # fresh CPU/swap baseline after every phase
        vals = [x for x in temps if x is not None]
        pstate.update(exit_code=rc, ended=now(), tctl_max=max(vals) if vals else None, tctl_samples=len(vals),
                      thermal_warning_samples=warnings)
        if stopped:
            pstate.update(status="stopped_thermal", reason=stopped[1], stop_kind=stopped[0])
            state["state"] = "PAUSED_THERMAL"
            self.save(state)
            return False
        try:
            ok, info = ph.verify(out, rc, logf)
        except Exception as e:                                        # noqa: BLE001
            ok, info = False, {"verify_error": f"{type(e).__name__}: {e}"}
        if not ok:
            status = str(info.get("status", "")) if isinstance(info, dict) else ""
            thermal = status.startswith("stopped") or "thermal stop" in status
            pstate.update(status="stopped_thermal" if thermal else "failed",
                          reason=info.get("status") if isinstance(info, dict) else None,
                          detail=json.dumps(info, default=str)[:2000])
            state["state"] = "PAUSED_THERMAL" if thermal else "FAILED"
            self.save(state)
            return False
        text, path = ph.report(out, info)
        self.write(path, text)
        if not Path(path).is_file() or Path(path).stat().st_size == 0:
            pstate.update(status="failed", reason="report not written")
            state["state"] = "FAILED"
            self.save(state)
            return False
        pstate.update(status="completed", report=str(path), report_sha256=sha256(path),
                      summary={k: v for k, v in info.items() if k not in ("log_tail",)} if isinstance(info, dict) else None)
        state["state"] = "WAITING_FOR_THERMAL"
        self.save(state)
        return True

    def final_report(self, state):
        rows = [json.loads(l) for l in (self.dir / "checks.jsonl").read_text().splitlines()] if (self.dir / "checks.jsonl").exists() else []
        temps = [r["tctl"] for r in rows if isinstance(r.get("tctl"), (int, float)) and "phase" not in r and "event" not in r]
        events = [r for r in rows if "event" in r]
        lines = ["", "", "---", "", f"## Watcher run ({state.get('started')} → {now()}; auto-generated by p5_thermal_watcher.py)", "",
                 f"- Final state: **{state['state']}**{(' — ' + state['reason']) if state.get('reason') else ''}.",
                 f"- Readiness checks: {len(temps)}; time spent waiting: about {state.get('waiting_seconds', 0):.0f} s.",
                 f"- Tctl during waiting: min {min(temps) if temps else None}, median {st.median(temps) if temps else None}, max {max(temps) if temps else None} °C.",
                 f"- Thermal events: {sum(1 for r in events if r['event'] == 'thermal_warning')} warning, "
                 f"{sum(1 for r in events if r['event'] == 'thermal_stop')} stop, {sum(1 for r in events if r['event'] == 'sensor_error')} sensor error.", ""]
        lines += ["| phase | status | started | ended | exit | Tctl max | report |", "|---|---|---|---|---|---|---|"]
        for k, v in state["phases"].items():
            lines.append(f"| {k} | {v.get('status')} | {v.get('started', '')} | {v.get('ended', '')} | {v.get('exit_code', '')} | {v.get('tctl_max', '')} | {v.get('report', '')} |")
        lines += ["", "Interpretation of the census and gate/up numbers is pending a manual review. claude.md and the decision log are "
                  "updated only after that review."]
        self.write(self.exec_report, "\n".join(lines) + "\n", append=True)

    def run(self):
        if not self.acquire():
            print("another watcher holds the lock; exiting", flush=True)
            return 3

        def _term(signum, _f):
            raise SystemExit(128 + signum)
        old = {s: signal.signal(s, _term) for s in (signal.SIGTERM, signal.SIGHUP)}
        try:
            state = self.load_or_init()
            if state is None:
                print("state is terminal, interrupted or corrupt; nothing restarted (see state.json)", flush=True)
                return 2
            for ph in self.phases:
                p = state["phases"][ph.key]
                if p["status"] == "completed":
                    continue
                if p["status"] != "pending":
                    state["state"], state["reason"] = "FAILED", f"phase {ph.key} in status {p['status']}"
                    self.save(state)
                    break
                state["state"] = "WAITING_FOR_THERMAL"
                self.save(state)
                if not self.wait_ready(state, ph.key):
                    state["state"], state["reason"] = "FAILED", "max_checks reached (test bound)"
                    self.save(state)
                    break
                state["state"] = "READY"
                self.save(state)
                if not self.run_phase(ph, state):
                    break
            else:
                state["state"] = "COMPLETED"
                self.save(state)
            self.final_report(state)
            return 0 if state["state"] == "COMPLETED" else 1
        finally:
            for s, h in old.items():
                signal.signal(s, h)
            self.release()


def main(argv):
    if len(argv) == 2 and argv[1] == "run":
        return Watcher().run()
    if len(argv) == 2 and argv[1] == "status":
        f = STATE_DIR / "state.json"
        print(f.read_text() if f.exists() else "no state")
        return 0
    print(__doc__)
    return 64


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
