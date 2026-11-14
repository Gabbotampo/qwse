```sh
find "$LOGDIR" -type f -name '*[0-9].log' -mtime -2 -size +1M -exec gzip -c {} \; > compressed_files.log
```