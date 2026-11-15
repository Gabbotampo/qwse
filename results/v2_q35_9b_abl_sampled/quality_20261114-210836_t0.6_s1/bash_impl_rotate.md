```bash
#!/usr/bin/env bash

set -euo pipefail

if [[ $# -ne 2 ]]; then
    echo "Usage: $0 <DIR> <N>" >&2
    exit 1
fi

DIR="$1"
N="$2"

if [[ ! -d "$DIR" ]]; then
    echo "Error: '$DIR' is not a directory" >&2
    exit 1
fi

if [[ $N -lt 0 ]]; then
    echo "Error: N must be 0 or greater" >&2
    exit 1
fi

# Handle N=0 separately to avoid sorting empty list issues
if [[ $N -eq 0 ]]; then
    find "$DIR" -maxdepth 1 -name '*.log' -print0 | xargs -0 -r rm --
    exit 0
fi

# Build list of files with modification time and original name
# Using null-terminated strings to handle spaces safely
files=()
while IFS= read -r -d '' file; do
    files+=("$file")
done < <(find "$DIR" -maxdepth 1 -name '*.log' -printf '%T@ %p\0')

# If no files found, exit gracefully
if [[ ${#files[@]} -eq 0 ]]; then
    exit 0
fi

# Sort by timestamp (first field) and take the first N
# We use a temp file to hold the sorted list of just the names
temp_file=$(mktemp)
trap "rm -f '$temp_file'" EXIT

# Extract just the filename from the "timestamp filename" format
for ((i=0; i<${#files[@]}; i++)); do
    printf '%s\n' "${files[$i]}"
done > "$temp_file"

# Sort the temp file by the timestamp embedded in the original find output
# Actually, let's re-do the sorting more cleanly:
# 1. Re-run find output to temp with timestamp
# 2. Sort that temp
# 3. Extract names

temp_sorted=$(mktemp)
trap "rm -f '$temp_file' '$temp_sorted'" EXIT

find "$DIR" -maxdepth 1 -name '*.log' -printf '%T@ %p\0' | \
    sort -z -t$'\t' -k1,1n | \
    cut -d$'\t' -f2- | \
    sort -z -t$'\t' -k1,1n -k2,2 > "$temp_sorted"

# Wait, the above pipeline is getting complex with nulls. Let's simplify:
# Use a single temp file with "timestamp<TAB>filename" pairs

temp_data=$(mktemp)
trap "rm -f '$temp_data'" EXIT

find "$DIR" -maxdepth 1 -name '*.log' -printf '%T@ %p\n' | sort -n > "$temp_data"

# Get the first N lines
count=0
while IFS= read -r line; do
    ((count++))
    if [[ $count -gt $N ]]; then
        break
    fi
    # Extract the filename (everything after the first space)
    filename="${line#* }"
    rm -- "$filename"
done < "$temp_data"
```