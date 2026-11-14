```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

if [[ ! -d "$src" || ! -w "$dest" ]]; then
    echo "Error: Source directory does not exist or is not writable."
    exit 1
fi

for f in "$src"/*.txt; do
    if [[ -f "$f" ]]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

exit 0
```