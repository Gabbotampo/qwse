```bash
#!/bin/bash

DIR="$1"
N="$2"

if [ -z "$DIR" ] || [ -z "$N" ]; then
    echo "Usage: $0 <directory> <number>"
    exit 1
fi

cd "$DIR" || exit 1

# Find all .log files, sort by modification time, keep the N most recent
find . -maxdepth 1 -type f -name "*.log" -printf "%T+ %p\n" | sort -nr | tail -n "$N" | cut -d' ' -f2- > /tmp/log_files.txt

# Delete logs not in the list
while read -r file; do
    if ! grep -qF "$file" /tmp/log_files.txt; then
        rm -f "$file"
    fi
done < <(find . -maxdepth 1 -type f -name "*.log" -printf "%p\n")

rm /tmp/log_files.txt
```