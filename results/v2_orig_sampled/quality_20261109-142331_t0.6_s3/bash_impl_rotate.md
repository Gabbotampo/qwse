```bash
#!/bin/bash

# Check if DIR and N are provided
if [ "$#" -ne 2 ]; then
    echo "Usage: $0 <directory> <number>"
    exit 1
fi

DIR="$1"
N="$2"

# Check if N is a non-negative integer
if ! [[ "$N" =~ ^[0-9]+$ ]]; then
    echo "Error: N must be a non-negative integer"
    exit 1
fi

# Ensure directory exists
if [ ! -d "$DIR" ]; then
    echo "Error: Directory '$DIR' does not exist"
    exit 1
fi

# Find all .log files in DIR (not recursive)
log_files=($(find "$DIR" -maxdepth 1 -type f -name "*.log"))

# Sort by modification time (newest first)
sorted_logs=($(for file in "${log_files[@]}"; do echo "$(stat -c %Y "$file") $file"; done | sort -nr | cut -d' ' -f2-))

# Keep the N most recent ones
keep=${sorted_logs[@]:0:$N}

# Delete the rest
for file in "${sorted_logs[@]}"; do
    if [[ ! " ${keep[*]} " == *" $file "* ]]; then
        rm -f "$file"
    fi
done
```