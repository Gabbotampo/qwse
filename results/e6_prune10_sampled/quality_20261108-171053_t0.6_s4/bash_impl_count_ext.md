```bash
#!/bin/bash

if [ $# -ne 1 ]; then
    echo "Usage: $0 DIR" >&2
    exit 1
fi

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "$DIR is not a directory" >&2
    exit 1
fi

declare -A ext_count

find "$DIR" -type f | while read -r file; do
    name="${file##*/}"
    ext="${name##*.}"
    if [ -z "$ext" ]; then
        ext="none"
    else
        ext="${ext,,}"
    fi
    ((ext_count["$ext"]++))
done

for ext in "${!ext_count[@]}"; do
    echo "<$ext> ${ext_count[$ext]}"
done | sort -k2,2nr -k1,1
```