```bash
#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 2 ]]; then
    echo "Usage: $0 <DIR> <N>" >&2
    exit 1
fi

DIR="$1"
N="$2"

if [[ ! -d "$DIR" ]]; then
    echo "Error: '$DIR' is not a directory" >&2
    exit 1
fi

# Handle N=0 separately to avoid empty array issues
if [[ "$N" -eq 0 ]]; then
    find "$DIR" -maxdepth 1 -name '*.log' -print0 | xargs -0 -r rm --
    exit 0
fi

# Create a temp file to hold the sorted list of files
tmpfile=$(mktemp)
trap 'rm -f "$tmpfile"' EXIT

# Find files, sort by modification time (newest first), and get the first N
find "$DIR" -maxdepth 1 -name '*.log' -printf '%T@ %p\n' | \
    sort -rn | \
    head -n "$N" | \
    cut -d' ' -f2- > "$tmpfile"

# Delete the files listed in the temp file
xargs -r rm -- < "$tmpfile"
```