#!/bin/bash
src="$1"
dest="$2"

shopt -s nullglob
files=("$src"/*.txt)
if [ ${#files[@]} -eq 0 ]; then
    exit 0
fi

for f in "${files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done
