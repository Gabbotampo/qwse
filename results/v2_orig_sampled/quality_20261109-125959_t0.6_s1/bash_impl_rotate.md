```bash
#!/bin/bash

# Check if DIR and N are provided
if [ "$#" -ne 2 ]; then
    echo "Usage: $0 <directory> <number>"
    exit 1
fi

DIR="$1"
N="$2"

# Check if N is a valid number
if ! [[ "$N" =~ ^[0-9]+$ ]]; then
    echo "Error: N must be a non-negative integer"
    exit 1
fi

# Find all .log files in DIR (not recursive)
log_files=("$DIR"/*.log)

# Sort files by modification time, newest first
sorted_files=($(for file in "${log_files[@]}"; do
    echo "$(stat -c %Y "$file") $file"
done | sort -nr | cut -d' ' -f2-))

# Keep the N most recent files
keep=${sorted_files[@]:0:$N}

# Delete files not in the keep list
for file in "${sorted_files[@]}"; do
    if [[ ! " ${keep[*]} " == *" $file "* ]]; then
        rm -f "$file"
    fi
done
```