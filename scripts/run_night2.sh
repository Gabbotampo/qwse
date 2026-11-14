#!/usr/bin/env bash
# Night 2026-11-08 -> 11-09 (user away until ~15:00). Strictly sequential; speed A/B at the very end.
#  1. E9-loop step 1 (measurement only): thinking-mode behaviour on coding, original vs E6c
#  2. E10 (quantisation axis): imatrix on E6c from a DISJOINT calibration corpus, two mixed variants,
#     KLD + sampled coding
#  3. speed A/B: orig, e6c, e10a, e10b (wait_idle)
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
while systemctl --user is-active --quiet qwse-e6c || systemctl --user is-active --quiet qwse-perf; do sleep 30; done
X=models/experimental
W=models/working/qwen3-8b-uncensored-Q4_K_M.gguf
E6C=$X/e6c_prune5_jako_off/model.gguf
# ---- 1. thinking mode (temperature 0.6 as recommended for Qwen3 thinking), up to 4096 tokens
for m in "orig:$W" "e6c:$E6C"; do
  python benchmarks/harness/bench_quality.py --model "${m#*:}" --tag "e9_think_${m%%:*}" --kind exec \
      --think --temperature 0.6 --seed 1 --n-predict 4096
done
echo "think done"
# ---- 2. E10
mkdir -p checkpoints/imatrix_e6c
scripts/llama_tool.sh imatrix -m "$E6C" -f checkpoints/calibration/code_mix_v1.txt -c 1024 --chunks 64 -ngl 99 \
    -o checkpoints/imatrix_e6c/code_mix_v1.gguf > logs/imatrix_e6c.log 2>&1
python scripts/make_e10_quant.py --base $X/e6c_prune5_jako_off --imatrix checkpoints/imatrix_e6c/code_mix_v1.gguf \
    --name e10a_e6c_gateup_q3k --rule 'ffn_(gate|up)=q3_k' --keep-layers 0 1 35
python scripts/make_e10_quant.py --base $X/e6c_prune5_jako_off --imatrix checkpoints/imatrix_e6c/code_mix_v1.gguf \
    --name e10b_e6c_ffn_q3k --rule 'ffn_(gate|up|down)=q3_k' --keep-layers 0 1 35
for v in e10a_e6c_gateup_q3k e10b_e6c_ffn_q3k; do
  [ -f $X/$v/model.gguf ] || continue
  python benchmarks/harness/bench_nll.py --model $X/$v/model.gguf --tag $v
  for s in 1 2 3 4 5; do
    python benchmarks/harness/bench_quality.py --model $X/$v/model.gguf --tag ${v}_sampled --kind exec --temperature 0.6 --seed $s
  done
  python benchmarks/harness/analyze_sampled.py baseline_sampled ${v}_sampled
done
echo "e10 done"
# ---- 3. speed
for i in 1 2; do
  for pair in "orig:$W" "e6c:$E6C" "e10a:$X/e10a_e6c_gateup_q3k/model.gguf" "e10b:$X/e10b_e6c_ffn_q3k/model.gguf"; do
    [ -f "${pair#*:}" ] || continue
    scripts/wait_idle.sh
    python benchmarks/harness/bench_perf.py --model "${pair#*:}" --repeats 3 --tag "night2_perf_${pair%%:*}$i" --config ngl=99,ctx=32768
  done
done
python tools/viz/export_viz_data.py
echo "night2 done"
