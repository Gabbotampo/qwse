```bash
#!/usr/bin/env bash

set -euo pipefail

DIR="${1:?Usage: $0 <DIR> [N]}"
N="${2:-1}"

# If N is 0, delete all *.log files in DIR (non-recursive)
if [[ "$N" -eq 0 ]]; then
    find "$DIR" -maxdepth 1 -name '*.log' -type f -delete
    exit 0
fi

# Get the list of *.log files sorted by modification time (newest first)
# Using find with -maxdepth 1 to avoid recursion
# Sort by modification time using printf and sort
# We use -printf '%T@ %p\n' to get epoch time and path
# Then sort numerically in reverse order (newest first)
# Then take the top N files
# Then delete the rest

# Get all log files
mapfile -t all_logs < <(find "$DIR" -maxdepth 1 -name '*.log' -type f -printf '%T@ %p\n' | sort -rn | cut -d' ' -f2-)

total=${#all_logs[@]}

if [[ "$total" -le "$N" ]]; then
    # No files to delete
    exit 0
fi

# Files to delete are from index N to end
for ((i=N; i<total; i++)); do
    rm -- "${all_logs[$i]}"
done
```