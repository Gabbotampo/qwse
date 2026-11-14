<think>
Okay, let's see. The user provided a Bash script that's supposed to copy .txt files from SRC_DIR to DEST_DIR with a .bak suffix. But it's failing with spaces in filenames and also exits with an error when there are no .txt files.

First, I need to figure out why the original script fails. The original uses `ls $src/*.txt` which splits the filenames using word splitting. If a filename has spaces, that would cause issues because the for loop would treat each part as a separate element. So, instead, I should use a glob pattern with parentheses to handle spaces properly.

Also, the original script uses `$(ls ...)` which might not handle spaces correctly. Using a for loop with a glob like `for f in $src/*.txt; do` would be better, but even that can split on spaces. Wait, no, if you use `for f in $src/*.txt; do`, then the expansion of $src/*.txt would be split into words, so filenames with spaces would be split. So that's the problem.

So, the correct approach is to use a glob with parentheses to prevent word splitting. Like `for f in "$src"/*.txt; do` but then we need to make sure that the glob is properly quoted. Also, using `shopt -s nullglob` to handle the case when there are no .txt files. Because if there are no .txt files, $src/*.txt would expand to nothing, and the for loop wouldn't run. But the original script would then print errors because the `ls` command would fail, and then exit with non-zero status. But the problem says that when there are no .txt files, it should copy nothing and exit 0.

So, the original script's `ls $src/*.txt` would fail if there are no .txt files, leading to an error. So, to avoid that, we should use the nullglob option. Also, using `shopt -s nullglob` before the loop so that if there are no files, the glob expands to nothing, and the loop doesn't run, which is correct.

Another thing: the original script uses `basename $f` which might not be necessary. Because the filename is already in $f, but when you do `cp $f $dest/$name.bak`, if $f is something like "file with spaces.txt", then basename would get "file with spaces.txt", and then adding .bak would be correct. But using `basename` might not be needed if we can just take the filename from the path.

Wait, in the original script, the for loop is `for f in $(ls $src/*.txt); do`, which splits the output of ls into separate words. So if there are multiple files, each is a separate element. But if a filename has spaces, then the for loop would get each part as a separate argument, which is wrong. So, using `for f in "$src"/*.txt; do` would be better, but then we need to handle the case where there are no files.

So, the steps to fix:

1. Use `shopt -s nullglob` to handle empty globs.
2. Use a for loop over the glob with proper quoting to handle spaces.
3. Check if there are any files, but if not, exit 0.
4. Also, handle the case where the destination directory might not exist? The original script doesn't check that, but the problem doesn't mention it, so maybe it's assumed that DEST_DIR exists.

So, the revised script would:

- Set options to handle nullglob.
- Loop over each .txt file in SRC_DIR.
- For each file, copy it to DEST_DIR with .bak suffix.
- If no .txt files, exit 0.

Also, the original script uses `ls` which can have issues, but with nullglob, the glob expansion would handle it.

Let me write the script:

#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src=$1
dest=$2

shopt -s nullglob

for f in "$src"/*.txt; do
    if [[ -f "$f" ]]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

But wait, with nullglob, if there are no .txt files, the for loop doesn't run. So, the script would exit 0, which is correct. But the original script would print errors when there are no .txt files. So, the original script's error was because `ls $src/*.txt` would return an error if there are no files. But with nullglob, the glob expands to nothing, and the for loop doesn't run. So, the script would not print any errors, and exit 0, which is correct.

But the original script's code was:

for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

If there are no .txt files, then `ls $src/*.txt` would output nothing, so the for loop would not run. But in that case, the script would exit 0, which is correct. However, the original script might have an error when there are no .txt files because `ls` would return an empty list, but the for loop would not run. Wait, no, the original script would run the for loop with no files, so the code would not do anything. But why does the original script print errors and exit with non-zero status?

Wait, the original script's code is:

for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

If there are no .txt files, then `ls $src/*.txt` would output nothing. So the for loop would run zero times. But then, the script would exit 0, which is correct. But the problem says that when there are no .txt files, it prints errors and exits with non-zero status. So maybe the original script had an error in another part?

Wait, the problem says "when SRC_DIR has no .txt files it prints errors and exits with a non-zero status (it should copy nothing and exit 0)". So the original script was printing errors and exiting with non-zero when there are no .txt files. How?

Ah, perhaps the original script was using `ls` and if there are no files, `ls` would output nothing, but the for loop would run zero times. But then, the script would exit 0. But the problem says that the original script does print errors and exits with non-zero. So maybe the original script had some other code that caused that.

Wait, maybe the original script had an error when there are no .txt files because the `ls` command would return an error if the pattern doesn't match. Wait, no. `ls` with a pattern that matches nothing would just output nothing, not an error. For example, `ls *.txt` when there are no .txt files would output nothing, and the for loop would run zero times. So the original script would exit 0, but the problem says that it prints errors and exits with non-zero. So why?

Ah, maybe the original script used `ls` and then the for loop, but if there are no files, the `ls` command would return 0 (success), but the script didn't check for that. So maybe the original script had an error in the `cp` command? For example, if there are no files, the for loop doesn't run, so no errors. So why does the problem say that it prints errors and exits with non-zero when there are no .txt files?

Wait, perhaps the original script had a different approach. Let me re-examine the original code.

Original code:

for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

If there are no .txt files, then `ls $src/*.txt` would output nothing. So the for loop would run zero times. But then, the script would exit 0. So why does the problem say that it prints errors and exits with non-zero?

Ah, perhaps the original script didn't handle the case where the destination directory doesn't exist. But the problem doesn't mention that. Or maybe the original script used `ls` and then tried to process each file, but if there are no files, the `ls` command returns 0, and the for loop runs zero times. So the script would exit 0. But the problem says that when there are no .txt files, it prints errors and exits with non-zero. So maybe the original script had a different approach.

Wait, perhaps the original script used `ls` and if there are no files, `ls` would return an error. Wait, no. `ls` returns 0 if it finds files, and 1 if there's an error. For example, if the directory doesn't exist, it would return 1. But if the pattern matches nothing, it returns 0. So in that case, the for loop would run zero times, and the script would exit 0. But the problem says that when there are no .txt files, it prints errors and exits with non-zero. So maybe the original script was using `ls` and then checking if there are any files, but the code wasn't structured that way.

Alternatively, perhaps the original script used `ls` and then the for loop, but if there are no files, the `ls` command would output nothing, and the for loop would run zero times. So the script would exit 0, which is correct. But the problem says that the original script prints errors and exits with non-zero when there are no .txt files. So maybe the original script had a different error.

Wait, maybe the original script didn't use `nullglob`, and if there are no .txt files, the glob `src/*.txt` would expand to the literal string "src/*.txt", so the for loop would run once, with f being "src/*.txt", and then trying to copy that file. Which would fail, causing an error, and the script would exit with non-zero. That would explain the problem.

Ah! That's the key. If the original script didn't set `nullglob`, then when there are no .txt files, the glob `src/*.txt` would expand to the literal string "src/*.txt", so the for loop would run once, with f being "src/*.txt". Then, in the loop, it tries to do `basename $f` which would be "src/*.txt", and then `cp src/*.txt dest/...`, which would copy the file named "src/*.txt" (if it exists) or not. But if there are no .txt files, the file "src/*.txt" doesn't exist, so the cp would fail, leading to an error, and the script would exit with non-zero status. That's why the original script fails when there are no .txt files.

So to fix that, we need to set `shopt -s nullglob` so that when there are no .txt files, the glob expands to nothing, and the for loop doesn't run. That way, no errors are generated, and the script exits 0.

Also, the original script uses `ls` to list the files, which can cause issues with spaces. So the for loop should be over the glob directly, not via ls.

So the correct approach is:

- Enable nullglob.
- Loop over the files directly with the glob.
- Use proper quoting to handle spaces.

Another thing: the original script uses `basename $f`, but if the file is in a subdirectory, that's okay, but since the loop is over files in src, the basename would be the file name without the src directory. But when we do `cp $f $dest/$name.bak`, the $f is the full path. So, for example, if src is /path/to/src, and the file is /path/to/src/file.txt, then basename would be file.txt, and the destination would be /path/to/dest/file.txt.bak. That's correct.

So the revised script would be:

#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src=$1
dest=$2

shopt -s nullglob

for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But wait, what if the destination directory doesn't exist? The original script doesn't check for that. But the problem doesn't mention that as an error, so perhaps it's assumed that DEST_DIR exists. So we don't need to handle that.

Also, the original script uses `$(ls ...)` which can split on spaces, but the revised script uses a for loop over the glob, which is better.

Another thing: the original script's for loop is `for f in $(ls $src/*.txt); do`, which splits the output of ls into words. So if a file has spaces, it would be split into multiple arguments. But with the revised script, using `for f in "$src"/*.txt; do`, the glob is expanded to the list of files, and each file is a single argument, so spaces are handled correctly.

So the main fixes are:

1. Enable nullglob to handle empty globs.
2. Use a for loop over the glob directly, with proper quoting.
3. Use basename with quotes to handle spaces in filenames.

So the final script should look like this.
</think>

```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src=$1
dest=$2

shopt -s nullglob

for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done
```