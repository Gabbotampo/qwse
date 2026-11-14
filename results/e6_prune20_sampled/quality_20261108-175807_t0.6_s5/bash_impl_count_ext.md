```bash
#!/bin/bash

if [ $# -ne 1 ]; then
    echo "Usage: $0 DIR" 1>&2
    exit 1
fi

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "$DIR is not a directory" 1>&2
    exit 1
fi

declare -A ext_counts

find "$DIR" -type f -exec bash -c 'printf "%s\n" "${BASH_REPLAY_ORIG}"' {} \; | while read -r file; do
    if [[ "$file" == *.* ]]; then
        ext="${file##*.}"
        ext="${ext,,}"
    else
        ext="none"
    fi
    ext_counts["$ext"]=$(( ext_counts["$ext"] + 1 ))
done

for ext in "${!ext_counts[@]}"; do
    count="${ext_counts["$ext"]}"
    if [[ "$ext" == "none" ]]; then
        echo "(none) $count"
    else
        echo "$ext $count"
    fi
done | sort -k2,2nr -k1,1
```