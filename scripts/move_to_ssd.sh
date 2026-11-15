#!/usr/bin/env bash
# Move items not needed right now from the internal NVMe to the external SSD (QWSE_DATA), owner's request 2026-11-15.
# Nothing is lost: copy with rsync, sha256 of every file on both sides, local copy removed only if all match; a
# <item>.ON_SSD note stays in place and every file is recorded in QWSE_DATA/QWSE/ARCHIVE_INDEX.tsv.
# Restore: rsync -a $QWSE_DATA/QWSE/local/<path> <path>
# Low priority (ionice idle) so the running benchmarks are not disturbed.
set -uo pipefail
cd "$(dirname "$0")/.."
SSD=$QWSE_DATA/QWSE
IDX=$SSD/ARCHIVE_INDEX.tsv
mountpoint -q $QWSE_DATA || { echo "SSD not mounted"; exit 1; }
fail=0
for item in "$@"; do
  item=${item%/}
  [ -e "$item" ] || { echo "missing: $item"; continue; }
  dst=$SSD/local/$item
  need=$(du -sb "$item" | cut -f1); free=$(df --output=avail -B1 $SSD | tail -1)
  [ $((need + 2000000000)) -lt "$free" ] || { echo "not enough space on the SSD for $item"; fail=1; continue; }
  echo "== $(date '+%T') $item -> $dst ($(du -sh "$item" | cut -f1))"
  mkdir -p "$(dirname "$dst")"
  nice -n 15 ionice -c3 rsync -a "$item/" "$dst/" 2>/dev/null || nice -n 15 ionice -c3 rsync -a "$item" "$(dirname "$dst")/" \
    || { echo "rsync failed: $item (kept)"; fail=1; continue; }
  a=$(cd "$item" 2>/dev/null && find . -type f -print0 | LC_ALL=C sort -z | xargs -0 -r nice -n 15 ionice -c3 sha256sum || nice ionice -c3 sha256sum "$item" | cut -d' ' -f1)
  b=$(cd "$dst" 2>/dev/null && find . -type f -print0 | LC_ALL=C sort -z | xargs -0 -r nice -n 15 ionice -c3 sha256sum || nice ionice -c3 sha256sum "$dst" | cut -d' ' -f1)
  if [ -n "$a" ] && [ "$a" = "$b" ]; then
    printf '%s\n' "$a" | while read -r h f; do printf '%s\t%s\t%s\n' "$item/${f#./}" "$h" "$(date -Iseconds)" >> "$IDX"; done
    rm -rf -- "$item"
    printf 'moved to %s (sha256 verified, %s)\n' "$dst" "$(date '+%F %T')" > "$item.ON_SSD"
    echo "   verified, moved"
  else
    echo "   CHECKSUM MISMATCH: $item kept"; fail=1
  fi
done
echo "ssd move done $(date '+%F %T'), failures: $fail"
