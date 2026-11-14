```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

# Check if SRC_DIR exists and is a directory
if [[ ! -d "$src" ]]; then
    echo "Error: SRC_DIR '$src' is not a valid directory"
    exit 1
fi

# Check if DEST_DIR exists, create it if not
mkdir -p "$dest" || {
    echo "Error: Failed to create DEST_DIR '$dest'"
    exit 1
}

# Find all .txt files in SRC_DIR (not recursive)
txt_files=("$src"/*.txt)

# If no .txt files, exit with 0
if [[ ${#txt_files[@]} -eq 0 ]]; then
    exit 0
fi

# Process each .txt file
for f in "${txt_files[@]}"; do
    if [[ -f "$f" ]]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak" || {
            echo "Error: Failed to copy '$f' to '$dest/$name.bak'"
            exit 1
        }
    fi
done

exit 0
```