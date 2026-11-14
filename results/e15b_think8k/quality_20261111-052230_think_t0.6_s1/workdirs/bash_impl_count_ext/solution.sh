#!/bin/bash

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

declare -A counts

find "$1" -type f -print0 | while read -d '' file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; then
        ext="${filename##*.}"
    else
        ext="(none)"
    fi
    counts["$ext"]=$((counts["$ext"]+1))
done

for ext in "${!counts[@]}"; do
    echo "${counts[$ext]} $ext"
done | sort -k1,1nr -k2
