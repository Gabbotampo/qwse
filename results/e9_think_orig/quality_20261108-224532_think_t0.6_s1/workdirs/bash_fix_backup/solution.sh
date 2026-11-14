#!/bin/bash
src="$1"
dest="$2"

copied=0

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
        copied=1
    fi
done

if [ $copied -eq 0 ]; then
    exit 0
fi
