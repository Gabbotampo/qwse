```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"
if [[ ! -d "$src" ]]; then
    echo "Error: SRC_DIR does not exist"
    exit 1
fi
if [[ ! -d "$dest" ]]; then
    echo "Error: DEST_DIR does not exist"
    exit 1
fi
txt_files=("$src"/*.txt)
if [[ ${#txt_files[@]} -eq 0 ]]; then
    exit 0
fi
for f in "${txt_files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done
```