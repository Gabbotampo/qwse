```bash
#!/bin/bash

# Check if DIR argument is provided and is a directory
if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: Directory not provided or does not exist" >&2
    exit 1
fi

DIR="$1"

# Initialize associative array to count extensions
declare -A ext_counts

# Find all regular files recursively and process their extensions
find "$DIR" -type f | while read -r file; do
    # Extract filename
    filename=$(basename "$file")
    
    # Find the last dot position
    last_dot=$(expr index "$filename" ".")
    
    if [ "$last_dot" -ne 0 ]; then
        # Extract extension (after last dot)
        ext="${filename:$last_dot}"
        ext="${ext,,}"  # Convert to lowercase
    else
        ext="(none)"
    fi
    
    # Increment count for this extension
    ((ext_counts["$ext"]++))
done

# Sort by count descending, then by extension ascending
for ext in "${!ext_counts[@]}"; do
    count="${ext_counts[$ext]}"
    echo "$ext $count"
done | sort -k2,2nr -k1,1

exit 0
```