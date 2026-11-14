```bash
#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A ext_count

find "$DIR" -type f -exec sh -c 'for file; do
    ext="${file##*.}"
    ext="${ext,,}"
    if [ -z "$ext" ]; then
        ext="none"
    fi
    ext_count["$ext"]=$((ext_count["$ext"]+1))
done' {} + | sort -k2,2nr -k1,1 | while read -r ext count; do
    echo "<$ext> $count"
done
```