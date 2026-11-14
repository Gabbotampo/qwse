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
        ext="${ext,,}"
    else
        ext="(none)"
    fi
    echo "$ext"
done | sort | uniq -c | sort -k1,1nr -k2,2 | awk '{print $2 " " $1}'
```