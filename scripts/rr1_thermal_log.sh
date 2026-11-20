#!/usr/bin/env bash
# Records CPU temperature (Tctl), edge temperature, mean/min/max core frequency, MemAvailable and swap every 60 s
# while any rr1 unit is active (read-only; added 2026-11-18 after the CPU reached 105 °C in the 32k speed run).
# Since 2026-11-20 the log is a PRIVATE run record (docs/phase4/PHASE4_PRIVATE_RUN_RECORDS.md): it goes to
# $RR1_THERMAL_LOG_DIR if that is a verified private directory, else to a new run directory
# $HOME/.local/state/qwse/rr1-runs/<date>_thermal-log-<HHMMSS>/ - never into the repository. A logger error only stops
# the logger; the thermal guard is independent of it.
umask 077
PRIV=$(dirname "$0")/qwse_private.py
if [ -n "${RR1_THERMAL_LOG_DIR:-}" ]; then
  /usr/bin/python3 "$PRIV" check "$RR1_THERMAL_LOG_DIR" || { echo "thermal log directory refused" >&2; exit 1; }
  DIR=$RR1_THERMAL_LOG_DIR
else
  DIR=$(/usr/bin/python3 "$PRIV" newrun "thermal-log-$(date +%H%M%S)") || { echo "no private log directory" >&2; exit 1; }
fi
OUT=$DIR/thermal.log
[ -L "$OUT" ] && { echo "$OUT is a symbolic link: refused" >&2; exit 1; }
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
