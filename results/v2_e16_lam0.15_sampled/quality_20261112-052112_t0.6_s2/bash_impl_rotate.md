```bash
#!/bin/bash

DIR="$1"
N="$2"

if [ -z "$DIR" ] || [ -z "$N" ]; then
    echo "Usage: $0 <directory> <number>"
    exit 1
fi

cd "$DIR" || exit 1

# Get all .log files, sort by modification time, reverse to get most recent first
log_files=($(find . -maxdepth 1 -type f -name "*.log" -printf "%T+ %p\n" | sort -nr | cut -d' ' -f2-))

# Keep the N most recent files
if [ "$N" -eq 0 ]; then
    for file in "${log_files[@]}"; do
        rm -f "$file"
    done
else
    keep=${#log_files[@]}-$N
    for (( i=keep; i<${#log_files[@]}; i++ )); do
        rm -f "${log_files[i]}"
    done
fi
```