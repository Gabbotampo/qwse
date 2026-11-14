```bash
find "$LOGDIR" -type f -name '*\.log' -mtime -2 -size +1M -exec bash -c 'gzip "{}" && echo "{}.gz" && echo "{}"' \;
```