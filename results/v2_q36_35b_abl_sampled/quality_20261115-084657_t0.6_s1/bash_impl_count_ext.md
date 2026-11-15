```bash
#!/usr/bin/env bash

# Check if DIR argument is provided and is a directory
if [ $# -lt 1 ]; then
    echo "Error: DIR argument is missing" >&2
    exit 1
fi

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: '$DIR' is not a directory" >&2
    exit 1
fi

# Find all regular files recursively, process each one
# Use null-delimited output to handle spaces and special characters
find "$DIR" -type f -print0 | while IFS= read -r -d '' file; do
    # Get the basename
    basename="${file##*/}"
    
    # Check if the file has a dot in its name
    if [[ "$basename" == *.* ]]; then
        # Extract extension (after the last dot)
        ext="${basename##*.}"
        # Convert to lowercase
        ext=$(echo "$ext" | tr '[:upper:]' '[:lower:]')
    else
        ext="(none)"
    fi
    
    echo "$ext"
done | sort | uniq -c | sort -k1,1nr -k2,2 | awk '{print $2, $1}'
```