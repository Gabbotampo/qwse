```bash
#!/bin/bash

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

DIR="$1"
declare -A ext_count

find "$DIR" -type f -exec bash -c 'for file; do
    ext="${file##*.}"
    [[ "$ext" == "" ]] && ext="none"
    ((ext_count["$ext"]++))
done' -- {} \;

for ext in "${!ext_count[@]}"; do
    echo "<$ext> ${ext_count[$ext]}"
done | sort -k2,2nr -k1,1
```