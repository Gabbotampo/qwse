```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src=$1
dest=$2
shopt -s nullglob
for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/${name}.bak"
done
shopt -u nullglob
```