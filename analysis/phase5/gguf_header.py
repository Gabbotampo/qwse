"""Set qwen35moe.block_count and nextn_predict_layers of a GGUF in place (same-size fields, no tensor touched).

  python analysis/phase5/gguf_header.py GGUF BLOCK_COUNT NEXTN
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/llama.cpp-p3/gguf-py"))
from gguf import GGUFReader  # noqa: E402

bc, nx = int(sys.argv[2]), int(sys.argv[3])
r = GGUFReader(sys.argv[1], "r+")
for k, v in (("qwen35moe.block_count", bc), ("qwen35moe.nextn_predict_layers", nx)):
    f = r.fields[k]
    f.parts[f.data[0]][0] = v
r.data.flush()
print(f"header block_count {bc} nextn {nx}")
