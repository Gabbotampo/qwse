# Phase 4 — Task broker design (2026-11-21)

**Decision approved by the owner:** an external broker. It restores the frozen harness's per-program limits without
giving the sandbox the systemd bus. Status: **implemented and tested with harmless processes**. It has not been
exercised with a real harness.

## 1. The frozen behaviour it reproduces (read from `benchmarks/harness/bench_quality.py`)

`run_sandboxed`:
- runs every scored program as
  `bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --bind W W --chdir W --unshare-all --die-with-parent
  --new-session --setenv HOME W --setenv PATH … --setenv RUSTUP_HOME … --setenv CARGO_HOME … --unsetenv
  LD_LIBRARY_PATH bash -c <cmd>`;
- when `shutil.which("systemd-run")` and `XDG_RUNTIME_DIR` are both true, prefixes it with
  `systemd-run --user --scope --quiet -p MemoryMax=1500M -p MemorySwapMax=0 -p TasksMax=256`.

**Exact meaning of the limits:**

| property | systemd meaning | cgroup file |
|---|---|---|
| `MemoryMax=1500M` | 1500 × 1024 × 1024 bytes = **1 572 864 000 bytes = 1.465 GiB** ("1.5 GiB" in the brief is this value, rounded) | `memory.max` |
| `MemorySwapMax=0` | no swap | `memory.swap.max` |
| `TasksMax=256` | at most 256 kernel tasks (processes and threads) in that unit; not a count of benchmark items or concurrent jobs | `pids.max` |

**Who uses it:**
- the five bench_quality suites, through `score_exec`;
- agent-dev-24, through `run_sandboxed` for grading and the agent's `run` tool;
- refusal-dev runs no scored program.

## 2. What was checked before implementing (harmless units only)

- **A transient slice can carry `MemoryMax=11G`.** It is created implicitly by `-p Slice=`; then
  `systemctl --user set-property --runtime <slice> MemoryMax=11G` sets the limit.
  - Its `memory.max` reads 11 811 160 064.
  - A scope inside it is limited by both its own and the slice's limit.
- **A program scope in that slice** created with the three frozen properties gets
  `memory.max=1572864000`, `memory.swap.max=0`, `pids.max=256`.
- **Scopes cannot be nested in scopes.** Hence the slice: the run scope and the program scopes are siblings under
  it. A unit started separately is not automatically part of the run scope, so the slice is what makes the 11 GiB
  cap cover both.
- `BindsTo=<run scope>` on a program scope stops it when the run scope stops. Verified: stopping the run scope left
  the program scope inactive.
- **No cgroup delegation and no cgroup writes by the broker.** systemd creates and limits every cgroup. Nothing
  global was changed. No root.

## 3. Architecture

```
user@UID.service/
└── qwsepriv_<run>.slice                      MemoryMax=11G (set by the broker at start, verified)
    ├── qwse-rr1-<run>.scope                  the guarded run scope (rr1_guarded_scope.sh, BindsTo=guard service)
    │     qwse_broker.py serve   ── child ──> bwrap (private sandbox) ──> harness (frozen)
    │       socket: <rr1-runs>/<run>/broker/broker.sock (dir 0700, socket 0600)
    │       bound read-only inside the sandbox at /run/user/<uid>/qwse-broker/   (the rest of /run/user stays hidden)
    └── qwse-prog-<run>-<n>.scope             one per scored program: MemoryMax=1500M, MemorySwapMax=0, TasksMax=256,
          systemd-run --scope (by the broker) BindsTo=<run scope> + After + BindsTo=<guard service>
            └── bwrap (the SAME private sandbox) ──> /usr/bin/bwrap <frozen inner arguments> ──> bash -c <cmd>
```

- **The client.** The sandbox's `PATH` starts with a directory holding a client named `systemd-run`, installed by the
  orchestrator in the workspace's `cache/`. `XDG_RUNTIME_DIR` is the socket directory. The frozen harness therefore
  takes its own `systemd-run` branch, unchanged.
- **The request.** The client sends the harness's **exact argv** with the run id, a per-run token and a request id
  (protocol v1, one JSON line). It prints the program's stdout and stderr and exits with its code.
- **What the broker accepts.** The broker has the systemd bus and sits in the run scope.
  - It accepts **only** argv identical to the frozen command: same prefix, same three properties, same executable
    and options.
  - Exactly two values may vary: the work directory W, which must be an existing, user-owned, non-symlinked
    directory inside the run's workspace, and the harness's own `cmd` string.
  - It then starts the program itself, with **its own fixed values**:
    - unit name chosen by the broker;
    - the run's slice;
    - the frozen properties;
    - `BindsTo` the run scope and the guard service;
    - the same private sandbox as the harness;
    - `/usr/bin/bwrap`, hash pinned at broker start.
- **What the client can never specify:** an executable path, a systemd property, `MemoryMax`, `TasksMax`, slice,
  unit name, directory, environment variable, mount or shell command for the broker. The broker never runs a shell.
  The `bash -c <cmd>` runs inside the frozen inner sandbox, exactly as before.
- **Authentication:**
  - `SO_PEERCRED`: same uid, and the peer process must descend from this run's sandbox process;
  - run id and token, compared in constant time;
  - request id: 32 hex digits, each used once.
- **Policy:**
  - unknown fields, operations or versions are refused;
  - **one program at a time**, matching the harness's sequential use;
  - requests up to 1 MiB, outputs up to 16 MiB.
- **Lifecycle:**
  - the broker stops the program unit after every program, so no leftover child survives;
  - if the client disconnects (the harness's timeout kills it), the broker stops the unit at once;
  - when the sandbox ends, the broker stops any remaining program units, removes its socket and exits;
  - the orchestrator then requires the slice to contain no process and removes it.

## 4. Thermal guard and the 11 GiB cap

- **Thresholds unchanged** (90 / 95 for 10 s / 100 °C, 2 s), as is the guard code.
- **Thermal stop** of the run scope → its processes stop (broker, sandbox, harness) → every program scope stops
  through `BindsTo`. Shown with a real guard, a simulated sensor at 100 °C and a broker-started program: exit 24,
  program unit inactive, slice empty and removed.
- **Guard death** → the run scope stops (its own `BindsTo=guard`) and the programs stop with it. Programs are also
  bound to the guard service directly. Shown.
- **Broker death** → the sandbox dies (`--die-with-parent`) → the run scope empties and stops → the programs stop.
  Shown with SIGKILL of the test's own broker process.
- **11 GiB:** every process of the run, harness and programs alike, is inside the slice whose `memory.max` is
  11 811 160 064. Shown on the live slice.
- **Difference from the historical rr1 runs:** the program scopes used to sit in `app.slice`, outside the 11 GiB
  scope. Now they count towards the 11 GiB total. The per-program values are identical; the overall cap is
  stricter, which the brief requires.

## 5. Not demonstrated

- Not exercised with a real harness or real scored code: compilers, Rust, Java, under the program sandbox.
- Programs run inside two bubblewrap layers: the private sandbox, then the frozen inner one. Nesting works with
  harmless commands. The real toolchains inside are not verified.
- The broker equals the frozen limits on **cgroup values** (verified). Equivalence of outcomes for real programs is
  not shown.
