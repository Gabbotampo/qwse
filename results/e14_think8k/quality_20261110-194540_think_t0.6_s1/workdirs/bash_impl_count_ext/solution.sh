#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f | while read -r file; do
    filename=$(basename "$file")
    if [[ $filename == *.* ]]; then
        ext=${filename##*.}
    else
        ext=none
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t' ' -k2,2nr -k1,1
