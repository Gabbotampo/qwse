```bash
#!/bin/bash

DIR="$1"
N="$2"

if [ -z "$DIR" ] || [ -z "$N" ]; then
    echo "Usage: $0 <directory> <number>"
    exit 1
fi

cd "$DIR" || exit 1

find . -maxdepth 1 -type f -name "*.log" -printf "%T+ %p\n" | sort -r | head -n "$N" | cut -d' ' -f2- | while read -r file; do
    touch "$file"
done

find . -maxdepth 1 -type f -name "*.log" -not -newermt "$(stat -c %Y "$file" 2>/dev/null || echo 0)" | while read -r file; do
    rm -f "$file"
done
```