```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src=$1
dest=$2

# Create destination if it doesn't exist
mkdir -p "$dest"

# Check if there are any .txt files in SRC_DIR
shopt -s nullglob
txt_files=("$src"/*.txt)
shopt -u nullglob

# If no files found, exit 0 (handles empty SRC_DIR gracefully)
if [ ${#txt_files[@]} -eq 0 ]; then
    exit 0
fi

for f in "${txt_files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/${name}.bak"
done
```