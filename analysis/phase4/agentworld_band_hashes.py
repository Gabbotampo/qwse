"""Read-only: sha256 of the AgentWorld routed-expert tensors of layers 30-39 (local BF16 download, revision 60d2b043).
Output: analysis/phase4/agentworld_lineage/agentworld_band_tensor_sha256.json. Lineage audit, 2026-11-17."""
import hashlib, json, sys
sys.path.insert(0, "phase4")
from pathlib import Path
from qwse_p4.tensorio import header_local
D = Path("$QWSE_DATA/QWSE/hf/Qwen__Qwen-AgentWorld-35B-A3B/60d2b0434a53d2e62a7c00a489586815d94ebffb")
refs = {}
for f in sorted(D.glob("*.safetensors")):
    refs.update(header_local(f))
out = []
for L in range(30, 40):
    for k in ("gate_up_proj", "down_proj"):
        r = refs[f"model.language_model.layers.{L}.mlp.experts.{k}"]
        h = hashlib.sha256()
        with open(r.file, "rb") as fh:
            fh.seek(r.start); n = r.end - r.start
            while n:
                b = fh.read(min(1 << 24, n)); h.update(b); n -= len(b)
        out.append({"name": r.name, "dtype": r.dtype, "shape": r.shape, "file": Path(r.file).name, "bytes": r.end - r.start, "sha256": h.hexdigest()})
        print(out[-1]["name"], out[-1]["sha256"][:16], flush=True)
Path("analysis/phase4/agentworld_lineage").mkdir(parents=True, exist_ok=True)
json.dump(out, open("analysis/phase4/agentworld_lineage/agentworld_band_tensor_sha256.json", "w"), indent=1)
