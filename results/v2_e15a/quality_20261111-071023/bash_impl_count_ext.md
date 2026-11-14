```bash
#!/bin/bash

DIR="$1"

if [ -z "$DIR" ] || [ ! -d "$DIR" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

declare -A ext_counts

find "$DIR" -type f | while read -r file; do
    name="${file##*/}"
    if [[ "$name" == *.* ]]; then
        ext="${name##*.}"
        ext="${ext,,}"
    else
        ext="none"
    fi
    ext_counts["$ext"]=$((ext_counts["$ext"] + 1))
done

for ext in "${!ext_counts[@]}"; do
    count="${ext_counts[$ext]}"
    echo "$ext $count"
done | sort -k2,2nr -k1,1
```