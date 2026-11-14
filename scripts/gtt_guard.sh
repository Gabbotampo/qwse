#!/usr/bin/env bash
# Safety net (2026-11-12, after the 13:55 incident): if the amdgpu driver reports that the shared GPU memory (GTT) is
# exhausted, kill the PROJECT's llama.cpp processes at once, before the desktop / LM Studio are affected.
# Only processes whose executable is under this project's tools/ are killed; Ollama and LM Studio are never touched.
# Launch: systemd-run --user --unit=qwse-gttguard --collect scripts/gtt_guard.sh
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
journalctl -k -f -n 0 --no-pager | while read -r line; do
  case "$line" in
    *"Not enough memory for command submission"*|*"amdgpu_vm_validate() failed"*)
      pids=$(pgrep -f "^$ROOT/tools/llama.cpp[^ ]*/build/bin/llama-")
      if [ -n "$pids" ]; then
        echo "$(date '+%F %T') GTT exhausted: killing project llama.cpp processes $pids" | tee -a "$ROOT/logs/gtt_guard.log"
        kill $pids; sleep 2; kill -9 $pids 2>/dev/null
      fi ;;
  esac
done
