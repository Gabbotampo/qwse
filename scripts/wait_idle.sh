#!/usr/bin/env bash
# Block until the machine is idle enough for speed benchmarks: 1-min load < QWSE_IDLE_LOAD (default 2.0; was 1.2, too strict for the desktop at ~1.0 idle) and >= 9 GiB available,
# both sustained for 120 s. Speed numbers measured on a loaded desktop are not comparable (see results/_invalid).
# LM Studio (installed 2026-11-12): free the GPU before measuring, like `ollama stop` in the harness
# only if LM Studio is already running: `lms` would otherwise START its background service (found 2026-11-13)
pgrep -f "lm-studio" >/dev/null && [ -x "$HOME/.lmstudio/bin/lms" ] && timeout 20 "$HOME/.lmstudio/bin/lms" unload --all >/dev/null 2>&1 || true
# Unsloth Studio (2026-11-30, replaces LM Studio): a restart of its user service unloads any model it serves
if pgrep -f "unsloth.*/llama.cpp/build/bin/llama-server" >/dev/null && systemctl --user is-active -q unsloth-studio; then
    systemctl --user restart unsloth-studio >/dev/null 2>&1 || true
fi
need=$((9 * 1024 * 1024)); ok=0
while [ $ok -lt 120 ]; do
    load=$(cut -d' ' -f1 /proc/loadavg); avail=$(awk '/MemAvailable/ {print $2}' /proc/meminfo)
    if awk -v l="$load" -v t="${QWSE_IDLE_LOAD:-2.0}" 'BEGIN{exit !(l < t)}' && [ "$avail" -ge "$need" ]; then ok=$((ok + 10)); else ok=0; fi
    sleep 10
done
echo "idle at $(date '+%F %T'): load $(cut -d' ' -f1 /proc/loadavg), MemAvailable $(awk '/MemAvailable/ {print int($2/1048576)}' /proc/meminfo) GiB"
