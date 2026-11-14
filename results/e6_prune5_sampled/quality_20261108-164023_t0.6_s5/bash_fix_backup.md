```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

if [[ ! -d "$src" || ! -d "$dest" ]]; then
    echo "Error: Both SRC_DIR and DEST_DIR must be valid directories."
    exit 1
fi

# Use a glob and array to handle filenames with spaces correctly
mapfile -t txt_files < <(find "$src" -maxdepth 1 -type f -name "*.txt")

if [[ ${#txt_files[@]} -eq 0 ]]; then
    echo "No .txt files found in $src."
    exit 0
fi

for f in "${txt_files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done
```