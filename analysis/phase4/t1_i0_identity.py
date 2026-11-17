"""Phase 4 T1, I0 on the real base (authorised 2026-11-17): identity and integrity of the original checkpoint, READ
ONLY. Uses only gguf-py's reader and sha256 (not gguf_patch, which is not applied to real checkpoints).

Records for the base GGUF (and its Janas file):
  path, size, mtime, revision and published LFS sha256 (Hub metadata saved at download, api.json);
  sha256 of the whole file, compared with sha256.txt and the LFS hash;
  metadata (scalar keys; array keys by length), tensor count, types, alignment;
  layout check: every tensor's data offset equals the packed, aligned position in data order (the condition under
  which a future writer can reproduce untouched tensors byte for byte);
  sha256 of every one of the 733 tensors (the reference for "unmodified tensors bit for bit" after any build);
  sha256 of model.jns compared with model.jns.sha256.
Output: analysis/phase4/t1_i0/base_identity.json. Nothing else is written; nothing is copied or converted.

  python analysis/phase4/t1_i0_identity.py
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/llama.cpp-p3/gguf-py"))
from gguf import GGUFReader, GGUFValueType  # noqa: E402

D = ROOT / "models/candidates/huihui-qwen3.6-35b-a3b-abliterated"
GGUF = D / "Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf"
JNS = D / "model.jns"
OUT = ROOT / "analysis/phase4/t1_i0/base_identity.json"
REPO, REV = "mradermacher/Huihui-Qwen3.6-35B-A3B-abliterated-i1-GGUF", "860d616938187b0a7fb2dfcb24d07911b6364904"


def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        while b := fh.read(1 << 24):
            h.update(b)
    return h.hexdigest()


def main() -> int:
    t0 = time.time()
    st = GGUF.stat()
    api = json.loads((D / "api.json").read_text())
    sib = next(s for s in api["siblings"] if s["rfilename"] == GGUF.name)
    rec = {"date": time.strftime("%F %T"), "kind": "I0 identity and integrity of the T1 base (read only)",
           "path": str(GGUF.relative_to(ROOT)), "bytes": st.st_size,
           "mtime": time.strftime("%F %T %z", time.localtime(st.st_mtime)),
           "repository": REPO, "revision": REV, "api_json_revision": api.get("sha"),
           "published_lfs_sha256": sib["lfs"]["sha256"], "published_size": sib["size"],
           "sha256_txt": (D / "sha256.txt").read_text().split()}
    rec["sha256"] = sha_file(GGUF)
    rec["matches_published_lfs"] = rec["sha256"] == rec["published_lfs_sha256"]
    rec["matches_sha256_txt"] = rec["sha256"] in rec["sha256_txt"]
    rec["size_matches_published"] = st.st_size == sib["size"]

    r = GGUFReader(GGUF, "r")
    meta = {}
    for k, f in r.fields.items():
        vt = GGUFValueType(f.types[0])
        if vt == GGUFValueType.ARRAY:
            meta[k] = f"array[{len(f.data)}]"
        else:
            v = f.contents()
            meta[k] = v if not isinstance(v, str) or len(v) < 200 else f"string[{len(v)}] sha256 " + \
                hashlib.sha256(v.encode()).hexdigest()
    rec["metadata"] = meta
    align = int(r.fields["general.alignment"].contents()) if "general.alignment" in r.fields else 32
    ts = sorted(r.tensors, key=lambda t: int(t.data_offset))
    data_start = int(ts[0].data_offset)
    pos, layout_ok, bad = 0, True, []
    for t in ts:
        pos = -(-pos // align) * align
        if int(t.data_offset) - data_start != pos:
            layout_ok = False
            bad.append(t.name)
        pos = int(t.data_offset) - data_start + int(t.n_bytes)
    rec.update({"alignment": align, "data_start": data_start, "tensors": len(r.tensors),
                "layout_packed_and_aligned": layout_ok, "layout_exceptions": bad[:10],
                "trailing_bytes": st.st_size - (data_start + pos)})
    types, man = {}, []
    mm = np.memmap(GGUF, dtype=np.uint8, mode="r")
    for t in r.tensors:
        a = int(t.data_offset)
        h = hashlib.sha256()
        for i in range(a, a + int(t.n_bytes), 1 << 26):
            h.update(mm[i:min(i + (1 << 26), a + int(t.n_bytes))])
        types[t.tensor_type.name] = types.get(t.tensor_type.name, 0) + 1
        man.append({"name": t.name, "type": t.tensor_type.name, "dims": [int(x) for x in t.shape],
                    "offset": a - data_start, "bytes": int(t.n_bytes), "sha256": h.hexdigest()})
    rec["types"] = types
    rec["tensor_sha256"] = man
    rec["t1a_target_tensors"] = [m for m in man if any(m["name"] == f"blk.{L}.ffn_{x}_exps.weight"
                                                     for L in range(30, 40) for x in ("gate", "up", "down"))]
    jexp = (D / "model.jns.sha256").read_text().split()[0]
    rec["jns"] = {"path": str(JNS.relative_to(ROOT)), "bytes": JNS.stat().st_size, "expected_sha256": jexp}
    rec["jns"]["sha256"] = sha_file(JNS)
    rec["jns"]["matches"] = rec["jns"]["sha256"] == jexp
    rec["mtime_unchanged_after"] = GGUF.stat().st_mtime == st.st_mtime
    rec["seconds"] = round(time.time() - t0, 1)
    rec["ok"] = all([rec["matches_published_lfs"], rec["matches_sha256_txt"], rec["size_matches_published"],
                     rec["api_json_revision"] == REV, layout_ok, rec["jns"]["matches"], rec["mtime_unchanged_after"]])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(rec, indent=1, ensure_ascii=False))
    print(json.dumps({k: rec[k] for k in ("sha256", "matches_published_lfs", "matches_sha256_txt", "size_matches_published",
                                          "layout_packed_and_aligned", "trailing_bytes", "tensors", "types", "seconds", "ok")}
                     | {"jns_matches": rec["jns"]["matches"]}, indent=1))
    return 0 if rec["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
