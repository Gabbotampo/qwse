```bash
#!/bin/bash

if [ $# -ne 1 ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: '$DIR' is not a directory" >&2
    exit 1
fi

declare -A ext_counts

find "$DIR" -type f | while read -r file; do
    name="${file##*/}"
    if [[ "$name" == *.* ]]; then
        ext="${name##*.}"
        ext="${ext,,}"
    else
        ext="(none)"
    fi
    ((ext_counts["$ext"]++))
done

for ext in "${!ext_counts[@]}"; do
    echo "$ext ${ext_counts[$ext]}"
done | sort -k2,2nr -k1,1
```