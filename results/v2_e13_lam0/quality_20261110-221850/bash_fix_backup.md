```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

# Check if SRC_DIR exists and is a directory
if [ ! -d "$src" ]; then
    echo "Error: Source directory '$src' does not exist."
    exit 1
fi

# Check if DEST_DIR exists, create it if not
if [ ! -d "$dest" ]; then
    mkdir -p "$dest" || { echo "Error: Could not create destination directory '$dest'."; exit 1; }
fi

# Find all .txt files in SRC_DIR (not recursive)
txt_files=("$src"/*.txt)

# If no .txt files, exit with 0
if [ ${#txt_files[@]} -eq 0 ]; then
    exit 0
fi

# Copy each .txt file with .bak suffix
for f in "${txt_files[@]}"; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    else
        echo "Error: '$f' is not a regular file."
        exit 1
    fi
done

exit 0
```