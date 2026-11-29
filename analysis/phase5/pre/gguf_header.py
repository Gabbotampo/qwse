"""P5-PRE: read only the GGUF header (key/values + tensor infos) sequentially and stop at the end of the tensor-info
table. No tensor payload is read; the number of bytes read is reported.

  python gguf_header.py FILE OUT_JSON
"""
from __future__ import annotations

import json
import struct
import sys

SCALAR = {0: "<B", 1: "<b", 2: "<H", 3: "<h", 4: "<I", 5: "<i", 6: "<f", 7: "<?", 10: "<Q", 11: "<q", 12: "<d"}


class Reader:
    def __init__(self, f):
        self.f, self.n = f, 0

    def read(self, k):
        b = self.f.read(k)
        if len(b) != k:
            raise EOFError
        self.n += k
        return b

    def u(self, fmt):
        return struct.unpack(fmt, self.read(struct.calcsize(fmt)))[0]

    def s(self):
        return self.read(self.u("<Q")).decode("utf-8", "replace")

    def value(self, t, keep=True):
        if t in SCALAR:
            return self.u(SCALAR[t])
        if t == 8:
            return self.s()
        if t == 9:
            et, n = self.u("<I"), self.u("<Q")
            vals = [self.value(et) for _ in range(n)]
            return vals if (keep and n <= 64) else {"array_type": et, "length": n}
        raise ValueError(f"unknown gguf type {t}")


def main(path, out):
    with open(path, "rb", buffering=1 << 16) as f:
        r = Reader(f)
        assert r.read(4) == b"GGUF", "not GGUF"
        version, n_t, n_kv = r.u("<I"), r.u("<Q"), r.u("<Q")
        kv = {}
        for _ in range(n_kv):
            k, t = r.s(), r.u("<I")
            kv[k] = r.value(t)
        kv_end = r.n
        tensors = []
        for _ in range(n_t):
            name, nd = r.s(), r.u("<I")
            dims = [r.u("<Q") for _ in range(nd)]
            tensors.append({"name": name, "dims": dims, "type": r.u("<I"), "offset": r.u("<Q")})
        info_end = r.n
    align = kv.get("general.alignment", 32)
    data_start = (info_end + align - 1) // align * align
    nextn = {k: v for k, v in kv.items() if "nextn" in k or "mtp" in k.lower()}
    mtp_t = [t["name"] for t in tensors if "nextn" in t["name"] or "mtp" in t["name"]]
    blocks = sorted({int(t["name"].split(".")[1]) for t in tensors if t["name"].startswith("blk.")})
    res = {"file": path, "version": version, "n_tensors": n_t, "n_kv": n_kv, "kv_bytes_end": kv_end,
           "header_bytes_read": info_end, "data_start_offset": data_start, "alignment": align,
           "arch": kv.get("general.architecture"), "name": kv.get("general.name"),
           "block_count": kv.get(f"{kv.get('general.architecture')}.block_count"),
           "nextn_or_mtp_keys": nextn, "nextn_or_mtp_tensors": mtp_t, "blk_index_range": [blocks[0], blocks[-1]] if blocks else None,
           "kv_keys": sorted(kv), "file_type": kv.get("general.file_type"),
           "quantize_imatrix": {k: v for k, v in kv.items() if k.startswith("quantize.")}}
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "kv_keys"}, indent=1)[:3000])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
