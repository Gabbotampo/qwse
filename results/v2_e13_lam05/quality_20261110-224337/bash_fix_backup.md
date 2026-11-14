```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src=$1
dest=$2

# Check if source directory exists
if [ ! -d "$src" ]; then
    echo "Error: Source directory '$src' does not exist"
    exit 1
fi

# Check if destination directory exists, create if not
if [ ! -d "$dest" ]; then
    mkdir -p "$dest" || {
        echo "Error: Failed to create destination directory '$dest'"
        exit 1
    }
fi

# Find all .txt files in src directory (non-recursive)
txt_files=("$src"/*.txt)

# Check if any .txt files were found
if [ ${#txt_files[@]} -eq 0 ]; then
    echo "No .txt files found in '$src'"
    exit 0
fi

# Process each .txt file
for f in "${txt_files[@]}"; do
    # Handle spaces in filenames safely
    name=$(basename "$f")
    cp "$f" "$dest/${name}.bak" || {
        echo "Error: Failed to copy '$f' to '$dest/${name}.bak'"
        exit 1
    }
done

echo "Successfully copied all .txt files to '$dest'"
exit 0
```