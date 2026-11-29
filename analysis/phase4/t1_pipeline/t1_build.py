"""Real T1 builds (C8, T1a_lam0.5, T1a_lam1.0) from the frozen t1a-spec-v2 (Phase 4, owner authorisation of
2026-11-24: "sei autorizzato a tutto").

  python t1_build.py CONFIG [--out-dir DIR] [--dry-sources]

- spec and tool checked (t1_pipeline.load_spec / check_tool); the plan from the header must match the spec's
  expected_gguf_bytes before anything is built;
- donor: AgentWorld BF16 safetensors, local, read only (gguf_patch_sources.LocalFiles);
- reference: Qwen3.6 at the pinned revision, HTTP byte ranges only, never stored (gguf_patch_sources.HubRange);
  only the shards holding the band's expert tensors are declared, with the sizes of the saved Hub tree, and each
  one's identity (X-Linked-Etag / X-Linked-Size) is checked against the tree's LFS oid and size first;
- transient network failures are retried (the response checks of HubRange are unchanged);
- a raw-row LRU of 1.1 GiB per source, so every gate_up row is read once (Erratum 1: ~16.1 GB of reference traffic);
- gguf_patch.build (frozen) then t1_pipeline.accept; manifest, acceptance and a source log next to the output.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1_pipeline as tp  # noqa: E402

from qwse_p4 import gguf_patch_sources as gs  # noqa: E402

ROOT = tp.ROOT
META = ROOT / "analysis/phase4/agentworld_lineage/hub_metadata/models_Qwen_Qwen3.6-35B-A3B_blobs_true.json"
ROW_CACHE = int(1.6 * 2**30)                    # one layer of gate_up rows (1 GiB) plus its down rows, no re-reads
RETRIES = 12


def retrying_get(log):
    import requests

    def get(url, headers):
        for i in range(RETRIES):
            try:
                r = requests.get(url, headers=headers, stream=True, timeout=300)
                if r.status_code in (429, 500, 502, 503, 504):
                    r.close()
                    raise OSError(f"HTTP {r.status_code}")
                return r
            except Exception as exc:  # noqa: BLE001 - retried, then re-raised for HubRange to report
                log.append({"retry": i, "error": f"{type(exc).__name__}: {exc}", "range": headers.get("Range")})
                if i == RETRIES - 1:
                    raise
                time.sleep(min(60, 2 ** i))
    return get


class Prefetch:
    """Byte backend wrapper: on a read of (file, a, b) it also requests the next `depth` equal-length ranges of the
    same file in background threads, so the per-request latency of HubRange is hidden. Every byte still comes from
    the wrapped backend's own checked read(); only the timing changes. Prefetched ranges never asked for are counted."""

    def __init__(self, backend, depth=8, workers=6):
        from concurrent.futures import ThreadPoolExecutor
        self.b, self.depth = backend, depth
        self.files = backend.files
        self.pool = ThreadPoolExecutor(workers)
        self.pending = {}
        self.unused_bytes = 0

    def size(self, file):
        return self.b.size(file)

    def read(self, file, a, b):
        n, size = b - a, self.b.size(file)
        for k in range(1, self.depth + 1):
            key = (file, a + k * n, b + k * n)
            if key[2] <= size and key not in self.pending:
                self.pending[key] = self.pool.submit(self.b.read, *key)
        f = self.pending.pop((file, a, b), None)
        out = f.result() if f is not None else self.b.read(file, a, b)
        for key in [k for k in self.pending if k[0] == file and k[1] < a]:      # behind the reader: never used
            self.unused_bytes += key[2] - key[1]
            self.pending.pop(key).cancel()
        return out


def sources(spec, layers):
    src = spec["sources"]
    donor = gs.ExpertSafetensors(gs.LocalFiles(Path(src["donor"]["path"])), "agentworld", row_cache_bytes=ROW_CACHE)
    ref = src["reference"]
    arch_path = ROOT / ref["arch_json"]
    if tp.gp.sha256_file(arch_path) != ref["arch_json_sha256"]:
        raise tp.AcceptanceError("arch json differs from the spec")
    arch = json.loads(arch_path.read_text())["tensors"]
    names = [f"model.language_model.layers.{L}.mlp.experts.{k}" for L in layers for k in ("gate_up_proj", "down_proj")]
    files = sorted({arch[n]["file"] for n in names})
    meta = json.loads(META.read_text())
    if meta["sha"] != ref["revision"]:
        raise tp.AcceptanceError("saved Hub tree is not at the pinned revision")
    sib = {s["rfilename"]: s for s in meta["siblings"]}
    import requests
    ident = {}
    for f in files:
        r = requests.head(f"https://huggingface.co/{ref['repository']}/resolve/{ref['revision']}/{f}",
                          allow_redirects=False, timeout=60)
        etag = (r.headers.get("X-Linked-Etag") or "").strip('"')
        size = int(r.headers.get("X-Linked-Size", -1))
        ident[f] = {"etag": etag, "size": size, "tree_oid": sib[f]["lfs"]["sha256"], "tree_size": sib[f]["size"]}
        if etag != sib[f]["lfs"]["sha256"] or size != sib[f]["size"]:
            raise tp.AcceptanceError(f"{f}: Hub identity {ident[f]} differs from the saved tree")
    retry_log = []
    hub = gs.HubRange(ref["repository"], ref["revision"], {f: sib[f]["size"] for f in files}, get=retrying_get(retry_log))
    pre = Prefetch(hub)
    reference = gs.ExpertSafetensors(pre, "qwen3.6", row_cache_bytes=ROW_CACHE)
    shapes = gs.pair(donor, reference, layers)
    return donor, reference, {"reference_files": ident, "shapes": {str(k): v for k, v in shapes.items()},
                              "retry_log": retry_log, "hub": hub, "prefetch": pre}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("config", choices=["C8", "T1a_lam0.5", "T1a_lam1.0"])
    ap.add_argument("--out-dir", help="default: the spec's output directory")
    ap.add_argument("--dry-sources", action="store_true", help="open and pair the sources, read headers only")
    a = ap.parse_args(argv)
    spec = tp.load_spec()
    tp.check_tool(spec)
    cfg = spec["configs"][a.config]
    gspec = dict(cfg["gguf_patch_spec"])
    gspec["base"] = str(ROOT / gspec["base"])
    out = Path(a.out_dir) / "model.gguf" if a.out_dir else ROOT / cfg["out"]
    p = tp.plan(gspec["base"], gspec)
    if p["expected_output_bytes"] != cfg["expected_gguf_bytes"]:
        raise tp.AcceptanceError(f"plan {p['expected_output_bytes']} != spec {cfg['expected_gguf_bytes']}")
    layers = sorted({o["layer"] for o in gspec["ops"]})
    kind = "C8" if a.config == "C8" else "T1a"
    lam = gspec["ops"][0].get("lam")
    donor = reference = None
    info = {}
    t0 = time.time()
    if kind == "T1a":
        donor, reference, info = sources(gspec, layers)
        gs.check_against_gguf(tp.gp.parse(Path(gspec["base"])), {int(k): v for k, v in info["shapes"].items()}, layers)
        print(json.dumps({"sources_ok": True, "reference_files": info["reference_files"]}, indent=1), flush=True)
        if a.dry_sources:
            return 0
    ident = json.loads((ROOT / spec["base"]["identity_record"]).read_text())["tensor_sha256"]
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        raise tp.AcceptanceError(f"{out} exists; not overwritten")
    man, rep = tp.build_and_accept(kind, gspec, out, ident, cfg["expected_gguf_bytes"], donor, reference, lam,
                                   allow_real=True)
    log = {"config": a.config, "seconds": round(time.time() - t0, 1), "output_sha256": man["output_sha256"],
           "output_bytes": man["output_bytes"], "acceptance_ok": rep["ok"], "acceptance_items": rep["items"]}
    if kind == "T1a":
        hub = info.pop("hub")
        pre = info.pop("prefetch")
        log |= {"donor_bytes_read": donor.bytes_read, "donor_cache_hits": donor.cache_hits,
                "reference_bytes_read": reference.bytes_read, "reference_cache_hits": reference.cache_hits,
                "reference_header_bytes": reference.header_bytes, "prefetch_unused_bytes": pre.unused_bytes, "http_requests": len(hub.http_log),
                "http_statuses": sorted({r["status"] for r in hub.http_log}),
                "http_hosts": sorted({str(r["final_host"]) for r in hub.http_log}), **info}
    Path(str(out) + ".build.json").write_text(json.dumps(log, indent=1))
    print(json.dumps(log, indent=1))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
