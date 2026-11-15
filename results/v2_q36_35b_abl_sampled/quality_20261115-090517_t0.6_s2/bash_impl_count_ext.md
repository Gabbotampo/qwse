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

# Use find to get all regular files, then process each one
# We use a while loop with null-delimited output to handle spaces and special characters
declare -A ext_counts

while IFS= read -r -d '' file; do
    # Get the basename
    basename="${file##*/}"
    
    # Check if there's a dot in the basename
    if [[ "$basename" == *.* ]]; then
        # Extract extension: text after the last dot
        ext="${basename##*.}"
        # Convert to lowercase
        ext="${ext,,}"
    else
        ext="(none)"
    fi
    
    # Increment count
    if [[ -v ext_counts["$ext"] ]]; then
        ext_counts["$ext"]=$(( ext_counts["$ext"] + 1 ))
    else
        ext_counts["$ext"]=1
    fi
done < <(find "$DIR" -type f -print0)

# Print results sorted by count descending, then by extension ascending
for ext in "${!ext_counts[@]}"; do
    echo "$ext ${ext_counts[$ext]}"
done | sort -t' ' -k2,2nr -k1,1
```