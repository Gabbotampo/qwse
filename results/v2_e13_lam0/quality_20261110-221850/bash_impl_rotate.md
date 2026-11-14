```bash
#!/bin/bash

# Check if DIR and N are provided
if [ "$#" -ne 2 ]; then
    echo "Usage: $0 <DIR> <N>"
    exit 1
fi

DIR="$1"
N="$2"

# Check if N is a non-negative integer
if ! [[ "$N" =~ ^[0-9]+$ ]]; then
    echo "N must be a non-negative integer"
    exit 1
fi

# Find all .log files in DIR (not recursive)
log_files=("$DIR"/*.log)

# If N is 0, delete all .log files
if [ "$N" -eq 0 ]; then
    for file in "${log_files[@]}"; do
        if [ -f "$file" ]; then
            rm -f "$file"
        fi
    done
    exit 0
fi

# Sort files by modification time (newest first)
sorted_files=($(ls -t "$DIR"/*.log 2>/dev/null))

# Keep only the N most recent files
keep_files=("${sorted_files[@]:0:N}")

# Delete files not in keep_files
for file in "${log_files[@]}"; do
    if [ -f "$file" ]; then
        # Check if file is in keep_files
        in_keep=false
        for keep in "${keep_files[@]}"; do
            if [ "$file" = "$keep" ]; then
                in_keep=true
                break
            fi
        done
        if ! $in_keep; then
            rm -f "$file"
        fi
    fi
done
```