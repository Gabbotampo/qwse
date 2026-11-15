<think>

</think>

```bash
#!/usr/bin/env bash

if [[ $# -ne 1 ]] || [[ ! -d "$1" ]]; then
    echo "Usage: $0 <directory>" >&2
    exit 1
fi

DIR="$1"

find "$DIR" -type f -print0 | while IFS= read -r -d '' file; do
    basename="${file##*/}"
    
    if [[ "$basename" == *.* ]]; then
        ext="${basename##*.}"
        ext=$(echo "$ext" | tr '[:upper:]' '[:lower:]')
    else
        ext="(none)"
    fi
    
    echo "$ext"
done | sort | uniq -c | awk '{print $2, $1}' | sort -k2,2nr -k1,1
```