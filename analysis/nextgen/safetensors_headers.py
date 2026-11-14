"""Read tensor names, shapes and dtypes of a Hugging Face safetensors checkpoint WITHOUT downloading weights.

Each shard starts with an 8-byte little-endian header length followed by a JSON header; two HTTP Range
requests per shard fetch only those bytes (a few KB). Output: analysis/nextgen/<repo>_tensors.json

  python analysis/nextgen/safetensors_headers.py Qwen/Qwen3.8-Flash-Next
"""

from __future__ import annotations

import json
import struct
import sys
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent


def get_range(url: str, start: int, end: int) -> bytes:
    req = urllib.request.Request(url, headers={"Range": f"bytes={start}-{end}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def main(repo: str) -> None:
    base = f"https://huggingface.co/{repo}/resolve/main/"
    with urllib.request.urlopen(base + "model.safetensors.index.json", timeout=60) as r:
        index = json.load(r)
    shards = sorted(set(index["weight_map"].values()))
    tensors = {}
    fetched = 0
    for i, shard in enumerate(shards):
        n = struct.unpack("<Q", get_range(base + shard, 0, 7))[0]
        header = json.loads(get_range(base + shard, 8, 8 + n - 1))
        fetched += 8 + n
        for name, meta in header.items():
            if name != "__metadata__":
                tensors[name] = {"dtype": meta["dtype"], "shape": meta["shape"], "shard": shard}
        print(f"{i + 1}/{len(shards)} {shard} {len(header)} tensors", flush=True)
    out = OUT / f"{repo.replace('/', '_')}_tensors.json"
    out.write_text(json.dumps({"repo": repo, "header_bytes_fetched": fetched, "tensors": tensors}, indent=0))
    print("saved", out, "header bytes", fetched)


if __name__ == "__main__":
    main(sys.argv[1])
