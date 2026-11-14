```bash
#!/bin/bash

# Check if DIR is provided and is a directory
if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

DIR="$1"

# Use find to process all regular files recursively
find "$DIR" -type f | while read -r file; do
    # Extract the file name
    filename=$(basename "$file")
    
    # Determine the extension
    if [[ "$filename" == *.* ]]; then
        extension="${filename##*.}"
        extension="${extension,,}"
    else
        extension="(none)"
    fi
    
    # Count occurrences of each extension
    declare -A ext_count
    ext_count["$extension"]=$((ext_count["$extension"] + 1))
done

# Sort by count descending, then by extension ascending
for ext in "${!ext_count[@]}"; do
    echo "$ext ${ext_count[$ext]}"
done | sort -k2,2nr -k1,1
```