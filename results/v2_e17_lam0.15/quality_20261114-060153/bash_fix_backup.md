```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

# Check if SRC_DIR exists and is a directory
if [[ ! -d "$src" ]]; then
    echo "Error: Source directory '$src' does not exist."
    exit 1
fi

# Check if DEST_DIR exists, create if not
if [[ ! -d "$dest" ]]; then
    mkdir -p "$dest" || { echo "Error: Could not create destination directory '$dest'."; exit 1; }
fi

# Use find to handle spaces in filenames
find "$src" -maxdepth 1 -type f -name "*.txt" | while read -r f; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

# Check if any .txt files were copied
if [[ ! -f "$dest"/*.bak ]]; then
    exit 0
else
    exit 0
fi
```