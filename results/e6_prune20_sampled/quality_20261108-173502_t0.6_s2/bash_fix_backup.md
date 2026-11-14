```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src=$1
dest=$2

if [ ! -d "$src" ]; then
    echo "Error: SRC_DIR '$src' is not a directory"
    exit 1
fi

if [ ! -d "$dest" ]; then
    echo "Error: DEST_DIR '$dest' is not a directory"
    exit 1
fi

txt_files=("$src"/*.txt)
if [ ${#txt_files[@]} -eq 0 ]; then
    echo "Error: No .txt files found in '$src'"
    exit 1
fi

for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done
```