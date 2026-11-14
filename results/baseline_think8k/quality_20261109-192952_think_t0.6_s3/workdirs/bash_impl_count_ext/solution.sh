#!/bin/bash

if [ -z "$1" ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

if [ ! -d "$1" ]; then
    echo "Error: '$1' is not a directory" >&2
    exit 1
fi

declare -A counts

find "$1" -type f -print0 | while IFS= read -r -d '' file; do
    file_name=$(basename "$file")
    if [[ "$file_name" == *.* ]]; then
        ext="${file_name##*.}"
    else
        ext="(none)"
    fi
    counts[$ext]=$(( ${counts[$ext]:-0} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t' ' -k2,2nr -k1,1
