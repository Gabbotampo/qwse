<think>

</think>

```bash
find "$LOGDIR" -type f -name "*.log" -mtime -2 -size +1M -print0 | xargs -0 -I{} sh -c 'gzip -k "$1"' _ {}
```