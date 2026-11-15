FILE: bin/report.sh
```bash
#!/usr/bin/env bash
set -eu
here=$(cd "$(dirname "$0")" && pwd)
source "$here/../lib/fs.sh"
dir=${1:-.}
echo "logs: $(count_files "$dir" '*.log')"
echo "txt: $(count_files "$dir" '*.txt')"
```

FILE: lib/fs.sh
```bash
# count_files DIR PATTERN -> prints the number of regular files under DIR matching the glob PATTERN
count_files() {
    find "$1" -type f -name "$2" | wc -l
}
```