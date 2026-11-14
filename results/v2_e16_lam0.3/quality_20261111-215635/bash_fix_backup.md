```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"
if [[ ! -d "$src" ]]; then
    echo "Error: Source directory '$src' does not exist." >&2
    exit 1
fi
if [[ ! -d "$dest" ]]; then
    echo "Error: Destination directory '$dest' does not exist." >&2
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