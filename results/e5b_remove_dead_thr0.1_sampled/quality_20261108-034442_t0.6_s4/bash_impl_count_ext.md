```bash
#!/bin/bash

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: Directory not provided or not a directory" >&2
    exit 1
fi

DIR="$1"

find "$DIR" -type f | while read -r file; do
    ext=""
    if [[ "$file" == *.* ]]; then
        ext="${file##*.}"
    else
        ext="none"
    fi
    echo "$ext"
done | sort | uniq -c | sort -nrk1,1 -k2,2 | awk '{print $2 " " $1}'
```