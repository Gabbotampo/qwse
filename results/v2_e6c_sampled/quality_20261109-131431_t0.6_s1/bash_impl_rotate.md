```bash
#!/bin/bash

# Check if arguments are provided
if [ "$#" -ne 2 ]; then
    echo "Usage: $0 <DIR> <N>"
    exit 1
fi

DIR="$1"
N="$2"

# Check if N is a non-negative integer
if ! [[ "$N" =~ ^[0-9]+$ ]]; then
    echo "Error: N must be a non-negative integer."
    exit 1
fi

# Find all .log files in DIR (not recursive)
log_files=($(find "$DIR" -maxdepth 1 -type f -name "*.log"))

# Sort by modification time, newest first
sorted_logs=($(for f in "${log_files[@]}"; do echo "$(stat -c %Y "$f") $f"; done | sort -n | cut -d' ' -f2-))

# Keep only the N most recent
if [ "$N" -gt 0 ]; then
    keep=${sorted_logs[@]:0:$N}
else
    keep=()
fi

# Delete files not in keep
for f in "${log_files[@]}"; do
    if [[ ! " ${keep[*]} " =~ " $f " ]]; then
        rm -f "$f"
    fi
done
```