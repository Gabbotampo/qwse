```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

# Check if SRC_DIR exists and is a directory
if [ ! -d "$src" ]; then
    echo "Error: SRC_DIR '$src' is not a valid directory."
    exit 1
fi

# Check if DEST_DIR exists, create it if not
if [ ! -d "$dest" ]; then
    mkdir -p "$dest" || {
        echo "Error: Could not create DEST_DIR '$dest'."
        exit 1
    }
fi

# Find all .txt files in SRC_DIR (non-recursive)
txt_files=("$src"/*.txt)

# If no .txt files, exit with 0
if [ ${#txt_files[@]} -eq 0 ]; then
    exit 0
fi

# Loop over each .txt file
for f in "${txt_files[@]}"; do
    # Extract the base name without directory
    name=$(basename "$f")
    # Copy file to DEST_DIR with .bak suffix
    cp "$f" "$dest/$name.bak" || {
        echo "Error: Failed to copy '$f' to '$dest/$name.bak'."
        exit 1
    }
done

exit 0
```