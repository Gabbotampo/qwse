#!/usr/bin/env python3
"""Task broker: restores the frozen harness's per-program resource limits without giving the sandbox the systemd bus
(Phase 4, 2026-11-21; docs/phase4/PHASE4_TASK_BROKER_DESIGN.md).

The frozen bench_quality.run_sandboxed wraps every scored program in
    systemd-run --user --scope --quiet -p MemoryMax=1500M -p MemorySwapMax=0 -p TasksMax=256 <its bwrap command>
when `systemd-run` is on PATH and XDG_RUNTIME_DIR is set. Inside the private sandbox there is no user bus. The
broker supplies both: a client named `systemd-run` on the sandbox's PATH, and an XDG_RUNTIME_DIR that holds only the
broker's socket. The client forwards the harness's exact argv; the broker accepts it only if it is EXACTLY the
frozen command (fixed executable, fixed options, fixed properties; only the work directory, which must lie in the
run's workspace, and the harness's own command string vary), then starts the program itself:

    systemd-run --user --scope --quiet --unit=<broker-chosen> --slice=<run slice>
        -p MemoryMax=1500M -p MemorySwapMax=0 -p TasksMax=256          (the frozen values, never the client's)
        -p BindsTo=<run scope> -p After=<run scope> -p BindsTo=<guard service>
        -- <the private sandbox (qwse_sandbox)> /usr/bin/bwrap <the frozen inner arguments>

Hierarchy: <run slice> (MemoryMax=11G) contains the run scope (broker + sandboxed harness) and every program scope,
so the 11 GiB cap covers everything; each program scope carries the frozen per-program cgroup limits; BindsTo makes
every program stop when the run scope stops (thermal guard stop, guard death through the run scope's own BindsTo,
broker death emptying the scope). The broker never runs a shell and accepts no unit name, property, slice,
executable, environment, directory or mount from the client.

  qwse_broker.py serve --run-id ID --slice S --run-unit U --guard-unit G --workspace WS --sock-dir D
                       [--sandbox-json FILE] -- <sandbox command...>
        (QWSE_BROKER_TOKEN in the environment; run as the payload of the guarded run scope)
  qwse_broker.py client ...      (installed as `systemd-run` inside the sandbox)
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import secrets
import select
import signal
import socket
import struct
import subprocess
import sys
import threading
import time
from pathlib import Path

PROTOCOL = 1
FROZEN_PREFIX = ["systemd-run", "--user", "--scope", "--quiet", "-p", "MemoryMax=1500M", "-p", "MemorySwapMax=0",
                 "-p", "TasksMax=256"]
LIMITS = {"MemoryMax": "1500M", "MemorySwapMax": "0", "TasksMax": "256"}      # benchmarks/harness/bench_quality.py
SESSION_MEMORY_MAX = "11G"
BWRAP = "/usr/bin/bwrap"
MAX_REQUEST = 1 << 20
MAX_OUTPUT = 16 << 20
SYSTEMCTL = "systemctl"
SYSTEMD_RUN = "systemd-run"


def frozen_inner(w: str, cmd: str, home: str) -> list[str]:
    """The exact bwrap argv of bench_quality.run_sandboxed (frozen), for work directory w and command cmd."""
    return ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
            "--bind", w, w, "--chdir", w, "--unshare-all", "--die-with-parent", "--new-session",
            "--setenv", "HOME", w,
            "--setenv", "PATH", ":".join([f"{home}/.cargo/bin", f"{home}/.nix-profile/bin", "/usr/local/bin", "/usr/bin",
                                         "/usr/lib/jvm/default/bin"]),
            "--setenv", "RUSTUP_HOME", f"{home}/.rustup",
            "--setenv", "CARGO_HOME", f"{home}/.cargo",
            "--unsetenv", "LD_LIBRARY_PATH", "bash", "-c", cmd]


class Refused(Exception):
    pass


def validate(argv, ws: str, home: str) -> tuple[str, str]:
    """(work dir, command) if argv is exactly the frozen systemd-run command; Refused otherwise."""
    if not isinstance(argv, list) or not all(isinstance(a, str) for a in argv):
        raise Refused("argv must be a list of strings")
    if argv[:len(FROZEN_PREFIX)] != FROZEN_PREFIX:
        raise Refused("not the frozen systemd-run invocation (options or properties differ)")
    inner = argv[len(FROZEN_PREFIX):]
    if len(inner) != len(frozen_inner("w", "c", home)):
        raise Refused("unexpected number of arguments")
    w, cmd = inner[12] if len(inner) > 12 else "", inner[-1]
    if inner != frozen_inner(w, cmd, home):
        raise Refused("not the frozen sandbox command (executable or options differ)")
    if "\0" in cmd or len(cmd) > 65536:
        raise Refused("command string refused")
    wr = os.path.realpath(w)
    if not os.path.isabs(w) or wr != os.path.normpath(w) or not wr.startswith(os.path.realpath(ws) + "/"):
        raise Refused("work directory outside the run's workspace")
    st = os.lstat(wr)
    if not os.path.isdir(wr) or st.st_uid != os.getuid():
        raise Refused("work directory missing or not owned")
    return wr, cmd


# ------------------------------------------------------------------ server
class Broker:
    def __init__(self, a, sandbox_prefix_for):
        self.a, self.token = a, os.environ.get("QWSE_BROKER_TOKEN", "")
        if len(self.token) < 32:
            raise SystemExit("QWSE_BROKER_TOKEN missing or too short")
        self.sandbox_prefix_for = sandbox_prefix_for
        self.home = str(Path.home())
        self.seen, self.n, self.active = set(), 0, None
        self.lock = threading.Lock()
        self.log_path = Path(a.sock_dir) / "broker.log"
        self.sandbox_pid = None
        self.bwrap_sha = hashlib.sha256(Path(BWRAP).read_bytes()).hexdigest()

    def log(self, **kw):
        with open(self.log_path, "a") as f:
            f.write(json.dumps({"t": time.strftime("%F %T"), **kw}) + "\n")

    def peer_ok(self, conn) -> tuple[bool, str]:
        pid, uid, gid = struct.unpack("3i", conn.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i")))
        if uid != os.getuid():
            return False, "peer uid differs"
        p = pid
        for _ in range(64):                          # the peer must descend from this run's sandbox
            if p == self.sandbox_pid:
                break
            try:
                p = int(Path(f"/proc/{p}/stat").read_text().rsplit(")", 1)[1].split()[1])
            except (OSError, ValueError, IndexError):
                return False, "peer process vanished"
            if p <= 1:
                return False, "peer is not inside this run's sandbox"
        else:
            return False, "peer ancestry too deep"
        return True, str(pid)

    def handle(self, conn):
        try:
            ok, why = self.peer_ok(conn)
            if not ok:
                return self.reply(conn, None, "refused", why)
            buf = b""
            while not buf.endswith(b"\n"):
                chunk = conn.recv(65536)
                if not chunk:
                    return
                buf += chunk
                if len(buf) > MAX_REQUEST:
                    return self.reply(conn, None, "refused", "request too large")
            try:
                req = json.loads(buf)
            except ValueError:
                return self.reply(conn, None, "refused", "malformed request")
            if not isinstance(req, dict) or set(req) != {"v", "run_id", "token", "req_id", "op", "argv"}:
                return self.reply(conn, None, "refused", "unexpected request fields")
            rid = req.get("req_id")
            if req["v"] != PROTOCOL:
                return self.reply(conn, rid, "refused", "protocol version")
            if req["run_id"] != self.a.run_id or not secrets.compare_digest(str(req["token"]), self.token):
                return self.reply(conn, rid, "refused", "run identity or token")
            if req["op"] != "run_scored":
                return self.reply(conn, rid, "refused", "unknown operation")
            if not isinstance(rid, str) or not re.fullmatch(r"[0-9a-f]{32}", rid):
                return self.reply(conn, rid, "refused", "bad request id")
            with self.lock:
                if rid in self.seen:
                    return self.reply(conn, rid, "refused", "duplicate request")
                self.seen.add(rid)
                if self.active is not None:
                    return self.reply(conn, rid, "refused", "another program is running")
                try:
                    w, cmd = validate(req["argv"], self.a.workspace, self.home)
                except (Refused, OSError) as e:
                    self.log(event="refused", req_id=rid, reason=str(e))
                    return self.reply(conn, rid, "refused", str(e))
                self.n += 1
                unit = f"qwse-prog-{re.sub(r'[^A-Za-z0-9]', '', self.a.run_id)[:40]}-{self.n}"
                self.active = unit
            try:
                self.run(conn, rid, unit, w, cmd)
            finally:
                with self.lock:
                    self.active = None
        except (OSError, BrokenPipeError):
            pass
        finally:
            conn.close()

    def run(self, conn, rid, unit, w, cmd):
        if hashlib.sha256(Path(BWRAP).read_bytes()).hexdigest() != self.bwrap_sha:
            return self.reply(conn, rid, "refused", "bwrap changed during the run")
        argv = [SYSTEMD_RUN, "--user", "--scope", "--quiet", f"--unit={unit}", f"--slice={self.a.slice}",
                "--description=qwse scored program",
                *sum((["-p", f"{k}={v}"] for k, v in LIMITS.items()), []),
                "-p", f"BindsTo={self.a.run_unit}", "-p", f"After={self.a.run_unit}", "-p", f"BindsTo={self.a.guard_unit}",
                "--", *self.sandbox_prefix_for(w), BWRAP, *frozen_inner(w, cmd, self.home)[1:]]
        self.log(event="start", req_id=rid, unit=unit, workdir=w)
        p = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             start_new_session=False, env=self.child_env())
        out = {"stdout": b"", "stderr": b""}
        def pump(name, f):
            while True:
                b = f.read(65536)
                if not b:
                    break
                if len(out[name]) < MAX_OUTPUT:
                    out[name] += b[:MAX_OUTPUT - len(out[name])]
        ts = [threading.Thread(target=pump, args=(k, f), daemon=True) for k, f in (("stdout", p.stdout), ("stderr", p.stderr))]
        for t in ts:
            t.start()
        while p.poll() is None:                    # the client vanished (timeout kill): stop the program's unit
            r, _, _ = select.select([conn], [], [], 0.5)
            if r and conn.recv(65536, socket.MSG_PEEK) and conn.recv(65536):
                continue                           # unexpected extra bytes from the client: discarded
            if r and not conn.recv(1, socket.MSG_PEEK):
                self.stop_unit(unit)
                self.log(event="client_gone", req_id=rid, unit=unit)
                p.wait()
                return
        for t in ts:
            t.join(5)
        self.stop_unit(unit)                       # nothing of the program may outlive it (leftover children)
        self.log(event="end", req_id=rid, unit=unit, rc=p.returncode)
        self.reply(conn, rid, "ok", None, p.returncode, out["stdout"].decode(errors="replace"),
                   out["stderr"].decode(errors="replace"))

    def child_env(self):
        e = dict(os.environ)
        e.pop("QWSE_BROKER_TOKEN", None)
        return e

    def stop_unit(self, unit):
        subprocess.run([SYSTEMCTL, "--user", "stop", f"{unit}.scope"], capture_output=True, timeout=60)

    def reply(self, conn, rid, status, reason, rc=None, stdout="", stderr=""):
        try:
            conn.sendall((json.dumps({"v": PROTOCOL, "req_id": rid, "status": status, "reason": reason,
                                      "exit_code": rc, "stdout": stdout, "stderr": stderr}) + "\n").encode())
        except OSError:
            pass

    def cleanup(self):
        r = subprocess.run([SYSTEMCTL, "--user", "list-units", "--all", "--no-legend", "--plain",
                            f"qwse-prog-{re.sub(r'[^A-Za-z0-9]', '', self.a.run_id)[:40]}-*.scope"],
                           capture_output=True, text=True)
        for line in r.stdout.splitlines():
            u = line.split()[0] if line.split() else ""
            if u.endswith(".scope"):
                subprocess.run([SYSTEMCTL, "--user", "stop", u], capture_output=True, timeout=60)


def serve(argv) -> int:
    import argparse
    sep = argv.index("--")
    ap = argparse.ArgumentParser()
    for k in ("--run-id", "--slice", "--run-unit", "--guard-unit", "--workspace", "--sock-dir", "--sandbox-json"):
        ap.add_argument(k, required=k != "--sandbox-json")
    a = ap.parse_args(argv[:sep])
    cmd = argv[sep + 1:]
    own = Path("/proc/self/cgroup").read_text().strip()
    if not own.endswith(f"/{a.run_unit}"):
        print(f"broker not inside {a.run_unit}: {own}", file=sys.stderr)
        return 3
    r = subprocess.run([SYSTEMCTL, "--user", "set-property", "--runtime", a.slice, f"MemoryMax={SESSION_MEMORY_MAX}"],
                       capture_output=True, text=True)
    cg = subprocess.run([SYSTEMCTL, "--user", "show", "-p", "ControlGroup", "--value", a.slice],
                        capture_output=True, text=True).stdout.strip()
    try:
        if r.returncode != 0 or int(Path(f"/sys/fs/cgroup{cg}/memory.max").read_text()) != 11 * 2 ** 30:
            raise ValueError
    except (OSError, ValueError):
        print("session slice limit not in place", file=sys.stderr)
        return 3
    sp = json.loads(Path(a.sandbox_json).read_text()) if a.sandbox_json else None

    def sandbox_prefix_for(w):          # the private sandbox for a program: same view as the harness's
        return sp["prefix"] if sp else []

    b = Broker(a, sandbox_prefix_for)
    d = Path(a.sock_dir)
    st = os.lstat(d)
    if d.is_symlink() or st.st_uid != os.getuid() or st.st_mode & 0o077:
        print("socket directory not private", file=sys.stderr)
        return 3
    path = d / "broker.sock"
    old = os.umask(0o177)
    srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    srv.bind(str(path))
    os.umask(old)
    os.chmod(path, 0o600)
    srv.listen(8)
    srv.settimeout(0.5)
    b.log(event="serve", run_id=a.run_id, slice=a.slice, run_unit=a.run_unit)
    child = subprocess.Popen(cmd)
    b.sandbox_pid = child.pid
    stop = threading.Event()

    def on_term(sig, frm):
        stop.set()
        try:
            child.terminate()
        except OSError:
            pass
    signal.signal(signal.SIGTERM, on_term)
    try:
        while child.poll() is None and not stop.is_set():
            try:
                conn, _ = srv.accept()
            except socket.timeout:
                continue
            threading.Thread(target=b.handle, args=(conn,), daemon=True).start()
    finally:
        srv.close()
        try:
            path.unlink()
        except OSError:
            pass
        b.cleanup()
        rc = child.wait()
        b.log(event="exit", rc=rc)
    return rc


# ------------------------------------------------------------------ client (named `systemd-run` in the sandbox)
CLIENT = r'''#!/usr/bin/python3 -S
import json, os, socket, sys, secrets
s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
try:
    s.connect(os.environ["QWSE_BROKER_SOCKET"])
except (KeyError, OSError) as e:
    print(f"qwse broker unavailable: {e}", file=sys.stderr); sys.exit(125)
req = {"v": 1, "run_id": os.environ.get("QWSE_BROKER_RUN_ID", ""), "token": os.environ.get("QWSE_BROKER_TOKEN", ""),
       "req_id": secrets.token_hex(16), "op": "run_scored", "argv": ["systemd-run", *sys.argv[1:]]}
s.sendall((json.dumps(req) + "\n").encode())
buf = b""
while not buf.endswith(b"\n"):
    c = s.recv(1 << 20)
    if not c:
        print("qwse broker closed the connection", file=sys.stderr); sys.exit(125)
    buf += c
r = json.loads(buf)
if r["status"] != "ok":
    print(f"qwse broker refused: {r['reason']}", file=sys.stderr); sys.exit(125)
sys.stdout.write(r["stdout"]); sys.stderr.write(r["stderr"])
sys.exit(r["exit_code"] if isinstance(r["exit_code"], int) and 0 <= r["exit_code"] < 256 else 125)
'''


def install_client(bin_dir: Path) -> Path:
    bin_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    p = bin_dir / "systemd-run"
    p.write_text(CLIENT)
    os.chmod(p, 0o500)
    return p


if __name__ == "__main__":
    if sys.argv[1:2] == ["serve"]:
        sys.exit(serve(sys.argv[2:]))
    print(__doc__.split("\n\n")[-1], file=sys.stderr)
    sys.exit(2)
