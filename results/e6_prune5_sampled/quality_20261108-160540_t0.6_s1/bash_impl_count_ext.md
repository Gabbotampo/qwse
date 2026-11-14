```bash
#!/bin/bash

if [ ! -d "$1" ]; then
    echo "Error: $1 is not a directory" >&2
    exit 1
fi

DIR="$1"

declare -A ext_counts

find "$DIR" -type f -print0 | while IFS= read -r -d $'\0' file; do
    ext=""
    if [[ "$file" == *.* ]]; then
        ext="${file##*.}"
    fi
    ext="${ext,,}"
    ext_counts["$ext"]=$(( ${ext_counts["$ext"]} + 1 ))
done

for ext in "${!ext_counts[@]}"; do
    echo "$ext ${ext_counts[$ext]}"
done | sort -k2,2nr -k1,1
```