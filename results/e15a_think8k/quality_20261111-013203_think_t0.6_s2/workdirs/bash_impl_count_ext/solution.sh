#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A counts

while IFS= read -r -d '' file; do
    base=$(basename "$file")
    if [[ "$base" == *.* ]]; then
        ext="${base##*.}"
        ext="${ext,,}"
    else
        ext="(none)"
    fi
    counts["$ext"]=$((counts["$ext"] + 1))
done < <(find "$DIR" -type f -print0)

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1
