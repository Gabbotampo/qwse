```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

if [ ! -d "$src" ]; then
    echo "Error: SRC_DIR '$src' is not a directory"
    exit 1
fi

if [ ! -d "$dest" ]; then
    echo "Error: DEST_DIR '$dest' is not a directory"
    exit 1
fi

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

if [ $(ls -1 "$src"/*.txt | wc -l) -eq 0 ]; then
    echo "No .txt files found in '$src'"
    exit 0
fi
```