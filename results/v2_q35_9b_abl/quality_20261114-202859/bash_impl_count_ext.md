```bash
#!/usr/bin/env bash

if [[ $# -ne 1 ]] || [[ ! -d "$1" ]]; then
    echo "Usage: $0 DIR" >&2
    exit 1
fi

DIR="$1"

# Use find to get all regular files, handle spaces with -print0,
# then process each file to extract and count extensions.
find "$DIR" -type f -print0 | while IFS= read -r -d '' file; do
    # Extract the basename
    basename="${file##*/}"
    
    # Determine the extension
    if [[ "$basename" == *.* ]]; then
        # Get text after the last dot
        ext="${basename##*.}"
        # Convert to lowercase
        ext="${ext,,}"
    else
        ext="(none)"
    fi
    
    echo "$ext"
done | sort | uniq -c | awk '{print $2, $1}' | sort -k2,2nr -k1,1
```