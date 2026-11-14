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
    echo "Error: N must be a non-negative integer."
    exit 1
fi

# Change to the specified directory
cd "$DIR" || exit 1

# Find all .log files, sort by modification time, and keep the N most recent
if [ "$N" -eq 0 ]; then
    # Delete all .log files
    find . -maxdepth 1 -type f -name "*.log" -delete
else
    # Get list of .log files sorted by modification time (newest first)
    files=$(find . -maxdepth 1 -type f -name "*.log" -printf "%T+ %p\n" | sort -r | head -n "$N" | cut -d' ' -f2-)

    # Delete .log files not in the list
    for file in $(find . -maxdepth 1 -type f -name "*.log" | grep -vFf <(echo "$files")); do
        rm -f "$file"
    done
fi
```