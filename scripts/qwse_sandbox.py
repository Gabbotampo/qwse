#!/usr/bin/env python3
"""Preventive filesystem sandbox for the copied harnesses (Phase 4, 2026-11-21; docs/phase4/PHASE4_FILESYSTEM_SANDBOX_AUDIT.md).

bubblewrap (/usr/bin/bwrap, unprivileged, user namespaces) runs the harness command so that it CANNOT write outside
its workspace, instead of detecting stray writes afterwards:

  /                      read-only (whole host tree, recursively, /run/media included)
  the repository         hidden: an empty tmpfs, remounted read-only (writes fail; no file is even visible)
  model directories      read-only binds inside the hidden repository, only those named for the run
  ~/.local/state/qwse    hidden the same way (other runs, records, snapshots invisible), except:
    the snapshot         read-only bind
    the workspace        the only ordinary read-write bind
  extra read-write       only the run's Janas seed copy (rr1 protocol), when given
  /run/user/<uid>        hidden (no user bus: no unconfined process can be requested from systemd)
  /dev /proc             fresh minimal /dev (+ /dev/dri for the GPU), procfs of a new PID namespace
  namespaces             PID, IPC, UTS and network unshared (loopback only); --die-with-parent, --new-session

The sandbox stays a child of the caller, so it stays in the caller's cgroup: inside rr1_guarded_scope.sh's scope
it is watched, measured and stopped by the thermal guard like any other process of the run. Nothing here changes
the guard. File descriptors are not passed (callers use close_fds; only stdin/stdout/stderr are inherited).
"""
from __future__ import annotations

import os
from pathlib import Path

BWRAP = "/usr/bin/bwrap"


class SandboxError(Exception):
    pass


def _abs(p) -> str:
    p = os.path.abspath(str(p))
    if not os.path.isabs(p) or "\0" in p:
        raise SandboxError(f"bad path {p!r}")
    return p


def _inside(p: str, base: str) -> bool:
    return p == base or p.startswith(base.rstrip("/") + "/")


def bwrap_args(ws, *, repo, state_root, snapshot=None, ro_dirs=(), ro_mounts=(), rw_extra=(), hide=(),
               runtime_dir: str | None = None, share_net: bool = False, runtime_binds=(), repo_binds=()) -> list[str]:
    """The bwrap prefix for a command that runs in `ws` (cwd) and may write only to `ws` and `rw_extra`.

    ro_dirs:   directories exposed read-only at their own path even if hidden (e.g. a model directory).
    ro_mounts: (source, destination) read-only binds; destination inside the workspace (e.g. a model file at the
               path a harness derives from its root). Sources must exist; nothing is copied.
    hide:      further directories replaced by an empty read-only tmpfs.
    repo_binds: (source, destination) read-only binds of a PRIVATE copy (source inside the workspace) at a path inside
               the hidden repository (e.g. a tool's absolute RUNPATH directory), never repository content.
    runtime_binds: (source, destination) read-only binds INSIDE the hidden runtime directory: only the task broker's
               private socket directory (PHASE4_TASK_BROKER_DESIGN), never the user bus.
    """
    ws, repo, state_root = _abs(ws), _abs(repo), _abs(state_root)
    if not _inside(ws, state_root) or _inside(ws, repo):
        raise SandboxError("the workspace must be under the private state root and outside the repository")
    runtime_dir = runtime_dir or f"/run/user/{os.getuid()}"
    a = [BWRAP, "--die-with-parent", "--new-session", "--unshare-pid", "--unshare-ipc", "--unshare-uts"]
    if not share_net:
        a.append("--unshare-net")
    a += ["--ro-bind", "/", "/", "--dev", "/dev", "--dev-bind-try", "/dev/dri", "/dev/dri", "--proc", "/proc"]
    hidden = [repo, state_root, runtime_dir] + [_abs(h) for h in hide]
    for h in hidden:
        a += ["--tmpfs", h]
    for d in ro_dirs:
        d = _abs(d)
        if not Path(d).is_dir():
            raise SandboxError(f"read-only directory {d} does not exist")
        if _inside(d, state_root):
            raise SandboxError(f"{d}: private state is never exposed")
        a += ["--ro-bind", d, d]
    if snapshot is not None:
        s = _abs(snapshot)
        if not _inside(s, state_root):
            raise SandboxError("the snapshot must be under the private state root")
        a += ["--ro-bind", s, s]
    a += ["--bind", ws, ws]
    for d in rw_extra:
        d = _abs(d)
        if _inside(d, repo) or not Path(d).is_dir() or Path(d).is_symlink():
            raise SandboxError(f"extra writable directory {d} refused")
        a += ["--bind", d, d]
    for src, dst in repo_binds:
        src, dst = _abs(src), _abs(dst)
        if not _inside(src, ws) or not Path(src).is_dir() or Path(src).is_symlink() or not _inside(dst, repo) or dst == repo:
            raise SandboxError("repository-path bind refused (private copy from the workspace only)")
        a += ["--ro-bind", src, dst]
    for src, dst in runtime_binds:
        src, dst = _abs(src), _abs(dst)
        if not _inside(dst, runtime_dir) or dst == runtime_dir or not _inside(src, state_root) or not Path(src).is_dir() \
                or Path(src).is_symlink():
            raise SandboxError("runtime bind refused (only a private directory under the hidden runtime directory)")
        a += ["--ro-bind", src, dst]
    for src, dst in ro_mounts:
        src, dst = _abs(src), _abs(dst)
        if not Path(src).exists() or Path(src).is_symlink():
            raise SandboxError(f"read-only mount source {src} missing or a symlink")
        if not _inside(dst, ws):
            raise SandboxError(f"read-only mount destination {dst} is outside the workspace")
        a += ["--ro-bind", src, dst]
    for h in hidden:
        a += ["--remount-ro", h]
    a += ["--chdir", ws, "--"]
    return a


def sandbox_env(env: dict) -> dict:
    """Environment adjustments for inside the sandbox: no runtime directory or session bus (both hidden)."""
    e = dict(env)
    for k in ("XDG_RUNTIME_DIR", "DBUS_SESSION_BUS_ADDRESS"):
        e.pop(k, None)
    return e
