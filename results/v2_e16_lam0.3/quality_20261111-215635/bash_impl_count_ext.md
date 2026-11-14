```bash
#!/bin/bash

DIR="$1"

if [ -z "$DIR" ] || [ ! -d "$DIR" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

declare -A ext_counts

find "$DIR" -type f -exec bash -c 'for file; do
    ext="${file##*.}"
    if [ -z "$ext" ]; then
        ext="(none)"
    else
        ext="${ext,,}"
    fi
    ((ext_counts["$ext"]++))
done' _ {} + | sort -t $'\t' -k2,2nr -k1,1
```