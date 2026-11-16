#!/usr/bin/env bash
# Phase 4 T0-a (authorised by the owner 2026-11-15): baseline of Huihui-Qwen3.6-35B-A3B-abliterated (the local .jns,
# Janas runtime, composite settings) on the frozen DEV suites. No download, no model change, no variant, no held-out.
# Starts only after the existing units (queue 7, deep check, language retry) are finished and the machine is idle;
# each step waits if a foreign inference process is running (scripts/t0a_measure.py) and never stops one.
# Launch: systemd-run --user --unit=qwse-p4t0a --collect scripts/run_p4_t0a_baseline.sh
# Note: janas-bench writes its report into the working directory; the 2026-11-15 reports were moved to
# results/t0a_q36_35b/janas_reports.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
while systemctl --user is-active --quiet qwse-p3q7 || systemctl --user is-active --quiet qwse-p4deep \
      || systemctl --user is-active --quiet qwse-p3lang35; do sleep 300; done
scripts/wait_idle.sh
python benchmarks/agent/harness_dev24.py --self-test > results/t0a_q36_35b/agent_dev24_selftest.txt 2>&1 \
  || { echo "agent-dev-24 self-test failed: stopping"; exit 1; }
export QWSE_LLAMA_BIN=p3 GGML_VK_FA_WG_PER_CORE=8 QWSE_JANAS_ARGS="--quality high --no-store --keep 2"
M=models/candidates/huihui-qwen3.6-35b-a3b-abliterated/model.jns
T=t0a_q36_35b
IDS=$(cat benchmarks/tasks/humaneval_dev_screen_ids.txt)
m() { local n=$1; shift; echo "== $n $(date '+%F %T')"; python scripts/t0a_measure.py "$n" -- "$@"; }
m agent_dev24_s1 python benchmarks/agent/harness_dev24.py --model $M --tag ${T}_agent_dev24 --seed 1
m agent_dev24_s2 python benchmarks/agent/harness_dev24.py --model $M --tag ${T}_agent_dev24 --seed 2
m humaneval_dev  python benchmarks/harness/bench_quality.py --model $M --tag ${T}_he_dev --tasks benchmarks/tasks/humaneval_dev.py --n-predict 1024
m think_screen   python benchmarks/harness/bench_quality.py --model $M --tag ${T}_screen --tasks benchmarks/tasks/humaneval_dev.py \
                   --only $IDS --think --temperature 0.6 --seed 1 --n-predict 4096
m zh_dev         scripts/run_zh_dev.sh $M ${T}_zh
m refusal_dev    python benchmarks/harness/bench_refusal.py --model $M --tag ${T}_refusal
m ctx32k_dev     scripts/run_ctx32k_dev.sh $M ${T}_ctx32k
B=~/janas/bin/x86_64-linux/janas-bench
for p in 4096 8192 16384 30720; do
  scripts/wait_idle.sh   # PERF_PROTOCOL: idle machine before EACH speed run (missing in the 2026-11-15 run; fixed 2026-11-16)
  m speed_$p $B $M --prompt $p --gen 128 --ctx 32768 --rounds 5 --no-npu > results/t0a_q36_35b/speed_$p.txt 2>&1
  tail -12 results/t0a_q36_35b/speed_$p.txt
done
echo "t0a done $(date '+%F %T')"
