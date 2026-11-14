#!/bin/bash

DIR="$1"

if [ -z "$DIR" ]; then
    echo "Error: missing directory argument" >&2
    exit 1
fi

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f -print0 | while IFS= read -r -d '' file; do
    name=$(basename "$file")
    if [[ "$name" == *.* ]]; then
        ext="${name##*.}"
    else
        ext="none"
    fi
    ext="${ext,,}"
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1
