```bash
#!/bin/bash

DIR="$1"

if [ -z "$DIR" ] || [ ! -d "$DIR" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

declare -A ext_counts

find "$DIR" -type f -exec bash -c 'file="$1"; ext="${file##*.}"; if [ -z "$ext" ]; then ext="(none)"; fi; echo "$ext" | tr 'A-Z' 'a-z';' _ {} \; | sort | uniq -c | sort -nrk1,1 -k2,2
```