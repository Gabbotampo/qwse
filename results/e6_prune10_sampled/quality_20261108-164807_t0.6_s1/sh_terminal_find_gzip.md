```bash
find "$LOGDIR" -type f -name '*[0-9][0-9][0-9][0-9].log' -mtime -2 -size +1M -exec gzip {} \;
```