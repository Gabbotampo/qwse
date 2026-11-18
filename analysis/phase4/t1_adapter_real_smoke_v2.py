"""Real read-only smoke test V2 of qwse_p4.gguf_patch_sources on the SAME ONE expert (authorised 2026-11-18, priority B),
with the current adapter (all checks added after the first smoke test). Copy of t1_adapter_real_smoke.py; only the
output paths, the selection file and the extra records (adapter sha256, header accounting) differ.

Expert fixed in analysis/phase4/t1_adapter_smoke/SELECTION.md before any read: layer 30, expert 86.
- Qwen3.6 @345d467b: through the adapter's HubRange (HTTP Range, 206 + exact Content-Range/Length required),
  declared shards limited to the two that hold layer 30's expert tensors (sizes and LFS oids from the saved Hub
  metadata; identity re-checked by HEAD without body: X-Linked-Etag/X-Linked-Size).
- AgentWorld @60d2b043: through the adapter's LocalFiles on the verified local copy.
- Independent second read of the same byte ranges by a separate path: offsets from the inspector arch JSON (not the
  adapter's header parser), urllib (not requests) for the Hub with its own Range/Content-Range checks, plain file
  reads locally, and a separate BF16 decoder.
- Compared: raw-row sha256 against L3's recorded sha256 (same representation: raw BF16 bytes of row e); decoded
  float32 sha256 between the adapter and the independent path; gate/up/down shapes.
- Nothing is stored but the report (hashes, sizes, HTTP metadata, memory). The F-B formula is NOT applied.
- Global cap: 64 MiB of network body bytes, checked before every request.

  python analysis/phase4/t1_adapter_real_smoke_v2.py
"""
from __future__ import annotations

import hashlib
import json
import resource
import sys
import time
import tracemalloc
import urllib.request
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "phase4"))
from qwse_p4 import gguf_patch_sources as gs  # noqa: E402

L, E = 30, 86
CAP = 64 * 2**20
Q36_REPO, Q36_REV = "Qwen/Qwen3.6-35B-A3B", "345d467b117d1fd5eda9b879a5988de9ae5f47a7"
AW_DIR = Path("$QWSE_DATA/QWSE/hf/Qwen__Qwen-AgentWorld-35B-A3B/60d2b0434a53d2e62a7c00a489586815d94ebffb")
META = ROOT / "analysis/phase4/agentworld_lineage/hub_metadata/models_Qwen_Qwen3.6-35B-A3B_blobs_true.json"
ARCH_Q36 = ROOT / "analysis/phase4/architectures/Qwen__Qwen3.6-35B-A3B.arch.json"
L3 = ROOT / "analysis/phase4/agentworld_base_l1l3/l3_report.json"
SEL = ROOT / "analysis/phase4/t1_adapter_smoke/SELECTION_V2.md"
OUT = ROOT / "analysis/phase4/t1_adapter_smoke/report_v2.json"
ADAPTER = ROOT / "phase4/qwse_p4/gguf_patch_sources.py"
NAMES = {k: f"model.language_model.layers.{L}.mlp.experts.{k}" for k in ("gate_up_proj", "down_proj")}
budget = {"network_body_bytes": 0}


def charge(n: int) -> None:
    if budget["network_body_bytes"] + n > CAP:
        raise SystemExit(f"STOP: {budget['network_body_bytes'] + n} bytes would exceed the 64 MiB cap")
    budget["network_body_bytes"] += n


def guarded_get(url, headers):
    import requests
    r = requests.get(url, headers=headers, stream=True, timeout=300)
    try:
        n = int(r.headers.get("Content-Length", "0"))
    except ValueError:
        n = 0
    if r.status_code == 206:
        charge(n)                    # the adapter reads the body only after its own checks; budget it first
    return r


def bf16_independent(raw: bytes, shape) -> np.ndarray:
    u = np.frombuffer(raw, dtype="<u2").astype(np.uint32) << 16
    return u.view("<f4").reshape(shape)


def urllib_range(file: str, a: int, b: int, size: int) -> tuple[bytes, dict]:
    n = b - a
    charge(n)
    req = urllib.request.Request(f"https://huggingface.co/{Q36_REPO}/resolve/{Q36_REV}/{file}",
                                 headers={"Range": f"bytes={a}-{b - 1}", "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=300) as r:
        cr, cl = r.headers.get("Content-Range"), r.headers.get("Content-Length")
        if r.status != 206 or cr != f"bytes {a}-{b - 1}/{size}" or cl != str(n):
            raise SystemExit(f"STOP: independent read got {r.status} {cr} {cl}")
        body = r.read(n)
    if len(body) != n:
        raise SystemExit("STOP: independent read truncated")
    return body, {"status": 206, "content_range": cr, "content_length": cl, "final_url_host": r.url.split("/")[2]}


def head_identity(file: str) -> dict:
    import requests
    r = requests.head(f"https://huggingface.co/{Q36_REPO}/resolve/{Q36_REV}/{file}", allow_redirects=False, timeout=60)
    return {"status": r.status_code, "x_linked_etag": (r.headers.get("X-Linked-Etag") or "").strip('"'),
            "x_linked_size": int(r.headers.get("X-Linked-Size", -1))}


def sha(b) -> str:
    return hashlib.sha256(b if isinstance(b, (bytes, bytearray)) else np.ascontiguousarray(b).tobytes()).hexdigest()


def main() -> int:
    t0 = time.time()
    sel_sha = sha(SEL.read_bytes())
    l3 = json.loads(L3.read_text())
    row = next(x for x in l3["rows"] if (x["layer"], x["expert"]) == (L, E))
    meta = json.loads(META.read_text())
    if meta["sha"] != Q36_REV:
        raise SystemExit("STOP: saved metadata is not at the pinned revision")
    arch = json.loads(ARCH_Q36.read_text())["tensors"]
    files = sorted({arch[n]["file"] for n in NAMES.values()})
    sib = {s["rfilename"]: s for s in meta["siblings"]}
    sizes = {f: sib[f]["size"] for f in files}
    ident = {f: {**head_identity(f), "tree_lfs_oid": sib[f]["lfs"]["sha256"], "tree_size": sib[f]["size"]} for f in files}
    for f, v in ident.items():
        v["match"] = v["x_linked_etag"] == v["tree_lfs_oid"] and v["x_linked_size"] == v["tree_size"]
        if not v["match"]:
            raise SystemExit(f"STOP: {f} identity mismatch {v}")

    tracemalloc.start()
    hub = gs.HubRange(Q36_REPO, Q36_REV, sizes, get=guarded_get)
    q36 = gs.ExpertSafetensors(hub, "qwen3.6")
    aw = gs.ExpertSafetensors(gs.LocalFiles(AW_DIR), "agentworld")
    info = gs.pair(aw, q36, [L])
    mats = {}
    for name, src in (("q36", q36), ("aw", aw)):
        mats[name] = {m: src.matrix(L, E, m) for m in ("gate", "up", "down")}
    peak_adapter = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()

    if OUT.exists():
        raise SystemExit(f"STOP: {OUT} exists (no overwrite)")
    res = {"date": time.strftime("%F %T"), "selection_md_sha256": sel_sha, "layer": L, "expert": E,
           "adapter_sha256": sha(ADAPTER.read_bytes()),
           "header_accounting": {"q36_header_bytes": q36.header_bytes, "q36_header_log": q36.header_log,
                                 "aw_header_bytes_local": aw.header_bytes},
           "q36": {"repo": Q36_REPO, "revision": Q36_REV, "shards": files, "shard_identity": ident},
           "aw": {"revision": "60d2b0434a53d2e62a7c00a489586815d94ebffb", "path": str(AW_DIR)},
           "pair": {str(k): {kk: (list(vv) if isinstance(vv, tuple) else vv) for kk, vv in v.items()} for k, v in info.items()},
           "adapter_reads": {"q36": q36.log, "aw": aw.log}, "q36_http": hub.http_log, "checks": {}}
    # 1. raw-row sha256 against L3 (same representation: raw BF16 bytes of row e of each tensor)
    for name, src in (("q36", q36), ("aw", aw)):
        for k in ("gate_up_proj", "down_proj"):
            got = next(x["sha256"] for x in src.log if x["tensor"] == NAMES[k] and x["row"] == E)
            res["checks"][f"{name}_{k}_raw_sha256_equals_L3"] = {"adapter": got, "L3": row["sha256"][k][name],
                                                                 "equal": got == row["sha256"][k][name]}
    # 2. independent second read of the same ranges (separate offsets, transport and decoder)
    indep = {}
    for k in ("gate_up_proj", "down_proj"):
        t = arch[NAMES[k]]
        per = (t["offsets"][1] - t["offsets"][0]) // t["shape"][0]
        a = t["offsets"][0] + E * per
        rq, http = urllib_range(t["file"], a, a + per, sizes[t["file"]])
        adapter_range = next(x["range"] for x in q36.log if x["tensor"] == NAMES[k])
        res["checks"][f"q36_{k}_same_range_as_adapter"] = {"independent": [a, a + per], "adapter": adapter_range,
                                                          "equal": [a, a + per] == adapter_range}
        res["checks"][f"q36_{k}_independent_http"] = http
        res["checks"][f"q36_{k}_independent_raw_sha256_equals_L3"] = sha(rq) == row["sha256"][k]["q36"]
        indep[("q36", k)] = bf16_independent(rq, t["shape"][1:])
        lr = next(r for r in aw.refs.values() if r.name == NAMES[k])          # file only; offsets from header_local
        from qwse_p4.tensorio import header_local
        hl = header_local(AW_DIR / lr.file)[NAMES[k]]
        per_a = (hl.end - hl.start) // hl.shape[0]
        with open(AW_DIR / lr.file, "rb") as fh:
            fh.seek(hl.start + E * per_a)
            ra = fh.read(per_a)
        res["checks"][f"aw_{k}_independent_raw_sha256_equals_L3"] = sha(ra) == row["sha256"][k]["aw"]
        indep[("aw", k)] = bf16_independent(ra, hl.shape[1:])
    for name in ("q36", "aw"):
        gu, dn = indep[(name, "gate_up_proj")], indep[(name, "down_proj")]
        f = gu.shape[0] // 2
        for m, ref in (("gate", gu[:f]), ("up", gu[f:]), ("down", dn)):
            a = mats[name][m]
            res["checks"][f"{name}_{m}_decoded"] = {"shape": list(a.shape), "dtype": str(a.dtype),
                                                    "adapter_sha256": sha(a), "independent_sha256": sha(ref),
                                                    "equal": bool(np.array_equal(a, ref)), "finite": bool(np.isfinite(a).all()),
                                                    "read_only": not a.flags.writeable}
    res["network_body_bytes"] = budget["network_body_bytes"]
    res["memory"] = {"tracemalloc_peak_adapter_bytes": peak_adapter,
                     "ru_maxrss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    res["bytes_read"] = {"q36_adapter": q36.bytes_read, "aw_adapter_local": aw.bytes_read}
    res["seconds"] = round(time.time() - t0, 1)
    eq = [v["equal"] if isinstance(v, dict) and "equal" in v else v for k, v in res["checks"].items()
          if k.endswith(("equals_L3", "_decoded", "same_range_as_adapter"))]
    res["all_equal"] = all(eq)
    OUT.write_text(json.dumps(res, indent=1))
    print(json.dumps({"all_equal": res["all_equal"], "network_body_bytes": res["network_body_bytes"],
                      "seconds": res["seconds"], "memory": res["memory"],
                      "checks": {k: (v["equal"] if isinstance(v, dict) and "equal" in v else v) for k, v in res["checks"].items()
                                 if not k.endswith("independent_http")}}, indent=1))
    return 0 if res["all_equal"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
