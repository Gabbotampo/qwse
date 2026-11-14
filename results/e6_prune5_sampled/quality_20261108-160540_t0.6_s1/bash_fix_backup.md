```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

if [[ ! -d "$src" || ! -w "$dest" ]]; then
    echo "Error: SRC_DIR must be a writable directory and DEST_DIR must exist."
    exit 1
fi

for f in "$src"/*.txt; do
    if [[ -f "$f" ]]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

if [[ $(ls -1 "$src"/*.txt 2>/dev/null | wc -l) -eq 0 ]]; then
    exit 0
else
    exit 0
fi
```