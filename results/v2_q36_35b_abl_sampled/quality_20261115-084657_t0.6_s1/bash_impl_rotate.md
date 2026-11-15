```bash
#!/usr/bin/env bash

set -euo pipefail

DIR="${1:?Usage: $0 <DIR> [N]}"
N="${2:-1}"

# If N is 0, delete all *.log files in DIR (not recursive)
if [[ "$N" -eq 0 ]]; then
    find "$DIR" -maxdepth 1 -name '*.log' -type f -delete
    exit 0
fi

# Get the N most recently modified *.log files
# Using find to get files, sort by modification time (newest first), take top N
# Then delete the rest

# Create a temporary file to hold the list of files to keep
TMPFILE=$(mktemp)
trap 'rm -f "$TMPFILE"' EXIT

# Find all *.log files in DIR (not recursive), get their modification time and name
# Sort by modification time descending, take the top N, and store their basenames
find "$DIR" -maxdepth 1 -name '*.log' -type f -printf '%T@\t%p\n' | \
    sort -t$'\t' -k1,1 -rn | \
    head -n "$N" | \
    cut -f2 > "$TMPFILE"

# Now delete all *.log files in DIR that are NOT in the keep list
# We need to handle filenames with spaces, so we read line by line
# First, create a list of all *.log files
while IFS= read -r -d '' logfile; do
    # Check if this logfile is in the keep list
    if ! grep -qxF "$logfile" "$TMPFILE"; then
        rm -f "$logfile"
    fi
done < <(find "$DIR" -maxdepth 1 -name '*.log' -type f -print0)
```