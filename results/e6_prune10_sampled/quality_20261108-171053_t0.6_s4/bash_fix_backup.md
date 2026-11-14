```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

# Check if SRC_DIR exists and is a directory
if [[ ! -d "$src" ]]; then
    echo "Error: SRC_DIR '$src' is not a valid directory."
    exit 1
fi

# Check if DEST_DIR exists, create it if not
if [[ ! -d "$dest" ]]; then
    mkdir -p "$dest" || { echo "Error: Could not create DEST_DIR '$dest'."; exit 1; }
fi

# Find all .txt files in SRC_DIR (not recursive)
txt_files=("$src"/*.txt)

# If no .txt files found, print error and exit with status 0
if [[ ${#txt_files[@]} -eq 0 ]]; then
    echo "Warning: No .txt files found in '$src'."
    exit 0
fi

# Loop through each .txt file safely using array expansion
for f in "${txt_files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak" || { echo "Error: Failed to copy '$f'."; exit 1; }
done
```