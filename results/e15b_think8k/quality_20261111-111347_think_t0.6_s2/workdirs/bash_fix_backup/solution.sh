#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"
files=("$src"/*.txt)
if [[ ${#files[@]} -eq 0 ]]; then
    exit 0
fi
for f in "${files[@]}"; do
    if [[ -f "$f" ]]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done
