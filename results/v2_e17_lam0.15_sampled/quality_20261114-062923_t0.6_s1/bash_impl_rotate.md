```bash
#!/bin/bash

# Check if DIR and N are provided
if [ $# -ne 2 ]; then
    echo "Usage: $0 <DIR> <N>"
    exit 1
fi

DIR="$1"
N="$2"

# Check if DIR exists
if [ ! -d "$DIR" ]; then
    echo "Directory '$DIR' does not exist."
    exit 1
fi

# Handle N=0 case
if [ "$N" -eq 0 ]; then
    find "$DIR" -maxdepth 1 -type f -name "*.log" -delete
    exit 0
fi

# Find all .log files in DIR (not recursive)
log_files=("$DIR"/*.log)

# Sort files by modification time (newest first)
sorted_files=($(for f in "${log_files[@]}"; do echo "$(stat -c %Y "$f") $f"; done | sort -nr | cut -d' ' -f2-))

# Keep the N most recent
keep=${sorted_files[@]:0:N}

# Delete files not in the keep list
for f in "${sorted_files[@]}"; do
    if [[ ! " ${keep[*]} " =~ " $f " ]]; then
        rm -f "$f"
    fi
done
```