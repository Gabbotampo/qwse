```bash
#!/bin/bash

# Check if DIR is provided and is a directory
if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

DIR="$1"
declare -A ext_counts

# Find all regular files recursively and process each file
find "$DIR" -type f | while read -r file; do
    # Extract the file name
    filename=$(basename -- "$file")
    # Check for dot in filename
    if [[ "$filename" == *.* ]]; then
        # Extract extension in lowercase
        ext="${filename##*.}"
        ext="${ext,,}"
    else
        ext="(none)"
    fi
    # Increment count for the extension
    ((ext_counts["$ext"]++))
done

# Sort by count descending, then by extension ascending
for ext in "${!ext_counts[@]}"; do
    count=${ext_counts["$ext"]}
    echo "$ext $count"
done | sort -k2,2nr -k1,1

```