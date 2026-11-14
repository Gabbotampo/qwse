```bash
#!/bin/bash

DIR="$1"
N="$2"

if [ -z "$DIR" ] || [ -z "$N" ]; then
    echo "Usage: $0 <directory> <number>"
    exit 1
fi

if [ "$N" = "0" ]; then
    find "$DIR" -maxdepth 1 -type f -name "*.log" -exec rm -f {} \;
    exit 0
fi

# Get list of .log files in DIR (not recursive)
logs=("$DIR"/*.log)

# Sort by modification time, newest first
sorted=($(ls -t "$DIR"/*.log 2>/dev/null | sed 's/^\.\///'))

# Keep only the N most recent
keep=("${sorted[@]:0:N}")

# Delete files not in keep list
for file in "${logs[@]}"; do
    if [[ ! " ${keep[*]} " =~ " $file " ]]; then
        rm -f "$file"
    fi
done
```