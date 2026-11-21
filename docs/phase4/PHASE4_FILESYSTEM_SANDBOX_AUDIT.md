# Phase 4 — Filesystem sandbox audit (2026-11-21)

Authorised by the owner on 2026-11-21 ("Complete Private Harness Isolation"): static inspection, implementation and
synthetic tests only. **No real harness, benchmark, Janas, inference, weight or held-out data was used.**

**Goal.** Writes outside the run's workspace must be **prevented**. Until now
(PHASE4_PRIVATE_HARNESS_ARCHITECTURE §5) a stray write was only detected after the run, with exit 29.

## 1. Technologies available (checked, nothing installed)

| technology | found | usable here | notes |
|---|---|---|---|
| bubblewrap `/usr/bin/bwrap` | 0.13.1, not setuid | **yes** | needs unprivileged user namespaces: `kernel.unprivileged_userns_clone = 1`, `user.max_user_namespaces = 61174`. Already used by the frozen harness for scored code. |
| mount namespaces (`unshare`, `nsenter`) | util-linux | through bwrap | bwrap is the tested front end |
| systemd sandboxing (`ProtectSystem`, `ReadWritePaths`, `BindReadOnlyPaths`) | systemd 262 | **no for our scopes** | these are execution properties of services; transient scopes run no process of their own and do not accept them. Moving the harness into a service would take it out of the guarded scope's model. |
| Landlock | active LSM (`capability,landlock,lockdown,yama,bpf,apparmor`) | possible, not chosen | no installed tool applies a Landlock ruleset; it would need new ctypes code around raw syscalls. Kept as a possible second layer. |
| xdg-dbus-proxy | installed | not used | could filter the user bus; not needed, because the bus is hidden (§4) |

**Choice: bubblewrap.** It is installed, unprivileged, already part of the toolchain, keeps the sandbox a child of
the caller (so it stays in the same cgroup), and is exercised end to end by the tests.

## 2. The sandbox (`scripts/qwse_sandbox.py`)

The harness command runs as:
`bwrap … -- env -i <controlled environment> /bin/bash -c 'umask 077; exec "$@"' _ <harness command>`

That runs inside `rr1_guarded_scope.sh`'s scope. With `--measure`, `t0a_measure.py` wraps the bwrap command from
outside, so the measurement records stay outside the sandbox.

| path | inside the sandbox |
|---|---|
| `/` | read-only recursive bind of the host tree (`/usr`, `/etc`, `/home`, `/tmp`, `/run/media` … all read-only) |
| the repository | **hidden**: an empty tmpfs remounted read-only. No file is visible; writes fail (ENOENT/EROFS). |
| model directory of the run (future, `--model`) | read-only bind at its own path inside the hidden repository |
| `~/.local/state/qwse` (snapshots, other runs, records) | **hidden** the same way |
| the run's snapshot | read-only bind |
| the run's workspace | **the only ordinary read-write bind** |
| the run's Janas seed copy (`XDG_CACHE_HOME` under `~/QWSE_phase4_state/`, rr1 protocol) | read-write bind, only when given |
| `/run/user/<uid>` | hidden; `XDG_RUNTIME_DIR` and `DBUS_SESSION_BUS_ADDRESS` are removed from the environment |
| `/dev` | fresh minimal `/dev` with a private `/dev/shm`, plus `/dev/dri` (GPU) |
| `/proc` | procfs of the new PID namespace |
| namespaces | PID, IPC, UTS and **network** unshared (loopback only); `--die-with-parent`, `--new-session` |

- **File descriptors:** the orchestrator starts the sandbox with Python's default `close_fds`, so only stdin, stdout
  and stderr are inherited (test: fd 3 → EBADF).
- **Permissions:** none beyond the user's. No root, and no global configuration change.

## 3. Write-escape tests (synthetic, `phase4/tests/test_sandbox.py`, 5 tests, all passed)

The fixture is a synthetic repository (with an existing `results/old.txt`, a synthetic `benchmarks/sealed/` and a
model directory), a synthetic private state root with a read-only snapshot, another run and a record, and a
workspace. A probe ran inside the sandbox:

| attempt | result |
|---|---|
| write in the workspace | allowed |
| read the snapshot | allowed |
| write a snapshot file / a new file in the snapshot | EACCES / EROFS |
| new file in the repository's `results/` (absolute path) | ENOENT (hidden) |
| append to an existing repository file | ENOENT |
| read a repository file; read or list the sealed directory | ENOENT (not even visible) |
| write next to the code via its `__file__` path (snapshot) | EROFS |
| `workspace/../../../escaped.txt` | EROFS |
| write into another run's workspace; read a run record | ENOENT |
| create a symlink to a repository file, then write through it | ENOENT |
| hard-link a repository file into the workspace | ENOENT |
| write through another path to the repository (an alias symlink) | ENOENT |
| write in a host temporary directory; write in the home directory | EROFS / EROFS |
| `/dev/shm` | allowed, but private to the sandbox: nothing appears on the host |
| read / write a model file bound read-only into the workspace | allowed / EROFS |
| write to an inherited descriptor (fd 3, opened rw by the parent) | EBADF |
| a child process writes into the repository | refused |
| a child process writes into the workspace | allowed |
| a nested bwrap (like the harness's scored-code sandbox) writes into the repository | refused |
| `systemd-run --user` to start an unconfined process | refused (no bus); unit never created; marker file absent |
| TCP connect to a service listening on the host's loopback | ECONNREFUSED (own network namespace) |
| a detached `setsid` child scheduled to write after the sandbox ends | killed with the PID namespace: no file |

**Afterwards the synthetic repository was byte-for-byte unchanged.** So were the snapshot, the other run, the host
temporary directory, the home directory and the host `/dev/shm`. The property shown is that **the writes did not
happen**, not that they were detected.

**The mount table seen inside the sandbox (test `test_mount_table_only_workspace_writable`):**
- read-write mounts: only the workspace, plus the minimal `/dev` nodes (`/dev`, `/dev/null`, `/dev/zero`,
  `/dev/full`, `/dev/random`, `/dev/urandom`, `/dev/tty`, `/dev/pts`, `/dev/dri`) and `/proc`;
- read-only: `/`, the repository, the private state root, `/run/user/<uid>` and the snapshot.

**The real configuration, probed with a harmless command (no harness), on a real workspace of snapshot
`rr1h-a2c3dd5cbfb0e1cb`:**
- the real repository appears empty, and a write to `results/sbx_probe.txt` fails (no file created);
- the private run records are invisible;
- the workspace is writable, the snapshot readable.

## 4. Child processes and new processes

- Every descendant inherits the mount, PID and network namespaces. There is no way back into the host mount
  namespace.
- The PID namespace ends with the sandbox, and so does every process in it, including detached ones.
- The only route to an unconfined process would be asking a service manager over a socket. The user bus is
  hidden, and the network is a private namespace.

**Consequence for the frozen harness (an owner decision is needed before real runs).** Without `XDG_RUNTIME_DIR`,
`bench_quality.run_sandboxed` takes its own documented branch: it skips the `systemd-run --user --scope -p
MemoryMax=1500M -p MemorySwapMax=0 -p TasksMax=256` wrapper around each scored program.
- Scored code still runs in the harness's own bubblewrap (now nested), bounded by the run scope's `MemoryMax=11G`.
- But the **per-program 1.5 GB / 256-task cap of the rr1 runs is not applied**.
- A program that the old cap would have killed could now pass or fail differently. No published rr1 baseline
  exercised this path knowingly, but equivalence is not shown.
- Options:
  - (a) accept the difference and document it;
  - (b) provide a filtered bus (xdg-dbus-proxy allowing only transient scopes), to be designed and tested;
  - (c) keep the cap by other means outside the frozen code.

## 5. systemd, cgroup and thermal guard

- bwrap is a child of the command run by `rr1_guarded_scope.sh`, so **every sandboxed process stays in the run's
  scope cgroup**.
  - Synthetic test: the probe's `/proc/self/cgroup` equals its parent's.
  - End-to-end tests: each fixture's cgroup is `…/qwse-tgtest-<run>.scope`.
- The guard's identity check, `BindsTo=`, orderly stop and forced stop act on that cgroup, sandboxed processes
  included.
  - Pipeline test: 100 °C stops a sandboxed harness (exit 24), nothing is published.
  - Nothing is left: no scope, no guard service.
- Thresholds unchanged: 90 °C, 95 °C for 10 s, 100 °C, 2 s sampling.
- The scored-code scopes the harness used to create are no longer created (§4), so no process leaves the
  monitored cgroup.

## 6. Residual limits

- The sandbox constrains writes and visibility, not reads of the host tree (`/` is readable). Private material is
  hidden explicitly: repository, private state, user runtime directory. Other readable host paths (e.g. the home
  directory) remain readable, read-only.
- `/dev/shm` and the GPU device nodes are writable by design. `/dev/shm` is private to the sandbox and discarded.
- Landlock is not applied (no installed tool). The protection rests on mount namespaces alone.
- Not exercised with the real harnesses, by design:
  - Janas, Vulkan and `/dev/dri` behaviour inside the sandbox;
  - the nested scored-code bwrap with real compilers;
  - the per-program memory cap decision (§4).
