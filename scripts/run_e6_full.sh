#!/usr/bin/env bash
# Points 1+2 (2026-11-08): E5c coding check, then full E6 evaluation. Strictly sequential (OOM rule).
# Launch: systemd-run --user --unit=qwse-e6 --collect -- systemd-inhibit ... scripts/run_e6_full.sh
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
export QWSE_LLAMA_BIN=local
while systemctl --user is-active --quiet qwse-seq; do sleep 30; done
X=models/experimental
sampled() {  # $1 model, $2 tag
  for s in 1 2 3 4 5; do
    python benchmarks/harness/bench_quality.py --model "$1" --tag "$2" --kind exec --temperature 0.6 --seed $s
  done
  python benchmarks/harness/analyze_sampled.py baseline_sampled "$2"
}
# --- point 2: E5c (E5b + ja/ko off) coding, 80 sampled attempts
sampled $X/e5c_e5b_plus_jako_off/model.gguf e5c_e5b_plus_jako_off_sampled
# --- point 1: E6 grades + controls (build, then KLD on all 14 corpora)
for v in "--frac 0.05" "--frac 0.20" "--requant-only" "--frac 0.10 --random-control 0"; do
  python scripts/make_e6_prune.py $v || echo "build failed: $v"
done
for name in e6_requant_ctrl e6_prune5 e6_prune10 e6_prune20 e6_prune10_random0; do
  [ -f $X/$name/model.gguf ] && python benchmarks/harness/bench_nll.py --model $X/$name/model.gguf --tag $name
done
rm -f $X/e6_prune10_random0/model.gguf $X/e6_requant_ctrl/model.gguf
# coding, 80 sampled attempts each
for name in e6_prune5 e6_prune10 e6_prune20; do
  [ -f $X/$name/model.gguf ] && sampled $X/$name/model.gguf ${name}_sampled
done
# speed A/B (only when the PC is idle)
W=models/working/qwen3-8b-uncensored-Q4_K_M.gguf
for i in 1 2; do
  for pair in "orig:$W" "e5b:$X/e5b_remove_dead_thr0.1/model.gguf" "e6p5:$X/e6_prune5/model.gguf" \
              "e6p10:$X/e6_prune10/model.gguf" "e6p20:$X/e6_prune20/model.gguf"; do
    [ -f "${pair#*:}" ] || continue
    scripts/wait_idle.sh
    python benchmarks/harness/bench_perf.py --model "${pair#*:}" --repeats 3 --tag "e6_perf_${pair%%:*}$i" --config ngl=99,ctx=32768
  done
done
python tools/viz/export_viz_data.py
echo "e6 full done"
