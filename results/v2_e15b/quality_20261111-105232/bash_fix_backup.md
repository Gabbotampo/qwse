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

# Check if there are any .txt files
if [[ ${#txt_files[@]} -eq 0 ]]; then
    echo "No .txt files found in '$src'"
    exit 0
fi

# Loop over each .txt file safely using array
for f in "${txt_files[@]}"; do
    # Extract the base name without path
    name=$(basename "$f")
    # Copy file with .bak suffix
    cp "$f" "$dest/$name.bak"
done
```