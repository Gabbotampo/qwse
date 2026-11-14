```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

# Check if SRC_DIR exists and is a directory
if [ ! -d "$src" ]; then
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

# Check if there are any .txt files
if [ ${#txt_files[@]} -eq 0 ]; then
    echo "No .txt files found in '$src'"
    exit 0
fi

# Copy each .txt file with .bak suffix
for f in "${txt_files[@]}"; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done
```