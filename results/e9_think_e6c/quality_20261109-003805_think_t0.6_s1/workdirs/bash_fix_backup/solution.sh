#!/bin/bash
# Usage: backup.sh SRC_DIR DEST_DIR
src=$1
dest=$2

if [ ! -d "$src" ]; then
    echo "SRC_DIR $src is not a directory"
    exit 1
fi

if [ ! -d "$dest" ]; then
    echo "DEST_DIR $dest is not a directory"
    exit 1
fi

files=("$src"/*.txt)
if [ ${#files[@]} -eq 0 ]; then
    echo "No .txt files found in $src"
    exit 1
fi

for f in "${files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done
