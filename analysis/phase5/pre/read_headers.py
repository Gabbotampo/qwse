"""P5-PRE (2026-11-22): read only the safetensors headers of the four authorised donors through the Phase 4
range client (unchanged). Per shard: bytes [0, 8) give the header length N; bytes [8, 8 + N) are the JSON header.
No tensor payload byte is requested. Caps: per model 16 MiB and 2 requests per shard; a header above 8 MiB aborts.

  python read_headers.py OUT_DIR
"""
from __future__ import annotations

import hashlib
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V2 = HERE.parents[1] / "phase4" / "lineage_forensics" / "v2"
sys.path.insert(0, str(V2))
from range_client import Artifact, FatalRange, Session  # noqa: E402

CLIENT_SHA = "4ccb7ef64fb3a0e23b279f794cc849598ec35da62848fed0269c65543e1cc8c4"
TREES = Path.home() / ".local/state/qwse/phase5-pre/trees"
DONORS = {"kat": ("Kwaipilot/KAT-Coder-V2.5-Dev", "7be56fe773e72b6f5ca93c1ae45d828ddb893922"),
          "sage": ("InternScience/Sage-A1.5", "0e3205cf441cf01df0c0d238cc4738d0e43b4ca7"),
          "ornith": ("ornith-ai/Ornith-1.5-35B-A3B", "10fbf86fed7ecee4a061f8b499a618f46001cac1"),
          "huihui_aw": ("huihui-ai/Huihui-Qwen-AgentWorld-35B-A3B-abliterated", "cf35a93f6f5493a0bc5e2d437db74c4080255419")}
CAP_PER_MODEL = 16 << 20
HEADER_MAX = 8 << 20


def main(out):
    assert hashlib.sha256((V2 / "range_client.py").read_bytes()).hexdigest() == CLIENT_SHA, "client hash"
    out = Path(out)
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    s = Session(caps={"__total__": CAP_PER_MODEL * len(DONORS), **{t: CAP_PER_MODEL for t in DONORS}})
    summary = {}
    try:
        for tag, (repo, rev) in DONORS.items():
            tree = json.loads((TREES / f"{repo.replace('/', '_')}_{rev}.json").read_text())
            shards = sorted((e for e in tree if e["path"].endswith(".safetensors")), key=lambda e: e["path"])
            heads = {}
            for e in shards:
                art = Artifact(tag, repo, rev, e["path"], e["lfs"]["oid"], e["size"])
                n = struct.unpack("<Q", s.fetch(art, 0, 7))[0]
                if not 0 < n <= HEADER_MAX or 8 + n > e["size"]:
                    raise FatalRange(f"{repo} {e['path']}: header length {n} refused")
                raw = s.fetch(art, 8, 8 + n - 1)
                heads[e["path"]] = {"header_len": n, "header_sha256": hashlib.sha256(raw).hexdigest(),
                                    "size": e["size"], "lfs_sha256": e["lfs"]["oid"], "header": json.loads(raw)}
            (out / f"{tag}_headers.json").write_text(json.dumps({"repo": repo, "revision": rev, "shards": heads}))
            summary[tag] = {"shards": len(heads), "header_bytes": sum(8 + h["header_len"] for h in heads.values())}
            print(tag, summary[tag], flush=True)
        status = "completed"
    except FatalRange as e:
        status = f"aborted: {e}"
    summary.update(status=status, spent=s.spent, get_requests=len(s.log), body_bytes_read=s.body_bytes_read,
                   session_dead=s.dead, client_sha256=CLIENT_SHA)
    (out / "requests.jsonl").write_text("".join(json.dumps(x) + "\n" for x in s.log))
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    for f in out.iterdir():
        f.chmod(0o600)
    print(json.dumps(summary))
    return 0 if status == "completed" else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
