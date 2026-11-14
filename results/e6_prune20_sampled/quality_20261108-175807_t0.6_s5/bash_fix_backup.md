```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src=$1
dest=$2

if [ ! -d "$src" ]; then
    echo "SRC_DIR is not a directory"
    exit 1
fi

if [ ! -d "$dest" ]; then
    echo "DEST_DIR is not a directory"
    exit 1
fi

txt_files=("$src"/*.txt)
if [ ${#txt_files[@]} -eq 0 ]; then
    echo "No .txt files found in $src"
    exit 0
fi

for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest"/"${name}.bak"
done
```