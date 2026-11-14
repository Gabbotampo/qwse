#!/usr/bin/env bash
# Move project files (any path under the repo) to QWSE_DATA/QWSE/<same relative path>: throttled copy,
# sha256 on both sides, then delete the internal copy. Index: QWSE_DATA/QWSE/ARCHIVE_INDEX.tsv (+ logs/archive_index.tsv).
# Restore: cp "$QWSE_DATA/QWSE/<path>" "<path>"
#   scripts/archive_paths.sh <file> [...]
set -uo pipefail
cd "$(dirname "$0")/.."
ROOTD=$QWSE_DATA/QWSE
mountpoint -q $QWSE_DATA || { echo "QWSE_DATA not mounted"; exit 1; }
for f in "$@"; do
  [ -f "$f" ] || { echo "$f: not a file"; continue; }
  dst="$ROOTD/$f"; mkdir -p "$(dirname "$dst")"
  ionice -c3 rsync --bwlimit=${QWSE_BWLIMIT:-60M} "$f" "$dst" || { echo "$f copy FAILED"; continue; }
  sync "$dst"
  a=$(sha256sum "$f" | cut -d' ' -f1); b=$(sha256sum "$dst" | cut -d' ' -f1)
  if [ "$a" = "$b" ]; then
    rm "$f"
    printf '%s\t%s\t%s\n' "$f" "$a" "$(date -Iseconds)" | tee -a "$ROOTD/ARCHIVE_INDEX.tsv" >> logs/archive_index.tsv
    echo "$f archived"
  else
    echo "$f HASH MISMATCH, kept"
  fi
done
df -h /home $QWSE_DATA | tail -2
