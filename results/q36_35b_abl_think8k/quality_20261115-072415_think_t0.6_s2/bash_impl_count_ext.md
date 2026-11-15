

```bash
#!/usr/bin/env bash

if [[ $# -lt 1 ]]; then
    echo "Error: DIR argument is missing" >&2
    exit 1
fi

DIR="$1"

if [[ ! -d "$DIR" ]]; then
    echo "Error: '$DIR' is not a directory" >&2
    exit 1
fi

# Find all regular files, extract extensions, count them
# Use find to get regular files, then process each filename
find "$DIR" -type f -print0 | while IFS= read -r -d '' file; do
    # Get the basename
    basename="${file##*/}"
    
    # Check if there's a dot in the basename
    if [[ "$basename" == *.* ]]; then
        # Extract extension after the last dot
        ext="${basename##*.}"
        # Convert to lowercase
        ext="${ext,,}"
    else
        ext="(none)"
    fi
    
    echo "$ext"
done | sort | uniq -c | awk '{print $2, $1}' | sort -t' ' -k2,2nr -k1,1
```