#!/usr/bin/env bash
# Phase 6A, per-layer mixed precision of the routed experts (docs/phase6/PHASE6_PLAN.md):
#   M1: experts IQ4_XS in every layer;  M2: experts Q3_K in layers 4-35, unchanged elsewhere.
# Re-quantised from the starting GGUF's own Q4_K/Q6_K with --allow-requantize and the Logics-SWE importance matrix;
# llama-quantize leaves a tensor untouched when its type does not change, so only the expert tensors are rewritten
# (checked afterwards). llama.cpp needs the 41-entry header values to load E18-derived files (Phase 5 note), so the
# input is a working copy with them and the output gets E18's values (40 / nextn 0) back for gguf2jns.
#   analysis/phase6/mixed_build.sh IN.gguf OUT_DIR M1|M2
set -euo pipefail
cd "$(dirname "$0")/../.."
IN=$1; OUT=$2; V=$3
Q=tools/llama.cpp/build/bin/llama-quantize
IMAT=models/candidates/logics-swe-qwen3.6-35b-a3b/imatrix.gguf
PY="env -u LD_LIBRARY_PATH python3"
case $V in
  M1) TT=(--tensor-type "ffn_gate_exps=iq4_xs" --tensor-type "ffn_up_exps=iq4_xs" --tensor-type "ffn_down_exps=iq4_xs") ;;
  M2) L='blk\.([4-9]|[12][0-9]|3[0-5])\.'
      TT=(--tensor-type "${L}ffn_gate_exps=q3_k" --tensor-type "${L}ffn_up_exps=q3_k" --tensor-type "${L}ffn_down_exps=q3_k") ;;
  *) echo "variant M1 or M2"; exit 2 ;;
esac
mkdir -p $OUT
W=$OUT/in_work.gguf
cp $IN $W && $PY analysis/phase5/gguf_header.py $W 41 1
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 nice -n 10 \
  $Q --allow-requantize --imatrix $IMAT "${TT[@]}" $W $OUT/model.gguf Q4_K_M 8 > $OUT/quantize.log 2>&1
rm -f $W
$PY analysis/phase5/gguf_header.py $OUT/model.gguf 40 0
$PY - "$IN" "$OUT/model.gguf" > $OUT/check.json <<'PYC'
import hashlib, json, sys
sys.path.insert(0, "analysis/phase4/t1_pipeline")
import swe_layout_check as sl
gp = sl.gp
import numpy as np
a, b = gp.parse(sys.argv[1]), gp.parse(sys.argv[2])
ma, mb = np.memmap(sys.argv[1], np.uint8, mode="r"), np.memmap(sys.argv[2], np.uint8, mode="r")
tb = {t.name: t for t in b.tensors}
changed, types = [], {}
for t in a.tensors:
    u = tb[t.name]
    same = t.type == u.type and hashlib.sha256(bytes(ma[a.data_start + t.offset:a.data_start + t.offset + t.nbytes])).digest() \
        == hashlib.sha256(bytes(mb[b.data_start + u.offset:b.data_start + u.offset + u.nbytes])).digest()
    if not same:
        changed.append(t.name); types[t.name] = gp.GGMLQuantizationType(u.type).name
other = [n for n in changed if "_exps" not in n]
print(json.dumps({"changed": len(changed), "changed_non_expert": other,
                  "new_types": sorted(set(types.values())), "bytes_in": sum(t.nbytes for t in a.tensors),
                  "bytes_out": sum(t.nbytes for t in b.tensors)}, indent=1))
PYC
cat $OUT/check.json
(cd $OUT && sha256sum model.gguf > model.gguf.sha256)
