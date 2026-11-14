```bash
#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A ext_counts

find "$DIR" -type f -print0 | while IFS= read -r -d '' file; do
    filename="${file##*/}"
    if [[ "$filename" == *.* ]]; then
        ext="${filename##*.}"
        ext="${ext,,}"
    else
        ext="(none)"
    fi
    ((ext_counts["$ext"]++))
done

for ext in "${!ext_counts[@]}"; do
    count="${ext_counts[$ext]}"
    echo "<$ext> $count"
done | sort -t ' ' -k2,2nr -k1,1

```