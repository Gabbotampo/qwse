```bash
#!/bin/bash

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

dir="$1"
declare -A ext_counts

find "$dir" -type f | while read -r file; do
    name="${file##*/}"
    ext=""
    if [[ "$name" == *. ]]; then
        ext="${name##*.}"
        ext="${ext,,}"
    else
        ext="none"
    fi
    ext_counts["$ext"]=$((ext_counts["$ext"] + 1))
done

for ext in "${!ext_counts[@]}"; do
    count="${ext_counts[$ext]}"
    echo "<$ext> $count"
done | sort -k2,2nr -k1,1
```