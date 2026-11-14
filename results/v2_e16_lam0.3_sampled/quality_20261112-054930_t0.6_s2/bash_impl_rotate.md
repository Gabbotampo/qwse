```bash
#!/bin/bash

DIR="$1"
N="$2"

if [ -z "$DIR" ] || [ -z "$N" ]; then
    echo "Usage: $0 <directory> <number>"
    exit 1
fi

cd "$DIR" || exit 1

find . -maxdepth 1 -type f -name '*.log' -printf '%T+ %p\n' | sort -r | head -n "$N" | cut -d' ' -f2- > temp_list.txt

while IFS= read -r file; do
    if ! grep -q "$file" temp_list.txt; then
        rm -f "$file"
    fi
done < <(find . -maxdepth 1 -type f -name '*.log' -printf '%p\n')

rm temp_list.txt
```