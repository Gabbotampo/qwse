

```bash
#!/usr/bin/env bash

if [ $# -eq 0 ]; then
    echo "Error: DIR is missing" >&2
    exit 1
fi

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: '$DIR' is not a directory" >&2
    exit 1
fi

# Find all regular files recursively, handle spaces in filenames
# For each file, extract the extension
# - If no dot in basename: extension is "(none)"
# - Extension is after the last dot, converted to lowercase
# Then count occurrences, sort by count descending, then extension ascending

find "$DIR" -type f -print0 | while IFS= read -r -d '' file; do
    # Get the basename
    basename="${file##*/}"
    
    # Check if there's a dot in the basename
    if [[ "$basename" == *.* ]]; then
        # Extract extension after the last dot
        ext="${basename##*.}"
        # Convert to lowercase
        ext=$(echo "$ext" | tr '[:upper:]' '[:lower:]')
    else
        ext="(none)"
    fi
    
    echo "$ext"
done | sort | uniq -c | sort -k1,1nr -k2,2 | awk '{print $2, $1}'
```