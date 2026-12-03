"""Fetch only the mtp.* tensors of Qwen/Qwen3.6-35B-A3B @345d467b by HTTP range and write one safetensors file."""
import json, struct, sys, urllib.request
REV = "345d467b117d1fd5eda9b879a5988de9ae5f47a7"
BASE = f"https://huggingface.co/Qwen/Qwen3.6-35B-A3B/resolve/{REV}/"
def rng(f, a, b):
    req = urllib.request.Request(BASE + f, headers={"Range": f"bytes={a}-{b}"})
    for i in range(20):
        try:
            with urllib.request.urlopen(req, timeout=120) as r: return r.read()
        except Exception as e: print("retry", f, a, e, flush=True)
    raise SystemExit("download failed")
out_meta, blobs, off = {}, [], 0
for shard in ("model-00025-of-00026.safetensors", "model-00026-of-00026.safetensors"):
    n = struct.unpack("<Q", rng(shard, 0, 7))[0]
    hdr = json.loads(rng(shard, 8, 8 + n - 1))
    for name, t in sorted(hdr.items()):
        if not name.startswith("mtp"): continue
        a, b = t["data_offsets"]
        data = rng(shard, 8 + n + a, 8 + n + b - 1)
        assert len(data) == b - a
        out_meta[name] = {"dtype": t["dtype"], "shape": t["shape"], "data_offsets": [off, off + len(data)]}
        blobs.append(data); off += len(data)
        print(name, t["dtype"], t["shape"], round(len(data) / 1e6, 1), "MB", flush=True)
out_meta["__metadata__"] = {"format": "pt", "source": f"Qwen/Qwen3.6-35B-A3B@{REV} mtp.* only"}
h = json.dumps(out_meta, separators=(",", ":")).encode(); h += b" " * (-len(h) % 8)
with open("qwen3.6-35b-a3b-mtp.safetensors", "wb") as f:
    f.write(struct.pack("<Q", len(h))); f.write(h)
    for d in blobs: f.write(d)
print("tensors", len(blobs), "bytes", off)
