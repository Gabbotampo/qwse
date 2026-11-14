#!/bin/bash

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

DIR="$1"
declare -A ext_counts

find "$DIR" -type f -print0 | while IFS= read -r -d $'\0' file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; then
        extension="${filename##*.}"
        extension="${extension,,}"
    else
        extension="(none)"
    fi
    ext_counts["$extension"]=$(( ext_counts["$extension"] + 1 ))
done

for ext in "${!ext_counts[@]}"; do
    echo "$ext ${ext_counts[$ext]}"
done | sort -k2,2nr -k1,1
