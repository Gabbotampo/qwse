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

if [[ "$N" -eq 0 ]]; then
    find "$DIR" -maxdepth 1 -type f -name '*.log' -print0 | xargs -0 -r rm --
    exit 0
fi

find "$DIR" -maxdepth 1 -type f -name '*.log' -printf '%T@ %p\n' | \
    sort -rn | \
    head -n "$N" | \
    cut -d' ' -f2- | \
    xargs -r rm --
```