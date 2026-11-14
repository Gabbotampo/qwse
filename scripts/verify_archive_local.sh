#!/usr/bin/env bash
# Verify archived variants by copying them to the internal disk at low speed (USB enclosure hangs under
# sustained load), hashing the LOCAL copy, then deleting the temporary copy. Archive stays on QWSE_DATA.
#   scripts/verify_archive_local.sh <variant> [...]
set -uo pipefail
cd "$(dirname "$0")/.."
TMP=checkpoints/verify_tmp; mkdir -p $TMP
for v in "$@"; do
  j=models/experimental/$v/ARCHIVED.json
  f=$(python3 -c "import json;print(json.load(open('$j'))['archived_to'])")
  want=$(python3 -c "import json;print(json.load(open('$j'))['sha256'])")
  if ! mountpoint -q $QWSE_DATA; then echo "$v SKIPPED (disk not mounted)"; continue; fi
  ionice -c3 rsync --bwlimit=${QWSE_BWLIMIT:-30M} --partial "$f" $TMP/$v.gguf 2>&1 | tail -1
  got=$(sha256sum $TMP/$v.gguf 2>/dev/null | cut -d' ' -f1)
  [ "$got" = "$want" ] && echo "$v OK" || echo "$v FAILED (got '${got}')"
  rm -f $TMP/$v.gguf
  sleep ${QWSE_PAUSE:-60}   # let the enclosure cool down between files
done
