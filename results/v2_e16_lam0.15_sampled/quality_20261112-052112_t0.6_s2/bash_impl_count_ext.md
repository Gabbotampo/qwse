```bash
#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A ext_counts

find "$DIR" -type f -exec bash -c 'file="$1"; ext="${file##*.}"; if [ -z "$ext" ]; then ext="none"; fi; echo "$ext" | tr 'A-Z' 'a-z'' _ "$file" \; | while read -r ext _; do
    (( ext_counts["$ext"]++ ))
done

for ext in "${!ext_counts[@]}"; do
    echo "<$ext> ${ext_counts[$ext]}"
done | sort -t ' ' -k2,2nr -k1,1

```