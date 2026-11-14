```bash
#!/bin/bash

# Check if the correct number of arguments are provided
if [ "$#" -ne 2 ]; then
    echo "Usage: $0 <DIR> <N>"
    exit 1
fi

DIR="$1"
N="$2"

# Check if N is a non-negative integer or zero
if ! [[ "$N" =~ ^[0-9]+$ ]]; then
    echo "Error: N must be a non-negative integer or zero."
    exit 1
fi

# Change to the specified directory
cd "$DIR" || { echo "Directory $DIR not found."; exit 1; }

# Find all .log files, sort by modification time, and keep the N most recent
find . -maxdepth 1 -type f -name '*.log' -printf '%T+ %p\n' | sort -k1,1r | head -n "$N" | cut -d' ' -f2- > /tmp/log_list.txt

# Delete all .log files not in the list
while IFS= read -r line; do
    if [ -f "$line" ]; then
        rm -f "$line"
    fi
done < /tmp/log_list.txt

# Clean up temporary file
rm -f /tmp/log_list.txt
```