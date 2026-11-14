#!/usr/bin/env bash
# Queue 7 (2026-11-14): new-base candidates for the 30 % goal. Runs after the E16 rebuild check (qwse-p3e16rb) and the
# downloads (qwse-p3dlc). 1) Huihui Qwen3.6-35B-A3B abliterated GGUF -> .jns for Janas (flat layout, no planes, to
# save 21 GB of disk). 2) composite of Huihui Qwen3.5-9B abliterated (llama.cpp p3). 3) composite of the 35B (Janas).
# Launch: systemd-run --user --unit=qwse-p3q7 --collect scripts/run_p3_queue7.sh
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
[ -f $J35 ] && scripts/run_p3_composite.sh $J35 q36_35b_abl
echo "queue7 done $(date '+%F %T')"
