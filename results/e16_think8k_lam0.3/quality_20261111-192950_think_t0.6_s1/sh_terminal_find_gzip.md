```sh
find "$LOGDIR" -type f -name "*.log" -mtime -2 -size +1M -exec gzip -c {} \; | tee >(gzip -d > {}) &
```