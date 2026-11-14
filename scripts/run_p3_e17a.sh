#!/usr/bin/env bash
# Phase 3 / E17a: permissive donor DeepSeek-R1-0528-Qwen3-8B (MIT), W = P(I + lam (D - I)), same recipe as E16.
# Waits for the speed queue (qwse-p3b5c) and the download (qwse-p3dl). DEV screening only (rule in claude.md P3-E17).
# Also runs the agent-v1 self-test (CPU only) while nothing else runs.
# Launch: systemd-run --user --unit=qwse-p3e17a --collect scripts/run_p3_e17a.sh
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
while systemctl --user is-active -q qwse-p3b5c || systemctl --user is-active -q qwse-p3dl; do sleep 60; done
( cd checkpoints/e13/hf/deepseek-ai__DeepSeek-R1-0528-Qwen3-8B && while read -r f sha size; do [ "$(stat -c %s $f)" = "$size" ] || exit 1; done < shards.txt ) || { echo "DeepSeek checkpoint incomplete"; exit 1; }
python benchmarks/agent/harness.py --self-test > results/agent_selftest.txt 2>&1; tail -1 results/agent_selftest.txt
python analysis/donors/compare_tokenizers.py > analysis/donors/deepseek_tokenizer_check.txt 2>&1; tail -5 analysis/donors/deepseek_tokenizer_check.txt
DON=deepseek-ai__DeepSeek-R1-0528-Qwen3-8B
IDS=$(cat benchmarks/tasks/humaneval_dev_screen_ids.txt)
for lam in 0.15 0.3 0.4; do
  N=e17_deepseek_lam$lam
  [ -f models/experimental/$N/model.gguf ] || python scripts/make_e13_donor.py --donor $DON --lam $lam \
      --imatrix checkpoints/imatrix_e13/orig_mix.gguf --name $N || { echo "build $lam failed"; continue; }
  M=models/experimental/$N/model.gguf
  python benchmarks/harness/bench_nll.py --model $M --tag $N --corpora code_python code_cpp code_rust docs_it ui_it ui_zh
  python benchmarks/harness/bench_quality.py --model $M --tag he_$N --tasks benchmarks/tasks/humaneval_dev.py --n-predict 1024
  python benchmarks/harness/bench_quality.py --model $M --tag screen_$N --tasks benchmarks/tasks/humaneval_dev.py \
      --only $IDS --think --temperature 0.6 --seed 1 --n-predict 4096
done
# E16 on the same DEV thinking screen (never measured for lam 0.15), for the E17 vs E16 comparison
python benchmarks/harness/bench_quality.py --model models/experimental/e16_nemotron_lam0.15/model.gguf --tag screen_e16_lam0.15 \
    --tasks benchmarks/tasks/humaneval_dev.py --only $IDS --think --temperature 0.6 --seed 1 --n-predict 4096
echo "e17a done $(date '+%F %T')"
