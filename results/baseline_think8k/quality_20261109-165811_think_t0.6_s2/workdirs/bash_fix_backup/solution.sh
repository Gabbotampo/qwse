#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src=$1
dest=$2

if [ -z "$src" ] || [ -z "$dest" ]; then
    echo "Usage: $0 SRC_DIR DEST_DIR"
    exit 1
fi

files=($src/*.txt)
if [ ${#files[@]} -eq 0 ]; then
    echo "No .txt files found in $src"
    exit 1
fi

for f in "${files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done
