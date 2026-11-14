#!/bin/bash

DIR="$1"

if [ -z "$DIR" ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

if [ ! -d "$DIR" ]; then
    echo "Error: '$DIR' is not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f | while read -r file; do
    filename=$(basename "$file")
    ext="${filename##*.}"
    if [[ "$ext" == "$filename" ]]; then
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t' ' -k2,2nr -k1,1
