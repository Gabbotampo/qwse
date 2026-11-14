```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

if [ ! -d "$src" ]; then
    echo "Error: SRC_DIR '$src' is not a directory"
    exit 1
fi

if [ ! -d "$dest" ]; then
    echo "Error: DEST_DIR '$dest' is not a directory"
    exit 1
fi

# Find all .txt files in SRC_DIR (not recursive)
txt_files=("$src"/*.txt)

if [ ${#txt_files[@]} -eq 0 ]; then
    echo "No .txt files found in '$src'"
    exit 0
fi

for f in "${txt_files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done
```