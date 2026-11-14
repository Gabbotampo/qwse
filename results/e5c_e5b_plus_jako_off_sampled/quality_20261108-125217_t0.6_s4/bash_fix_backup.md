```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

# Check if both directories are provided
if [[ -z "$src" || -z "$dest" ]]; then
    echo "Usage: $0 SRC_DIR DEST_DIR"
    exit 1
fi

# Check if SRC_DIR exists and is a directory
if [[ ! -d "$src" ]]; then
    echo "Source directory '$src' does not exist"
    exit 1
fi

# Check if DEST_DIR exists, create if not
mkdir -p "$dest" || { echo "Failed to create destination directory '$dest'"; exit 1; }

# Find all .txt files in SRC_DIR (non-recursive)
txt_files=("$src"/*.txt)

# If no .txt files, exit with 0
if [[ ${#txt_files[@]} -eq 0 ]]; then
    exit 0
fi

# Copy each .txt file with .bak suffix
for f in "${txt_files[@]}"; do
    if [[ -f "$f" ]]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done
```