#!/usr/bin/env bash
# Queue 7 (2026-11-14): new-base candidates for the 30 % goal. Runs after the E16 rebuild check (qwse-p3e16rb) and the
# downloads (qwse-p3dlc). 1) Huihui Qwen3.6-35B-A3B abliterated GGUF -> .jns for Janas (flat layout, no planes, to
# save 21 GB of disk). 2) composite of Huihui Qwen3.5-9B abliterated (llama.cpp p3). 3) composite of the 35B (Janas).
# Launch: systemd-run --user --unit=qwse-p3q7 --collect scripts/run_p3_queue7.sh
# 2026-11-14 15:40: relaunched (was still waiting) with the Janas GPU benchmark before the 35B composite.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh
while systemctl --user is-active --quiet qwse-p3e16rb || systemctl --user is-active --quiet qwse-p3dlc; do sleep 120; done
C=models/candidates
G35=$C/huihui-qwen3.6-35b-a3b-abliterated/Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q4_K_M.gguf
J35=$C/huihui-qwen3.6-35b-a3b-abliterated/model.jns
G9=$C/huihui-qwen3.5-9b-abliterated/Huihui-Qwen3.5-9B-abliterated.i1-Q4_K_M.gguf
if [ ! -f $J35 ]; then
  FREE=$(df --output=avail -B1G . | tail -1)
  echo "== gguf2jns 35B $(date '+%T'), free ${FREE} GB"
  if [ "$FREE" -ge 25 ]; then
    nice -n 10 ~/janas/bin/x86_64-linux/gguf2jns $G35 $J35.part && mv $J35.part $J35 && sha256sum $J35 > $J35.sha256 \
      || { rm -f $J35.part; echo "gguf2jns failed"; }
  else
    echo "not enough disk for the .jns: skipping the 35B"
  fi
fi
scripts/wait_idle.sh
scripts/run_p3_composite.sh $G9 q35_9b_abl
if [ -f $J35 ]; then
  # 2026-11-14: measure how Janas should use the iGPU first; take "reply on GPU" for the run if it is faster
  # (exact, unlike JANAS_GPU_XFMA=0, which is measured but never chosen automatically)
  scripts/run_p3_janas_gpu_bench.sh $J35
  ARGS="--quality high --no-store --keep 2"
  G=$(python3 - <<'PY'
import re
def best(f):  # janas-bench rows: "<n> threads[ + GPU]  <prefill> tok/s  <decode> tok/s  [MTP greedy]  [MTP sampled]  cache"
    try:
        rows = [l for l in open(f"results/p3_janas/{f}.txt") if re.match(r"\s*\d+ threads", l)]
    except OSError:
        return 0.0
    v = [[float(x) for x in re.findall(r"([0-9.]+) tok/s", l)] for l in rows]
    return max((x[3] if len(x) >= 4 else x[1]) for x in v if len(x) >= 2) if v else 0.0  # sampled replies count
a, r = best("auto"), best("reply_gpu")
print("gpu" if a and r > 1.05 * a else "auto")
PY
)
  [ "$G" = gpu ] && ARGS="$ARGS --reply-on gpu"
  echo "Janas args for the composite: $ARGS"
  QWSE_JANAS_ARGS="$ARGS" scripts/run_p3_composite.sh $J35 q36_35b_abl
fi
echo "queue7 done $(date '+%F %T')"
