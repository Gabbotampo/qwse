FILE: lib/fs.sh
```bash
# count_files DIR PATTERN -> prints the number of regular files under DIR matching the glob PATTERN
count_files() {
    find "$1" -type f -name "$2" | wc -l
}
```