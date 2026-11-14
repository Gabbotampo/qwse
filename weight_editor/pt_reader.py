"""Read a PyTorch .pt checkpoint (zip format) WITHOUT torch and without executing any code from the file.

A .pt file is a zip archive: <prefix>/data.pkl (pickle of the object tree) + <prefix>/data/<key> (raw storages).
The unpickler below is restricted: find_class accepts only the handful of names a tensor dict needs
(torch._utils._rebuild_tensor_v2, the *Storage dtypes, collections.OrderedDict) and maps them to local stand-ins.
Any other global -> UnpicklingError, so a malicious pickle cannot run code. Storages become np.memmap views of the
(uncompressed) zip members: nothing is loaded into RAM until a tensor is sliced.

  from weight_editor.pt_reader import load_pt
  sd = load_pt("layer28.sae.pt")          # {"W_enc": np.memmap view, ...}
"""
from __future__ import annotations

import collections
import pickle
import struct
import zipfile
from pathlib import Path

import numpy as np

_DTYPES = {"FloatStorage": np.float32, "HalfStorage": np.float16, "BFloat16Storage": np.uint16,
           "DoubleStorage": np.float64, "LongStorage": np.int64, "IntStorage": np.int32,
           "ShortStorage": np.int16, "CharStorage": np.int8, "ByteStorage": np.uint8, "BoolStorage": np.bool_}


class _StorageType:
    def __init__(self, name: str):
        self.name = name
        self.dtype = _DTYPES[name]


def _rebuild_tensor_v2(storage, storage_offset, size, stride, requires_grad=False, backward_hooks=None, metadata=None):
    arr, itemsize = storage
    if not size:
        return np.asarray(arr[storage_offset])
    return np.lib.stride_tricks.as_strided(arr[storage_offset:], shape=tuple(size),
                                           strides=tuple(s * itemsize for s in stride), writeable=False)


_ALLOWED = {("torch._utils", "_rebuild_tensor_v2"): _rebuild_tensor_v2,
            ("collections", "OrderedDict"): collections.OrderedDict}


class _Unpickler(pickle.Unpickler):
    def __init__(self, fh, storages):
        super().__init__(fh)
        self._storages = storages

    def find_class(self, module, name):
        if (module, name) in _ALLOWED:
            return _ALLOWED[(module, name)]
        if module == "torch" and name in _DTYPES:
            return _StorageType(name)
        raise pickle.UnpicklingError(f"refused global {module}.{name}")

    def persistent_load(self, pid):
        # ('storage', storage_type, key, location, numel)
        if not (isinstance(pid, tuple) and pid and pid[0] == "storage"):
            raise pickle.UnpicklingError(f"unexpected persistent id {pid!r}")
        _, stype, key, _location, numel = pid
        if isinstance(stype, _StorageType):
            dtype = stype.dtype
        else:
            raise pickle.UnpicklingError(f"unexpected storage type {stype!r}")
        return self._storages(str(key), dtype, int(numel))


def load_pt(path) -> dict:
    path = Path(path)
    zf = zipfile.ZipFile(path)
    names = zf.namelist()
    pkl = next(n for n in names if n.endswith("/data.pkl") or n == "data.pkl")
    prefix = pkl[: -len("data.pkl")]

    def storage(key: str, dtype, numel: int):
        info = zf.getinfo(f"{prefix}data/{key}")
        if info.compress_type != zipfile.ZIP_STORED:
            raise ValueError("compressed storage, cannot memory-map")
        with open(path, "rb") as fh:
            fh.seek(info.header_offset)
            hdr = fh.read(30)
            n_name, n_extra = struct.unpack("<HH", hdr[26:30])
        off = info.header_offset + 30 + n_name + n_extra
        itemsize = np.dtype(dtype).itemsize
        assert info.file_size == numel * itemsize, (key, info.file_size, numel, itemsize)
        return np.memmap(path, dtype=dtype, mode="r", offset=off, shape=(numel,)), itemsize

    with zf.open(pkl) as fh:
        obj = _Unpickler(fh, storage).load()
    return obj


if __name__ == "__main__":
    import sys
    d = load_pt(sys.argv[1])
    for k, v in d.items():
        print(k, getattr(v, "dtype", type(v)), getattr(v, "shape", None))
