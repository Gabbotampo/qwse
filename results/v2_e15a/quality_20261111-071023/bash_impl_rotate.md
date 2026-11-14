```bash
#!/bin/bash

DIR="$1"
N="$2"

if [ -z "$DIR" ] || [ -z "$N" ]; then
    echo "Usage: $0 <directory> <number>"
    exit 1
fi

if [ ! -d "$DIR" ]; then
    echo "Directory '$DIR' does not exist."
    exit 1
fi

# Find all .log files in DIR (not recursive)
log_files=("$DIR"/*.log)

# Sort by modification time, newest first
sorted_logs=($(find "$DIR" -maxdepth 1 -type f -name "*.log" -printf "%T+ %p\n" | sort -r | cut -d' ' -f2-))

# Keep the N most recent
if [ "$N" -eq 0 ]; then
    keep=()
else
    keep=("${sorted_logs[@]:0:N}")
fi

# Delete logs not in keep list
for log in "${sorted_logs[@]}"; do
    if [[ ! " ${keep[@]} " =~ " $log " ]]; then
        rm -f "$log"
    fi
done
```