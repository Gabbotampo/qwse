```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

if [[ ! -d "$src" || ! -w "$dest" ]]; then
    echo "Error: Source directory does not exist or is not writable."
    exit 1
fi

# Use globbing to handle spaces in filenames
mapfile -t files < <(find "$src" -maxdepth 1 -type f -name '*.txt')

for f in "${files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

exit 0
```