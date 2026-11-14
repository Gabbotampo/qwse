```bash
#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A ext_count

find "$DIR" -type f | while read -r file; do
    ext="${file##*.}"
    if [ -z "$ext" ]; then
        ext="none"
    else
        ext="${ext,,}"
    fi
    ext_count["$ext"]=$(( ext_count["$ext"] + 1 ))
done

for ext in "${!ext_count[@]}"; do
    count="${ext_count[$ext]}"
    if [ "$ext" = "none" ]; then
        echo "none $count"
    else
        echo "$ext $count"
    fi
done | sort -k2,2nr -k1,1
```