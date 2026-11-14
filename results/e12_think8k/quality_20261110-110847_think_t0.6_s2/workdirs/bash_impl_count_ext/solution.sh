#!/bin/bash

DIR="$1"

if [ $# -ne 1 ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A ext_counts

find "$DIR" -type f | while read -r file; do
    name=$(basename "$file")
    if [[ "$name" == *.* ]]; then
        ext="${name##*.}"
    else
        ext="(none)"
    fi
    ext_counts["$ext"]=$((ext_counts["$ext"] + 1))
done

for ext in "${!ext_counts[@]}"; do
    echo "$ext ${ext_counts[$ext]}"
done | sort -k2,2nr -k1,1
