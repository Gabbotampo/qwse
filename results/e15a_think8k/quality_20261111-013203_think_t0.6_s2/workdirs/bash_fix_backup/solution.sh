#!/usr/bin/env bash
src=$1
dest=$2

if [ ! -d "$src" ]; then
    echo "Error: $src is not a directory"
    exit 1
fi

if [ ! -d "$dest" ]; then
    echo "Error: $dest is not a directory"
    exit 1
fi

txt_files=("$src"/*.txt)

if [ ${#txt_files[@]} -eq 0 ]; then
    echo "Error: No .txt files found in $src"
    exit 1
fi

for f in "${txt_files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

exit 0
