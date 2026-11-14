```bash
find "$LOGDIR" -type f -name '*\.log' -mtime -2 -size +1M | while read -r file; do gzip "$file"; done
```