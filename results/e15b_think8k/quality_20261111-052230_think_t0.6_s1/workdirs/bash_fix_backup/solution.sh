#!/bin/bash
src="$1"
dest="$2"

if [ -z "$src" ] || [ -z "$dest" ]; then
    echo "Usage: $0 SRC_DIR DEST_DIR"
    exit 1
fi

if [ ! -d "$src" ]; then
    echo "Error: SRC_DIR is not a directory"
    exit 1
fi

if [ ! -d "$dest" ]; then
    echo "Error: DEST_DIR is not a directory"
    exit 1
fi

txt_files=("$src"/*.txt)
if [ ${#txt_files[@]} -eq 0 ]; then
    echo "No .txt files found in $src"
    exit 1
fi

for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done
