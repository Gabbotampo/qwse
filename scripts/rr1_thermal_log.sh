#!/usr/bin/env bash
# Records CPU temperature (Tctl), edge temperature, mean/min/max core frequency, MemAvailable and swap every 60 s
# while any rr1 unit is active (read-only; added 2026-11-18 after the CPU reached 105 °C in the 32k speed run).
OUT=$(dirname "$0")/../results/rr1_q36_35b/thermal.log
[ -e "$OUT" ] || echo "time tctl_C edge_C mhz_mean mhz_min mhz_max memavail_MiB swapused_MiB active_unit" > "$OUT"
while systemctl --user is-active --quiet qwse-rr1 || systemctl --user is-active --quiet qwse-rr1-s2rerun \
      || systemctl --user is-active --quiet qwse-rr1-rerun2 \
      || systemctl --user is-active --quiet qwse-rr1-rerun3 || systemctl --user is-active --quiet qwse-rr1-regr; do
  t=$(sensors 2>/dev/null | awk '/Tctl/ {gsub(/[+°C]/,"",$2); print $2}')
  e=$(sensors 2>/dev/null | awk '/edge/ {gsub(/[+°C]/,"",$2); print $2}')
  f=$(awk '/MHz/ {s+=$4; n++; if(mn==""||$4<mn) mn=$4; if($4>mx) mx=$4} END {printf "%.0f %.0f %.0f", s/n, mn, mx}' /proc/cpuinfo)
  m=$(awk '/MemAvailable/ {a=$2} /SwapTotal/ {st=$2} /SwapFree/ {sf=$2} END {printf "%d %d", a/1024, (st-sf)/1024}' /proc/meminfo)
  u=$(systemctl --user list-units 'qwse-rr1-*.scope' --no-legend 2>/dev/null | awk '{print $1}' | head -1)
  echo "$(date '+%F %T') $t $e $f $m ${u:--}" >> "$OUT"
  sleep 60
done
