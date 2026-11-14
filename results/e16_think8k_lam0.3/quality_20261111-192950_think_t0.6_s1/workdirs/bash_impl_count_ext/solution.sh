#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f | while read -r file; do
    filename=$(basename "$file")
    extension="${filename##*.}"
    if [ -z "$extension" ]; then
        extension="(none)"
    fi
    counts["$extension"]=$(( ${counts["$extension"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2nr -k1
