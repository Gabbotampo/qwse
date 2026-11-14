<think>
Okay, let's see. The user's script is supposed to copy .txt files from SRC_DIR to DEST_DIR with a .bak suffix. But it's failing with spaces in filenames and also exits non-zero when there are no .txt files.

First, the problem with spaces. The original script uses command substitution with `ls $src/*.txt`, which splits the filenames on spaces. So if a filename has spaces, the for loop will process each part as separate files, which is wrong.

So, the solution is to use a glob pattern in the for loop properly. In bash, when you use a for loop with a glob, it expands the glob into an array, which handles spaces correctly. So changing `for f in $(ls $src/*.txt)` to `for f in $src/*.txt; do` would fix that.

Next, when there are no .txt files, the script currently prints errors and exits with non-zero. But according to the problem, it should copy nothing and exit 0. So we need to check if any files were found. If not, exit 0.

Also, the original script uses `basename $f`, but if the file is like 'file with space.txt', basename would return 'file with space.txt' correctly. But when using `cp $f $dest/$name.bak`, the destination path might have issues if the name has spaces. However, since the loop is correctly handling the files, the cp command should be okay.

Another thing: the script should handle the case where SRC_DIR has no .txt files. So, after the loop, check if any files were processed. If not, exit 0. How to do that? Maybe use a flag.

So, modify the script:

- Change the for loop to iterate over the glob directly.
- Check if the glob has any files. If not, exit 0.
- Otherwise, process each file.

So, the code would be:

src=$1
dest=$2

for f in "$src"/*.txt; do
    if [[ -f "$f" ]]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

But wait, if there are no .txt files, the for loop doesn't run. So after the loop, we can check if any files were processed. But how?

Maybe use a flag. Initialize a flag as false. Inside the loop, set it to true. After the loop, if the flag is false, exit 0.

So:

src=$1
dest=$2

copied=false
for f in "$src"/*.txt; do
    if [[ -f "$f" ]]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
        copied=true
    fi
done

if [[ $copied == false ]]; then
    exit 0
fi

But wait, the original script exits with non-zero when there are no .txt files. So the fix is to exit 0 in that case.

Also, need to handle the case where the SRC_DIR doesn't exist or isn't a directory. But the problem says to assume SRC_DIR is valid? Or should we check? The original script doesn't handle that, but the problem doesn't mention it, so maybe we don't need to.

So, putting it all together.

Also, in the original script, the for loop is using `ls $src/*.txt`, which can have issues if there are no files. So the loop would run zero times. So, the script would exit 0 if no files, which is correct.

But in the original script, when there are no .txt files, the for loop is empty, and the script exits 0. So the original script would exit 0, but the user says it prints errors and exits with non-zero. So maybe the original script has some error checking.

Wait, the original script's for loop is `for f in $(ls $src/*.txt); do`. If there are no .txt files, `ls $src/*.txt` would return an error (if the directory exists and has no .txt files). So the for loop would run zero times, but the error from ls would be printed. Then the script would exit 0, since the loop didn't run. But the user says that in that case, it prints errors and exits with non-zero. So the original script would have an error message when there are no .txt files, and exit 0.

But the user says that when there are no .txt files, it should exit 0. So the original script is exiting 0, but the user says it prints errors and exits with non-zero. So the original script may have an error when there are no files, and exits with non-zero.

Wait, let's check. If there are no .txt files in SRC_DIR, then `ls $src/*.txt` would list nothing, but if the directory exists, it would return 0. So the for loop would run zero times. The script would exit 0. So the original script would exit 0 when there are no .txt files. But the user says it prints errors and exits with non-zero. So maybe the original script has an error when there are no .txt files.

Wait, maybe in the original script, when there are no .txt files, `ls $src/*.txt` would return an error (if the directory is empty). For example, if SRC_DIR is a directory with no .txt files, then `ls $src/*.txt` would list nothing, but the exit code is 0 (since the pattern is matched, even if there are no files). Wait, no: `ls $src/*.txt` would return a list of files. If there are none, it would return an empty list, and the exit code is 0. So the for loop would run zero times, and the script would exit 0. So the original script would exit 0 when there are no .txt files. But the user says it prints errors and exits with non-zero. So why?

Ah, maybe the original script uses `ls $src/*.txt` and if the pattern is not matched (like SRC_DIR is not a directory, or has no .txt files), then `ls` would return an error. For example, if SRC_DIR is a file, then `ls $src/*.txt` would fail. But the problem says that SRC_DIR is a directory. So maybe the original script is okay.

But the user says that when SRC_DIR has no .txt files, it prints errors and exits with non-zero. So perhaps the original script has an error when there are no .txt files. Let me think.

In the original script, the for loop is `for f in $(ls $src/*.txt); do`. If there are no .txt files, then `ls $src/*.txt` would return nothing. So the for loop would have no iterations. Then the script would exit 0. But the user says that in this case, it prints errors and exits with non-zero. So maybe the original script uses `ls` and if the pattern is not matched, it returns an error. For example, if SRC_DIR is a directory with no .txt files, then `ls $src/*.txt` would return nothing, but the exit code is 0. So the script would exit 0. But the user says it prints errors and exits with non-zero. So perhaps the original script has a check for the existence of files.

Wait, perhaps the original script uses `ls $src/*.txt` and if there are no files, the `ls` command returns an error. Let's check. For example, if the directory is empty, then `ls *.txt` would return no files, but the exit code is 0. So the for loop would run zero times, and the script would exit 0. So the original script would exit 0 when there are no .txt files. But the user says that it prints errors and exits with non-zero in that case. So why?

Ah, maybe the original script uses `ls $src/*.txt` and if the pattern is not matched (like no .txt files), then the `ls` command returns an error. For example, if the directory is empty, `ls *.txt` would return an error. Wait, no. Let's test:

If a directory has no .txt files, then `ls *.txt` would list nothing, and exit code 0. So the original script would not have an error. So the user's original script would exit 0 when there are no .txt files, which is correct. But the user says that when there are no .txt files, the script prints errors and exits with non-zero. So maybe the original script has a check for the existence of files.

Wait, perhaps the original script uses `ls $src/*.txt` and if there are no files, then the `ls` command returns an error. But that's only if the pattern is not matched. For example, if the directory is not empty, but has no .txt files, then `ls *.txt` would return nothing, but exit code 0. So the original script would not have an error. So why does the user say that it prints errors and exits with non-zero?

Maybe the original script uses `ls` and if the pattern is not matched (like no .txt files), then `ls` returns an error. For example, if the directory is empty, `ls *.txt` would return an error. Let's test:

mkdir test
cd test
touch a
ls *.txt
# returns nothing, exit code 0.

So, the original script would not have an error. So the user's problem may be that in the original script, when there are no .txt files, the script exits with 0, but the user wants it to exit 0. So the user's original script is correct in that case. But the user says that it prints errors and exits with non-zero. So perhaps the original script has a check for the existence of files.

Wait, maybe the original script uses `ls $src/*.txt` and if there are no files, the `ls` command returns an error. So, for example, if the directory is empty, then `ls $src/*.txt` would return an error (non-zero exit code). Then, the for loop would run zero times, and the script would exit with the error code from `ls`. So the script would exit with non-zero.

Ah, that's possible. So the original script's for loop is `for f in $(ls $src/*.txt); do`, which would run the `ls` command. If there are no .txt files, then `ls $src/*.txt` would return an error. So the for loop would have no iterations, and the script would exit with the error code from `ls`, which is non-zero. So the original script would print an error and exit with non-zero when there are no .txt files. Which is what the user says.

So to fix that, we need to check if the list of files is non-empty. So, in the modified script, we can check if the list is empty. So, in the new script, we can use:

src=$1
dest=$2

files=($src/*.txt)
if [[ ${#files[@]} -eq 0 ]]; then
    exit 0
fi

for f in "${files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But this would handle the case where there are no .txt files, and exit 0.

Also, the original script uses `ls` which can have issues with spaces. So by using an array, we can handle spaces correctly.

So, putting it all together:

src=$1
dest=$2

files=($src/*.txt)
if [[ ${#files[@]} -eq 0 ]]; then
    exit 0
fi

for f in "${files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But also, need to make sure that the files are actual files (not directories). So, in the loop, check if each f is a file.

So:

src=$1
dest=$2

files=($src/*.txt)
if [[ ${#files[@]} -eq 0 ]]; then
    exit 0
fi

for f in "${files[@]}"; do
    if [[ -f "$f" ]]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

This way, even if the pattern matches directories (unlikely since .txt is a file extension), we check if it's a file.

So, the final script would handle spaces correctly, and exit 0 when there are no .txt files.

So, the original script's problem was using `ls` in the for loop, and not checking for empty list. The fix is to use an array for the files, check if the array is empty, and then process each file.
</think>

```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"
files=("$src"/*.txt)
if [[ ${#files[@]} -eq 0 ]]; then
    exit 0
fi
for f in "${files[@]}"; do
    if [[ -f "$f" ]]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done
```