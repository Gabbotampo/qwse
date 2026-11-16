#!/usr/bin/env bash
# Phase 4 T0-b (download authorised by the owner 2026-11-16): official Qwen/Qwen-AgentWorld-35B-A3B BF16 at revision
# 60d2b0434a53d2e62a7c00a489586815d94ebffb to the external SSD. One file at a time, written as <file>.part in the
# destination directory (same filesystem) and renamed only after its size and hash match the Hub metadata: no
# second full copy is ever made. Shards: SHA-256 of the LFS metadata; small files: git blob SHA-1.
# Results: analysis/phase4/t0b_agentworld_integrity.json. Nothing is converted, nothing is deleted.
set -uo pipefail
cd "$(dirname "$0")/.."
REV=60d2b0434a53d2e62a7c00a489586815d94ebffb
DST=$QWSE_DATA/QWSE/hf/Qwen__Qwen-AgentWorld-35B-A3B/$REV
mountpoint -q $QWSE_DATA || { echo "SSD not mounted"; exit 1; }
need=69344322030; free=$(df -B1 --output=avail $QWSE_DATA | tail -1)
[ "$free" -gt $((need * 105 / 100)) ] || { echo "not enough space: $free"; exit 1; }
mkdir -p "$DST"
nice -n 10 ionice -c3 python3 - "$DST" "$REV" <<'PY'
import hashlib, json, os, subprocess, sys, time
dst, rev = sys.argv[1], sys.argv[2]
files = json.load(open("analysis/phase4/t0b_agentworld_files.json"))
out, t0 = [], time.time()
def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""): h.update(b)
    return h.hexdigest()
def blob_sha1(p):
    data = open(p, "rb").read()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
for name, size, ref in files:
    final, part = os.path.join(dst, name), os.path.join(dst, name + ".part")
    url = f"https://huggingface.co/Qwen/Qwen-AgentWorld-35B-A3B/resolve/{rev}/{name}"
    rec = {"file": name, "expected_bytes": size, "expected_hash": ref}
    if not os.path.exists(final):
        s = time.time()
        r = subprocess.run(["curl", "-sS", "--fail", "-L", "-C", "-", "--retry", "8", "--retry-delay", "10",
                            "-o", part, url])
        rec["seconds"] = round(time.time() - s, 1)
        if r.returncode:
            rec["error"] = f"curl exit {r.returncode}"; out.append(rec); print(rec, flush=True); continue
        src = part
    else:
        src = final
    got = os.path.getsize(src)
    h = sha256(src) if len(ref) == 64 else blob_sha1(src)
    rec.update({"bytes": got, "hash": h, "kind": "sha256 (LFS)" if len(ref) == 64 else "git blob sha1",
                "ok": got == size and h == ref})
    if rec["ok"] and src == part:
        os.replace(part, final)
    out.append(rec)
    print(f"{name}: {got} bytes ok={rec['ok']} {rec.get('seconds', '')}s", flush=True)
    json.dump({"repository": "Qwen/Qwen-AgentWorld-35B-A3B", "revision": rev, "destination": dst,
               "files": out}, open("analysis/phase4/t0b_agentworld_integrity.json", "w"), indent=1)
bad = [r["file"] for r in out if not r.get("ok")]
summary = {"files": len(out), "ok": len(out) - len(bad), "failed": bad, "bytes": sum(r.get("bytes", 0) for r in out),
           "seconds": round(time.time() - t0, 1)}
d = json.load(open("analysis/phase4/t0b_agentworld_integrity.json")); d["summary"] = summary
json.dump(d, open("analysis/phase4/t0b_agentworld_integrity.json", "w"), indent=1)
print("summary", summary)
PY
echo "download done $(date '+%F %T')"
