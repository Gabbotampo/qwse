```bash
#!/usr/bin/env bash

set -euo pipefail

DIR="${1:?Usage: $0 DIR [N]}"
N="${2:-1}"

# If N is 0, delete all *.log files in DIR (not recursive)
if [[ "$N" -eq 0 ]]; then
    find "$DIR" -maxdepth 1 -name '*.log' -type f -delete
    exit 0
fi

# Get list of *.log files sorted by modification time, newest first
# Use null-delimited output to handle spaces in names
# Then keep the first N, delete the rest

# Get all *.log files in DIR (non-recursive)
# Sort by modification time (newest first) using ls with -t
# Use null delimiter for safety with spaces

# Read all log file paths into an array, sorted newest first
mapfile -d '' sorted_logs < <(
    find "$DIR" -maxdepth 1 -name '*.log' -type f -printf '%T@\t%p\0' |
    sort -z -t $'\t' -k1,1 -rn |
    cut -z -f2-
)

# If there are fewer or equal to N files, do nothing
if [[ ${#sorted_logs[@]} -le $N ]]; then
    exit 0
fi

# Delete files from index N onwards
for (( i=N; i<${#sorted_logs[@]}; i++ )); do
    rm -f "${sorted_logs[i]}"
done
```