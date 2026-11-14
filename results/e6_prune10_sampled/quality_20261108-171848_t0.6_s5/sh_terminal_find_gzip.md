```bash
find "$LOGDIR" -type f -name '*[!.]log' -mtime -2 -size +1M -print0 | while IFS= read -r -d $'\0' file; do gzip "$file"; done
```