"""Rewrite the fetched Qwen3.6 MTP block with one tensor per expert (experts.{e}.{gate,up,down}_proj.weight), the
layout hf2jns_mtp reads (Qwen3-Next style). Bytes are sliced, not converted: gate = gate_up[e][:F], up = gate_up[e][F:]."""
import json, struct
src = "qwen3.6-35b-a3b-mtp.safetensors"; dst = "qwen3.6-35b-a3b-mtp-unfused.safetensors"
with open(src, "rb") as f:
    n = struct.unpack("<Q", f.read(8))[0]; hdr = json.loads(f.read(n)); base = 8 + n
    meta, blobs, off = {}, [], 0
    def add(name, dtype, shape, data):
        global off
        meta[name] = {"dtype": dtype, "shape": shape, "data_offsets": [off, off + len(data)]}; blobs.append(data); off += len(data)
    for name, t in sorted(hdr.items()):
        if name == "__metadata__": continue
        a, b = t["data_offsets"]; f.seek(base + a); data = f.read(b - a)
        if name.endswith("mlp.experts.gate_up_proj"):
            E, F2, H = t["shape"]; F = F2 // 2; row = F2 * H * 2
            pre = name[: -len("gate_up_proj")]
            for e in range(E):
                r = data[e * row:(e + 1) * row]
                add(f"{pre}{e}.gate_proj.weight", t["dtype"], [F, H], r[: F * H * 2])
                add(f"{pre}{e}.up_proj.weight", t["dtype"], [F, H], r[F * H * 2:])
        elif name.endswith("mlp.experts.down_proj"):
            E, H, F = t["shape"]; row = H * F * 2; pre = name[: -len("down_proj")]
            for e in range(E):
                add(f"{pre}{e}.down_proj.weight", t["dtype"], [H, F], data[e * row:(e + 1) * row])
        else:
            add(name, t["dtype"], t["shape"], data)
meta["__metadata__"] = {"format": "pt", "source": hdr.get("__metadata__", {}).get("source", "") + "; experts unfused"}
h = json.dumps(meta, separators=(",", ":")).encode(); h += b" " * (-len(h) % 8)
with open(dst, "wb") as g:
    g.write(struct.pack("<Q", len(h))); g.write(h)
    for d in blobs: g.write(d)
print("tensors", len(blobs), "bytes", off)
