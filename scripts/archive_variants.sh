#!/usr/bin/env bash
# Move experimental GGUFs to the external QWSE_DATA SSD: copy, verify sha256 on both sides, then remove the
# internal copy and leave ARCHIVED.json (MANIFEST and neurons files stay in place).
#   scripts/archive_variants.sh <variant> [...]
set -uo pipefail
cd "$(dirname "$0")/.."
DST=$QWSE_DATA/QWSE/models_experimental
mountpoint -q $QWSE_DATA || { echo "QWSE_DATA not mounted"; exit 1; }
mkdir -p "$DST"
for v in "$@"; do
  src=models/experimental/$v/model.gguf
  [ -f "$src" ] || { echo "$v: no model.gguf"; continue; }
  mkdir -p "$DST/$v"
  cp --reflink=never "$src" "$DST/$v/model.gguf" && sync "$DST/$v/model.gguf"
  cp models/experimental/$v/*.json "$DST/$v/" 2>/dev/null
  a=$(sha256sum "$src" | cut -d' ' -f1)
  b=$(sha256sum "$DST/$v/model.gguf" | cut -d' ' -f1)
  if [ "$a" = "$b" ]; then
    rm "$src"
    printf '{"archived_to": "%s", "sha256": "%s", "date": "%s", "restore": "cp %s %s"}\n' \
      "$DST/$v/model.gguf" "$a" "$(date -Iseconds)" "$DST/$v/model.gguf" "$src" > models/experimental/$v/ARCHIVED.json
    echo "$v archived $a"
  else
    echo "$v HASH MISMATCH ($a vs $b), internal copy kept"
  fi
done
df -h /home $QWSE_DATA | tail -2
