```bash
#!/bin/bash

if [ $# -ne 1 ]; then
    echo "Usage: $0 DIR" >&2
    exit 1
fi

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A ext_count

find "$DIR" -type f -exec bash -c 'printf "%s\n" "${0#"$DIR/"}" ' {} \; | while read -r file; do
    if [[ "$file" == *.* ]]; then
        ext="${file##*.}"
        ext="${ext,,}"
    else
        ext="none"
    fi
    ext_count["$ext"]=$(( ext_count["$ext"] + 1 ))
done

for ext in "${!ext_count[@]}"; do
    count=${ext_count["$ext"]}
    printf "%s %d\n" "$ext" "$count"
done | sort -k2,2nr -k1,1
```