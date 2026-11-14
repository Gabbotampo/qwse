#!/bin/bash

if [ $# -ne 1 ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A ext_count

find "$DIR" -type f | while read -r file; do
    filename=$(basename "$file")
    ext="${filename##*.}"
    if [ "$ext" = "$filename" ]; then
        ext="none"
    fi
    ext_count["$ext"]=$((ext_count["$ext"] + 1))
done

for ext in "${!ext_count[@]}"; do
    echo "${ext} ${ext_count[$ext]}"
done | sort -t ' ' -k2,2nr -k1,1
