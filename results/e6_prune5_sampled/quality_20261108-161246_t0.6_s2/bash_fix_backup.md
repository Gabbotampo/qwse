```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

if [[ ! -d "$src" || ! -w "$dest" ]]; then
    echo "Error: SRC_DIR must be a writable directory and DEST_DIR must exist."
    exit 1
fi

mapfile -t files < <(find "$src" -maxdepth 1 -type f -name '*.txt')

for file in "${files[@]}"; do
    base=$(basename "$file")
    cp "$file" "$dest/$base.bak"
done

if [[ ${#files[@]} -eq 0 ]]; then
    echo "No .txt files found in $src."
    exit 0
fi
```