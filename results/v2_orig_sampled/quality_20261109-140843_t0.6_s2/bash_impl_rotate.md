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
log_files=("$DIR"/*.log)

# Sort by modification time, newest first
sorted_logs=($(ls -t "$DIR"/*.log 2>/dev/null))

# Keep the N most recent ones
keep=${sorted_logs[@]:0:$N}

# Delete all .log files not in the keep list
for file in "${log_files[@]}"; do
    if [[ ! " ${keep[*]} " == " $file " ]]; then
        rm -f "$file"
    fi
done
```