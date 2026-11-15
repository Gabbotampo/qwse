<think>

</think>

```bash
#!/usr/bin/env bash

if [[ -z "$1" || ! -d "$1" ]]; then
    echo "Usage: $0 <directory>" >&2
    exit 1
fi

DIR="$1"

find "$DIR" -type f -print0 | while IFS= read -r -d '' file; do
    if [[ "$file" == *.* ]]; then
        ext="${file##*.}"
        ext="${ext,,}"
    else
        ext="(none)"
    fi
    echo "$ext"
done | sort | uniq -c | awk '{print $2, $1}' | sort -t ' ' -k2,2nr -k1,1
```