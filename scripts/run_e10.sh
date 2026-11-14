#!/usr/bin/env bash
# E10 (quantisation axis), moved after the thinking-mode checks (qwse-day). Same content as night2 part 2-3.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
while systemctl --user is-active --quiet qwse-day; do sleep 60; done
X=models/experimental
W=models/working/qwen3-8b-uncensored-Q4_K_M.gguf
E6C=$X/e6c_prune5_jako_off/model.gguf
mkdir -p checkpoints/imatrix_e6c
scripts/llama_tool.sh imatrix -m "$E6C" -f checkpoints/calibration/code_mix_v1.txt -c 1024 --chunks 64 -ngl 99 \
    -o checkpoints/imatrix_e6c/code_mix_v1.gguf > logs/imatrix_e6c.log 2>&1
python scripts/make_e10_quant.py --base $X/e6c_prune5_jako_off --imatrix checkpoints/imatrix_e6c/code_mix_v1.gguf \
    --name e10a_e6c_gateup_q3k --rule 'ffn_(gate|up)=q3_k' --keep-layers 0 1 35
python scripts/make_e10_quant.py --base $X/e6c_prune5_jako_off --imatrix checkpoints/imatrix_e6c/code_mix_v1.gguf \
    --name e10b_e6c_ffn_q3k --rule 'ffn_(gate|up|down)=q3_k' --keep-layers 0 1 35
for v in e10a_e6c_gateup_q3k e10b_e6c_ffn_q3k; do
  [ -f $X/$v/model.gguf ] && python benchmarks/harness/bench_nll.py --model $X/$v/model.gguf --tag $v
done
echo "e10 kld done"
for i in 1 2; do
  for pair in "orig:$W" "e6c:$E6C" "e10a:$X/e10a_e6c_gateup_q3k/model.gguf" "e10b:$X/e10b_e6c_ffn_q3k/model.gguf"; do
    [ -f "${pair#*:}" ] || continue
    scripts/wait_idle.sh
    python benchmarks/harness/bench_perf.py --model "${pair#*:}" --repeats 3 --tag "e10_perf_${pair%%:*}$i" --config ngl=99,ctx=32768
  done
done
echo "e10 done"
