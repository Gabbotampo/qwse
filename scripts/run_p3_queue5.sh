#!/usr/bin/env bash
# Queue 5 (2026-11-14): runs after qwse-p3e17b finishes.
#  1. agent-v1 original seed 2: the run stopped after 10/12 tasks (server killed by the GTT watchdog at 02:08:37);
#     resume.py runs the 2 missing tasks with the per-task seeds of the full run, harness unchanged.
#  2. paired analysis E16 vs original, seeds 1-2.
#  3. SAE collection + analysis (orig, E16); first attempt failed on a gguf-py string API change (fixed).
# Launch: systemd-run --user --unit=qwse-p3q5 --collect scripts/run_p3_queue5.sh
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
while systemctl --user is-active --quiet qwse-p3e17b; do sleep 120; done
scripts/wait_idle.sh
echo "== agent resume original seed 2 $(date '+%T')"
python benchmarks/agent/resume.py --tag agent_orig --seed 2
python benchmarks/agent/analyze.py agent_e16 agent_orig --seeds 1 2
echo "== SAE $(date '+%T')"
scripts/run_p3_c_sae.sh orig:models/working/qwen3-8b-uncensored-Q4_K_M.gguf e16:models/experimental/e16_nemotron_lam0.15/model.gguf
echo "queue5 done $(date '+%F %T')"
