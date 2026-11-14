```bash
#!/bin/bash

if [ ! -d "$1" ]; then
    echo "Error: $1 is not a directory" >&2
    exit 1
fi

DIR="$1"
declare -A ext_counts

find "$DIR" -type f -exec bash -c 'for f; do
    ext="${f##*.}"
    if [ -z "$ext" ]; then
        ext="(none)"
    else
        ext="${ext,,}"
    fi
    ((ext_counts["$ext"]++))
done' _ {} + | sort -t $'\t' -k2,2nr -k1,1
```