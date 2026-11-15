<think>
The user wants me to fix a Bash script that copies .txt files from SRC_DIR to DEST_DIR with a .bak suffix. The issues are:

1. File names with spaces break the script (because `ls` splits on whitespace)
2. When SRC_DIR has no .txt files, it prints errors and exits non-zero (because `ls` with no matches might behave oddly)

Let me analyze the current script:
```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src=$1
dest=$2
for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done
```

Issues:
1. `ls $src/*.txt` - the `*` glob doesn't handle spaces well, and `ls` output is word-split
2. `$src/*.txt` - if there are no .txt files, `ls` might output the literal pattern or behave unexpectedly
3. `for f in $(...)` - this splits on whitespace, causing issues with spaces in filenames
4. The script doesn't handle the case where no files exist gracefully

Solutions:
1. Use `find` instead of `ls`, or use `ls -1` with proper quoting
2. Better: use globbing directly in the for loop with proper quoting: `for f in "$src"/*.txt`
3. Or use `shopt -s nullglob` to handle empty globs gracefully
4. Need to make sure DEST_DIR exists (mkdir -p)
5. Need to properly quote variables throughout

Here's my fixed version:

```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src=$1
dest=$2
mkdir -p "$dest"
shopt -s nullglob
for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/${name}.bak"
done
```

Wait, I should also think about whether `shopt -s nullglob` is the cleanest solution. Actually, there's a simpler approach using glob expansion directly with proper quoting:


```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src=$1
dest=$2
mkdir -p "$dest"
for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/${name}.bak"
done
```

The key is that with proper double-quoting (`"$src"`), the glob expands correctly. If no files exist, Bash will literally output the pattern, which still works. But I need to handle the empty case better - `shopt -s nullglob` makes the glob expand to nothing if no matches, preventing the literal pattern from being passed.

Actually, the cleanest solution uses `shopt -s nullglob` combined with proper variable quoting throughout. This handles spaces in filenames and gracefully manages when there are no .txt files at all.
</think>

```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src=$1
dest=$2
mkdir -p "$dest"
shopt -s nullglob
for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/${name}.bak"
done
```