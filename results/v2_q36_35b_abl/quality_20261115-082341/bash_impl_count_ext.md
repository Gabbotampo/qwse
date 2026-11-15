```bash
#!/usr/bin/env bash

if [ $# -lt 1 ]; then
    echo "Error: DIR argument is missing" >&2
    exit 1
fi

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: '$DIR' is not a directory" >&2
    exit 1
fi

# Find all regular files recursively, handle spaces in filenames
# For each file, extract the extension:
# - If the filename has no dot, extension is "(none)"
# - Otherwise, extension is the part after the last dot, converted to lowercase
# Count occurrences of each extension, sort by count descending then extension ascending

find "$DIR" -type f -print0 | while IFS= read -r -d '' file; do
    basename="${file##*/}"
    # Check if basename contains a dot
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