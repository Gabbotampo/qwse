```bash
find "$LOGDIR" -type f -name "*.log" -mtime -2 -size +1M -print0 | xargs -0 -I{} sh -c 'gzip -k "$1"; mv "$1" "${1%.log}.gz"' _ {}
```