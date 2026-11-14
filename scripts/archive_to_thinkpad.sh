#!/usr/bin/env bash
# Move files that are not needed right now to the user's ThinkPad (ssh host "thinkpad"), user-authorised 2026-11-14.
# Nothing is lost: each item is copied with rsync, its sha256 is computed on both machines, and only if every file
# matches is the local copy removed. Model folders keep their small files (MANIFEST.json, logs) here; only the
# large file moves, and a pointer "<file>.ON_THINKPAD" is left in its place.
# Index: ARCHIVE_THINKPAD.tsv (here, and a copy on the ThinkPad).
# Restore one item:  rsync -a thinkpad:Progetti/QWSE_archive/<dest>  <original path>   (see the index)
#   scripts/archive_to_thinkpad.sh <path>...      (absolute or relative to the repo)
set -uo pipefail
cd "$(dirname "$0")/.."
ROOT=$PWD
SSD=$QWSE_DATA/QWSE
REMOTE=Progetti/QWSE_archive
IDX=$ROOT/ARCHIVE_THINKPAD.tsv
[ -f "$IDX" ] || printf 'original_path\tthinkpad_path\tbytes\tsha256\tmoved_at\n' > "$IDX"
SSH="ssh -o Compression=no -o ServerAliveInterval=30"

dest_of() {  # local path -> path under ~/Progetti/QWSE_archive on the ThinkPad
  local p=$1
  case "$p" in
    "$SSD"/*) echo "QWSE_DATA/${p#"$SSD"/}" ;;
    "$ROOT"/*) echo "local/${p#"$ROOT"/}" ;;
    *) echo "other${p}" ;;
  esac
}

LIST='find "$1" -type f -print0 | LC_ALL=C sort -z | xargs -0 -r sha256sum'  # same byte order on both hosts

move_one() {
  local src
  src=$(realpath -s "$1")
  [ -e "$src" ] || { echo "skip (missing): $src"; return 0; }
  local dst; dst=$(dest_of "$src")
  echo "== $(date '+%T') $src -> thinkpad:$REMOTE/$dst ($(du -sh "$src" | cut -f1))"
  $SSH thinkpad "mkdir -p '$REMOTE/$(dirname "$dst")'" || return 1
  nice -n 15 ionice -c3 rsync -a --partial --whole-file -e "$SSH" "$src" "thinkpad:$REMOTE/$(dirname "$dst")/" \
    || { echo "rsync failed: $src (kept)"; return 1; }
  local here there
  here=$(cd "$(dirname "$src")" && nice -n 15 ionice -c3 bash -c "$LIST" _ "$(basename "$src")")
  there=$($SSH thinkpad "cd '$REMOTE/$(dirname "$dst")' && nice -n 15 bash -c '$LIST' _ '$(basename "$dst")'")
  if [ -z "$here" ] || [ "$here" != "$there" ]; then
    echo "VERIFY FAILED: $src (kept)"; return 1
  fi
  local bytes; bytes=$(du -sb "$src" | cut -f1)
  local top; top=$(echo "$here" | sha256sum | cut -c1-64)  # one hash over the sorted per-file list
  printf '%s\t%s\t%s\t%s\t%s\n' "$src" "$REMOTE/$dst" "$bytes" "$top" "$(date '+%F %T')" >> "$IDX"
  if [ -f "$src" ]; then
    printf 'moved to thinkpad:%s\nsha256 %s\nbytes %s\n%s\n' "$REMOTE/$dst" "$(echo "$here" | cut -d' ' -f1)" "$bytes" \
      "$(date '+%F %T')" > "$src.ON_THINKPAD"
  else
    printf 'moved to thinkpad:%s\n%s\n' "$REMOTE/$dst" "$(date '+%F %T')" > "${src%/}.ON_THINKPAD"
  fi
  rm -rf "$src"
  rsync -a -e "$SSH" "$IDX" "thinkpad:$REMOTE/ARCHIVE_THINKPAD.tsv"
  echo "   verified, moved"
}

fail=0
for p in "$@"; do move_one "$p" || fail=$((fail + 1)); done
echo "archive done $(date '+%F %T'), failures: $fail"
df -h /home "$SSD" 2>/dev/null | tail -2
