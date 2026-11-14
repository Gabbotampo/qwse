#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

find "$DIR" -type f -exec basename {} \; | while read -r filename; do
    ext="${filename##*.}"
    if [ "${filename#*.}" = "$filename" ]; then
        ext="none"
    fi
    echo "$ext"
done | sort | uniq -c | awk '{print $2 " " $1}' | sort -k2,2nr -k1,1
