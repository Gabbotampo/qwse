```bash
find "$LOGDIR" -type f -name "*.log" -mtime -2 -size +1M -exec gzip -c {} \; > compressed_files.txt 2>/dev/null
```