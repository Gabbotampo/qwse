```bash
#!/bin/bash

if [ $# -ne 1 ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

dir="$1"

if [ ! -d "$dir" ]; then
    echo "Error: '$dir' is not a directory" >&2
    exit 1
fi

declare -A ext_counts

find "$dir" -type f -exec bash -c 'for file; do
    name="${file##*/}"
    ext="${name##*.}"
    if [ -z "$ext" ]; then
        ext="(none)"
    else
        ext="${ext,,}"
    fi
    ((ext_counts["$ext"]++))
done' _ {} + | sort -t $'\t' -k2,2nr -k1,1 | awk '{print $1, $2}'
```