"""P5-PRE gate/up layout check for KAT-Coder-V2.5-Dev and Sage-A1.5 (authorised 2026-11-22), strictly per
docs/phase5/pre/PHASE5_KAT_SAGE_GATE_UP_SLICE_PLAN.md and gateup_slice_plan.json.

Reads layer 0 / expert 0 only: one contiguous remote range per donor (down, gate, up; 6 291 456 B each) through the
unchanged Phase 4 range client, and the local AgentWorld gate_up + down slices (6 291 456 B), whose sha256 must equal
the F2-A records. Computes cosines and relative distances in memory and applies the pre-registered decision rule.
Nothing but hashes and statistics is written. Thermal guard: start < 80 C, stop before a read at >= 90 C.

  python gateup_run.py OUT_DIR [--precheck]
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
V2 = HERE.parents[1] / "phase4" / "lineage_forensics" / "v2"
sys.path.insert(0, str(V2))
from range_client import Artifact, FatalRange, Session  # noqa: E402

PLAN_SHA = "f51ef9fadfc128561c31dc7998f42d1b30c805ee095de84e81b70b54d2c6a958"
CLIENT_SHA = "4ccb7ef64fb3a0e23b279f794cc849598ec35da62848fed0269c65543e1cc8c4"
AW_DIR = Path("$QWSE_DATA/QWSE/hf/Qwen__Qwen-AgentWorld-35B-A3B/60d2b0434a53d2e62a7c00a489586815d94ebffb")
TREES = Path.home() / ".local/state/qwse/phase5-pre/trees"
CAP = 6291456
HIGH, NEAR_ZERO = 0.9, 0.1                         # pre-registered thresholds (plan §6)
TCTL_START, TCTL_STOP = 80.0, 90.0


def sha(b):
    return hashlib.sha256(b).hexdigest()


def tctl():
    for h in sorted(Path("/sys/class/hwmon").glob("hwmon*")):
        if (h / "name").read_text().strip() == "k10temp":
            for lab in h.glob("temp*_label"):
                if lab.read_text().strip() == "Tctl":
                    return int(lab.with_name(lab.name.replace("_label", "_input")).read_text()) / 1000
    raise SystemExit("no Tctl")


def f64(raw):
    return ((np.frombuffer(raw, dtype=np.uint16).astype(np.uint32) << 16).view(np.float32)).astype(np.float64)


def cos(a, b):
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


def rel(a, b):
    return float(np.linalg.norm(a - b) / np.linalg.norm(b))


def decide(c):
    g_ok = c["gate~A_gate"] >= HIGH and abs(c["gate~A_up"]) <= NEAR_ZERO
    u_ok = c["up~A_up"] >= HIGH and abs(c["up~A_gate"]) <= NEAR_ZERO
    g_sw = c["gate~A_up"] >= HIGH and abs(c["gate~A_gate"]) <= NEAR_ZERO
    u_sw = c["up~A_gate"] >= HIGH and abs(c["up~A_up"]) <= NEAR_ZERO
    d_ok = c["down~A_down"] >= HIGH
    if g_ok and u_ok and d_ok:
        return "as_assumed"
    if g_sw and u_sw and d_ok:
        return "swapped"
    return "undetermined"


def main(out, precheck=False):
    assert sha((HERE / "gateup_slice_plan.json").read_bytes()) == PLAN_SHA, "plan hash"
    assert sha((V2 / "range_client.py").read_bytes()) == CLIENT_SHA, "client hash"
    plan = json.loads((HERE / "gateup_slice_plan.json").read_text())
    assert plan["layer"] == 0 and plan["expert"] == 0 and sorted(plan["models"]) == ["kat", "sage"]
    arts, spans = {}, {}
    for tag, m in plan["models"].items():
        assert len(m["requests"]) == 1 and m["bytes"] == CAP, (tag, m["requests"], m["bytes"])
        f, a, b = m["requests"][0]
        tree = {e["path"]: e for e in json.loads((TREES / f"{m['repo'].replace('/', '_')}_{m['revision']}.json").read_text())}
        t0 = m["tensors"]["gate_proj"]
        assert tree[f]["lfs"]["oid"] == t0["file_lfs_sha256"] and tree[f]["size"] == t0["file_size"], (tag, "identity")
        for part, t in m["tensors"].items():
            assert t["file"] == f and a <= t["range"][0] and t["range"][1] <= b and t["dtype"] == "BF16", (tag, part)
            assert t["shape"] == ([2048, 512] if part == "down_proj" else [512, 2048]), (tag, part, t["shape"])
        arts[tag] = Artifact(tag, m["repo"], m["revision"], f, t0["file_lfs_sha256"], t0["file_size"])
        spans[tag] = (a, b)
    aw = {i["component"]: i for i in plan["reference_local_aw"]["items"]}
    assert set(aw) == {"gate_up_proj", "down_proj"} and sum(i["bytes"] for i in aw.values()) == CAP
    for i in aw.values():
        p = AW_DIR / i["file"]
        assert p.is_file(), f"local AgentWorld file missing: {p}"
    print(f"pre-checks OK: plan {PLAN_SHA[:16]}, client {CLIENT_SHA[:16]}, remote 2 x {CAP} B in 2 GET, local AW {CAP} B", flush=True)
    if precheck:
        return 0
    c0 = tctl()
    assert c0 < TCTL_START, f"Tctl {c0} at start"
    out = Path(out)
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    res = {"status": "completed", "tctl_start": c0, "plan_sha256": PLAN_SHA, "client_sha256": CLIENT_SHA,
           "runner_sha256": sha(Path(__file__).read_bytes()), "thresholds": {"high": HIGH, "near_zero": NEAR_ZERO}}
    s = None
    try:
        # local reference first: its hash must match F2-A before any remote request
        ref, local = {}, 0
        for comp, i in aw.items():
            with open(AW_DIR / i["file"], "rb") as fh:
                fh.seek(i["range"][0])
                raw = fh.read(i["range"][1] - i["range"][0])
            local += len(raw)
            if sha(raw) != i["expected_sha256_from_F2A"]:
                raise RuntimeError(f"AgentWorld {comp} slice sha256 {sha(raw)} != F2-A {i['expected_sha256_from_F2A']}")
            ref[comp] = raw
        res["local_aw_bytes"] = local
        h = len(ref["gate_up_proj"]) // 2
        A_gate, A_up, A_down = f64(ref["gate_up_proj"][:h]), f64(ref["gate_up_proj"][h:]), f64(ref["down_proj"])
        s = Session(caps={"__total__": 2 * CAP, "kat": CAP, "sage": CAP})
        res["donors"] = {}
        for tag in ("kat", "sage"):
            if tctl() >= TCTL_STOP:
                raise RuntimeError(f"thermal stop before {tag}")
            a, b = spans[tag]
            data = s.fetch(arts[tag], a, b - 1)
            parts = {}
            for part, t in plan["models"][tag]["tensors"].items():
                parts[part] = data[t["range"][0] - a: t["range"][1] - a]
            X = {k: f64(v) for k, v in parts.items()}
            c = {"gate~A_gate": cos(X["gate_proj"], A_gate), "gate~A_up": cos(X["gate_proj"], A_up),
                 "up~A_up": cos(X["up_proj"], A_up), "up~A_gate": cos(X["up_proj"], A_gate),
                 "down~A_down": cos(X["down_proj"], A_down)}
            r = {"gate|A_gate": rel(X["gate_proj"], A_gate), "up|A_up": rel(X["up_proj"], A_up), "down|A_down": rel(X["down_proj"], A_down)}
            res["donors"][tag] = {"cos": c, "rel": r, "decision": decide(c), "sha256": {k: sha(v) for k, v in parts.items()},
                                  "request_sha256": sha(data)}
            del data, parts, X
        res.update(spent=s.spent, get_requests=len(s.log), body_bytes_read=s.body_bytes_read, session_dead=s.dead,
                   requests=s.log)
    except (FatalRange, RuntimeError, AssertionError, OSError) as e:
        res["status"] = f"aborted: {type(e).__name__}: {e}"
        if s is not None:
            res.update(spent=s.spent, get_requests=len(s.log), body_bytes_read=s.body_bytes_read, session_dead=s.dead,
                       requests=s.log)
    res["tctl_end"] = tctl()
    res["ended"] = time.time()
    (out / "gateup_result.json").write_text(json.dumps(res, indent=1))
    (out / "gateup_result.json").chmod(0o600)
    print(json.dumps({k: v for k, v in res.items() if k != "requests"}))
    return 0 if res["status"] == "completed" else 1


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if x != "--precheck"]
    raise SystemExit(main(args[0] if args else "/nonexistent", precheck="--precheck" in sys.argv))
