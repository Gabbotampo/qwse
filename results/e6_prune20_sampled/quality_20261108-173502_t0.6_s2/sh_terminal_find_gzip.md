```sh
find "$LOGDIR" -type f -name '*[!.].log' -mtime -2 -size +1M -exec bash -c 'gzip "$1"' _ {} \;
```