```bash
#!/bin/bash

if [ ! -d "$1" ]; then
    echo "Error: $1 is not a directory" >&2
    exit 1
fi

DIR="$1"

find "$DIR" -type f | while read -r file; do
    name="${file##*/}"
    ext=""
    if [[ "$name" == *.* ]]; then
        ext="${name##*.}"
    fi
    echo "$ext"
done | sort | uniq -c | sort -nrk1,1 -k2,2 | while read -r count ext; do
    if [ -z "$ext" ]; then
        echo "(none) $count"
    else
        echo "$ext $count"
    fi
done
```