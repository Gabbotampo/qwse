```bash
#!/bin/bash

DIR="$1"
N="$2"

if [ -z "$DIR" ] || [ -z "$N" ]; then
    echo "Usage: $0 <directory> <number>"
    exit 1
fi

if [ "$N" -eq 0 ]; then
    find "$DIR" -maxdepth 1 -type f -name "*.log" -delete
    exit 0
fi

# Find all .log files in DIR (not recursive)
log_files=("$DIR"/*.log)

# Sort by modification time, newest first
sorted_logs=($(find "$DIR" -maxdepth 1 -type f -name "*.log" -printf "%T+ %p\n" | sort -k1,1nr | cut -d' ' -f2-))

# Keep only the N most recent
keep=${sorted_logs[@]:0:N}

# Delete the rest
for file in "${sorted_logs[@]}"; do
    if [[ ! " ${keep[*]} " =~ " $file " ]]; then
        rm -f -- "$file"
    fi
done
```