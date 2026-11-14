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

find "$DIR" -type f -exec bash -c 'printf "%s\n" "${BASH_REFCALL}:${BASH_REFCALL:-0}"' {} \; | while read -r file; do
    ext="${file##*.}"
    if [ -z "$ext"; then
        ext="none"
    else
        ext="${ext,,}"
    fi
    ext_count["$ext"]=$(( ext_count["$ext"] + 1 ))
done

for ext in "${!ext_count[@]}"; do
    count="${ext_count[$ext]}"
    printf "%s %d\n" "$ext" "$count"
done | sort -k2,2nr -k1,1
```