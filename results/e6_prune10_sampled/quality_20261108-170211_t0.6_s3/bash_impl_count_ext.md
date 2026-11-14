```bash
#!/bin/bash

if [ $# -ne 1 ]; then
    echo "Usage: $0 DIR" >&2
    exit 1
fi

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: '$DIR' is not a directory" >&2
    exit 1
fi

declare -A ext_count

find "$DIR" -type f -print0 | while IFS= read -r -d $'\0' file; do
    ext=""
    if [[ "$file" == *.* ]]; then
        ext="${file##*.}"
    fi
    ext="${ext,,}"
    ext_count["$ext"]=$(( ext_count["$ext"] + 1 ))
done

for ext in "${!ext_count[@]}"; do
    count="${ext_count[$ext]}"
    echo "$ext $count"
done | sort -k2,2nr -k1,1
```