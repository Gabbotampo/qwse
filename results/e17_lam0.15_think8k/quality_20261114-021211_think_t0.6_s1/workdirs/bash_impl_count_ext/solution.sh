#!/bin/bash

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

declare -A counts

find "$1" -type f | while read -r file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; then
        ext="${filename##*.}"
        if [[ -z "$ext" ]]; then
            ext="(none)"
        else
            ext="${ext,,}"
        fi
    else
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1
