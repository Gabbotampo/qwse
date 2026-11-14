#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f -print0 | while IFS= read -r -d '' filename; do
    basename_filename=$(basename "$filename")
    if [[ "$basename_filename" == *.* ]]; then
        extension_part="${basename_filename##*.}"
    else
        extension_part="(none)"
    fi
    extension="${extension_part,,}"
    counts["$extension"]=$((counts["$extension"] + 1))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t ' ' -k2,2nr -k1,1
