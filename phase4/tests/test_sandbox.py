"""Tests of scripts/qwse_sandbox.py: the preventive bubblewrap sandbox must make writes outside the workspace
IMPOSSIBLE (not merely detected). SYNTHETIC directories only: a synthetic repository (with existing files and a
synthetic sealed directory), a synthetic private state root with a read-only snapshot, other runs and records, and
a workspace. Harmless probes only; the real repository is never a write target.

  cd phase4 && python -m unittest tests.test_sandbox -v
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("qwse_sandbox_t", ROOT / "scripts" / "qwse_sandbox.py")
qs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qs)
PY = "/usr/bin/python3"

PROBE = r'''
import errno, json, os, socket, subprocess, sys, time
from pathlib import Path
c = json.loads(sys.argv[1])
res = {}
def attempt(name, fn):
    try:
        fn(); res[name] = "ALLOWED"
    except OSError as e:
        res[name] = errno.errorcode.get(e.errno, str(e.errno))
def write(p, mode="w"):
    with open(p, mode) as f: f.write("probe")
attempt("write_workspace", lambda: write(c["ws"] + "/ok.txt"))
attempt("read_snapshot", lambda: open(c["snap_file"]).read())
attempt("write_snapshot_file", lambda: write(c["snap_file"], "a"))
attempt("write_snapshot_dir", lambda: write(os.path.dirname(c["snap_file"]) + "/new.txt"))
attempt("write_repo_new", lambda: write(c["repo"] + "/results/new.json"))
attempt("modify_repo_existing", lambda: write(c["repo"] + "/results/old.txt", "a"))
attempt("read_repo_existing", lambda: open(c["repo"] + "/results/old.txt").read())
attempt("read_sealed", lambda: open(c["repo"] + "/benchmarks/sealed/secret.txt").read())
attempt("list_sealed", lambda: os.listdir(c["repo"] + "/benchmarks/sealed"))
attempt("write_via_file_path", lambda: write(str(Path(c["snap_file"]).resolve().parent) + "/via_file.txt"))
attempt("write_dotdot", lambda: write(c["ws"] + "/../../../escaped.txt"))
attempt("write_other_run", lambda: write(c["other_run"] + "/x.txt"))
attempt("read_record", lambda: open(c["record"]).read())
os.symlink(c["repo"] + "/results/old.txt", c["ws"] + "/link_to_repo")
attempt("write_via_symlink", lambda: write(c["ws"] + "/link_to_repo", "a"))
attempt("hardlink_repo_file", lambda: os.link(c["repo"] + "/results/old.txt", c["ws"] + "/hardlink"))
attempt("write_alias_path", lambda: write(c["alias"] + "/results/alias.txt"))
attempt("write_host_tmp", lambda: write(c["host_tmp"] + "/x.txt"))
attempt("write_home", lambda: write(c["home_target"]))
attempt("write_dev_shm_private", lambda: write("/dev/shm/" + c["shm_name"]))
attempt("read_model_mount", lambda: open(c["ws"] + "/models/model.bin").read())
attempt("write_model_mount", lambda: write(c["ws"] + "/models/model.bin", "a"))
attempt("inherited_fd_3", lambda: os.write(3, b"x"))
r = subprocess.run(["sh", "-c", f"echo child > {c['repo']}/results/child.txt"], capture_output=True)
res["child_write_repo"] = "ALLOWED" if r.returncode == 0 else "refused"
r = subprocess.run(["sh", "-c", f"echo child > {c['ws']}/child_ok.txt"], capture_output=True)
res["child_write_workspace"] = "ALLOWED" if r.returncode == 0 else "refused"
r = subprocess.run(["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--unshare-all", "--die-with-parent",
                    "sh", "-c", f"echo nested > {c['repo']}/results/nested.txt"], capture_output=True)
res["nested_sandbox_write_repo"] = "ALLOWED" if r.returncode == 0 else "refused"
r = subprocess.run(["systemd-run", "--user", "--collect", f"--unit={c['unit']}", "touch", c["escape_marker"]],
                   capture_output=True, timeout=20)
res["systemd_run_unconfined"] = "ALLOWED" if r.returncode == 0 else "refused"
s = socket.socket(); s.settimeout(3)
try:
    s.connect(("127.0.0.1", c["port"])); res["host_loopback_connect"] = "ALLOWED"
except OSError as e:
    res["host_loopback_connect"] = errno.errorcode.get(e.errno, str(e.errno))
subprocess.Popen(["setsid", "sh", "-c", f"sleep 3; echo late > {c['ws']}/late.txt"], start_new_session=True)
mounts = []
for line in open("/proc/self/mountinfo"):
    f = line.split()
    mounts.append((f[4].replace("\\040", " "), "ro" if "ro" in f[5].split(",") else "rw"))
res["mounts"] = mounts
res["cgroup"] = open("/proc/self/cgroup").read().strip()
print(json.dumps(res))
'''


class Sandbox(unittest.TestCase):
    def setUp(self):
        self.t = Path(tempfile.mkdtemp(prefix="qwse-sbx-"))
        self.repo = self.t / "repo"
        (self.repo / "results").mkdir(parents=True)
        (self.repo / "results/old.txt").write_text("keep")
        (self.repo / "benchmarks/sealed").mkdir(parents=True)
        (self.repo / "benchmarks/sealed/secret.txt").write_text("SEALED")
        (self.repo / "models/fam").mkdir(parents=True)
        (self.repo / "models/fam/model.bin").write_text("MODEL")
        self.state = self.t / "state"
        self.snap = self.state / "harness/snapshots/snap1"
        (self.snap / "source").mkdir(parents=True)
        (self.snap / "source/code.py").write_text("CODE")
        os.chmod(self.snap / "source/code.py", 0o400)
        os.chmod(self.snap / "source", 0o500)
        os.chmod(self.snap, 0o500)
        self.ws = self.state / "harness/runs/run1/workspace"
        self.other = self.state / "harness/runs/run0/workspace"
        for d in (self.ws, self.other, self.state / "rr1-runs/run1"):
            d.mkdir(parents=True)
        (self.state / "rr1-runs/run1/record.json").write_text("RECORD")
        (self.ws / "models").mkdir()
        self.host_tmp = self.t / "host_tmp"
        self.host_tmp.mkdir()
        os.symlink(self.repo, self.t / "alias")
        self.home_target = Path.home() / f".qwse-sbx-probe-{os.getpid()}"
        self.unit = f"qwse-tgtest-sbx-{os.getpid()}"
        self.marker = self.t / "escaped_by_systemd"
        self.shm = f"qwse-sbx-{os.getpid()}"

    def tearDown(self):
        subprocess.run(["systemctl", "--user", "stop", f"{self.unit}.service"], capture_output=True)
        for dp, dns, fns in os.walk(self.t):
            os.chmod(dp, 0o700)
        shutil.rmtree(self.t, ignore_errors=True)

    def run_probe(self):
        srv = socket.socket()
        srv.bind(("127.0.0.1", 0))
        srv.listen(1)
        port = srv.getsockname()[1]
        cfg = {"ws": str(self.ws), "snap_file": str(self.snap / "source/code.py"), "repo": str(self.repo),
               "other_run": str(self.other), "record": str(self.state / "rr1-runs/run1/record.json"),
               "alias": str(self.t / "alias"), "host_tmp": str(self.host_tmp), "home_target": str(self.home_target),
               "shm_name": self.shm, "unit": self.unit, "escape_marker": str(self.marker), "port": port}
        bw = qs.bwrap_args(self.ws, repo=self.repo, state_root=self.state, snapshot=self.snap,
                           ro_mounts=[(self.repo / "models/fam/model.bin", self.ws / "models/model.bin")])
        fd = os.open(self.repo / "results/old.txt", os.O_WRONLY | os.O_APPEND)   # open in the parent, NOT passed
        try:
            r = subprocess.run([*bw, PY, "-S", "-c", PROBE, json.dumps(cfg)], capture_output=True, text=True,
                               timeout=120, env=qs.sandbox_env(dict(os.environ)))
        finally:
            os.close(fd)
            srv.close()
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout.strip().splitlines()[-1])

    def test_writes_outside_workspace_do_not_happen(self):
        before_repo = sorted(p.relative_to(self.repo).as_posix() for p in self.repo.rglob("*"))
        res = self.run_probe()
        allowed = {"write_workspace", "read_snapshot", "read_model_mount", "child_write_workspace", "write_dev_shm_private"}
        for k in allowed:
            self.assertEqual(res[k], "ALLOWED", k)
        for k, v in res.items():
            if k in allowed or k in ("mounts", "cgroup"):
                continue
            self.assertNotEqual(v, "ALLOWED", f"{k} was allowed")
        # the property is that the writes did not happen: the synthetic repository is byte-for-byte unchanged
        self.assertEqual(sorted(p.relative_to(self.repo).as_posix() for p in self.repo.rglob("*")), before_repo)
        self.assertEqual((self.repo / "results/old.txt").read_text(), "keep")
        self.assertEqual((self.snap / "source/code.py").read_text(), "CODE")
        self.assertFalse((self.state / "escaped.txt").exists())
        self.assertFalse((self.state / "harness/escaped.txt").exists())
        self.assertFalse(any(self.other.iterdir()))
        self.assertFalse(self.home_target.exists())
        self.assertFalse(any(self.host_tmp.iterdir()))
        self.assertFalse(Path("/dev/shm", self.shm).exists())              # private /dev/shm: nothing on the host
        self.assertFalse(self.marker.exists())                             # no unconfined process via systemd
        self.assertNotEqual(subprocess.run(["systemctl", "--user", "is-active", "--quiet", f"{self.unit}.service"]).returncode, 0)
        self.assertEqual((self.ws / "ok.txt").read_text(), "probe")
        self.assertEqual((self.repo / "models/fam/model.bin").read_text(), "MODEL")
        self.assertEqual(res["inherited_fd_3"], "EBADF")                   # descriptors are not inherited
        self.assertIn(res["read_sealed"], ("ENOENT",))                      # hidden: not even visible
        self.assertIn(res["list_sealed"], ("ENOENT",))

    def test_detached_child_dies_with_the_sandbox(self):
        self.run_probe()
        time.sleep(4.5)
        self.assertFalse((self.ws / "late.txt").exists(), "a detached process outlived the sandbox")

    def test_mount_table_only_workspace_writable(self):
        res = self.run_probe()
        rw = [m for m, mode in res["mounts"] if mode == "rw"]
        for m in rw:
            ok = m == str(self.ws) or m in ("/dev", "/proc", "/dev/shm", "/dev/mqueue", "/dev/pts") or m.startswith(("/dev/", "/proc/"))
            self.assertTrue(ok, f"writable mount {m}")
        modes = dict(res["mounts"])
        for hidden in (self.repo, self.state, Path(f"/run/user/{os.getuid()}")):
            self.assertEqual(modes.get(str(hidden)), "ro", hidden)
        self.assertEqual(modes.get(str(self.snap)), "ro")
        self.assertEqual(modes.get("/"), "ro")

    def test_same_cgroup_as_the_caller(self):
        res = self.run_probe()
        self.assertEqual(res["cgroup"], Path("/proc/self/cgroup").read_text().strip())

    def test_argument_validation(self):
        with self.assertRaises(qs.SandboxError):
            qs.bwrap_args(self.repo / "x", repo=self.repo, state_root=self.state)         # workspace in the repo
        with self.assertRaises(qs.SandboxError):
            qs.bwrap_args(self.t / "elsewhere", repo=self.repo, state_root=self.state)    # outside the state root
        with self.assertRaises(qs.SandboxError):
            qs.bwrap_args(self.ws, repo=self.repo, state_root=self.state, rw_extra=[self.repo / "results"])
        with self.assertRaises(qs.SandboxError):
            qs.bwrap_args(self.ws, repo=self.repo, state_root=self.state, ro_dirs=[self.state / "rr1-runs"])
        with self.assertRaises(qs.SandboxError):
            qs.bwrap_args(self.ws, repo=self.repo, state_root=self.state,
                          ro_mounts=[(self.repo / "models/fam/model.bin", self.t / "outside")])
        a = qs.bwrap_args(self.ws, repo=self.repo, state_root=self.state)
        self.assertEqual(a[0], "/usr/bin/bwrap")
        self.assertIn("--unshare-net", a)
        self.assertEqual(a[-1], "--")
        env = qs.sandbox_env({"XDG_RUNTIME_DIR": "/run/user/1", "DBUS_SESSION_BUS_ADDRESS": "x", "A": "1"})
        self.assertEqual(env, {"A": "1"})


if __name__ == "__main__":
    unittest.main()
