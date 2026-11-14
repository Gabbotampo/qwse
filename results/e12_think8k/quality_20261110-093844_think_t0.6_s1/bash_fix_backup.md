<think>
Okay, let's see. The user provided a Bash script that's supposed to copy .txt files from SRC_DIR to DEST_DIR with a .bak suffix. But it's failing with spaces in filenames and also exits with an error when there are no .txt files.

First, the problem with spaces. The original script uses 'ls $src/*.txt' which splits the filenames on spaces. So if a file has a space in its name, the for loop will split it into multiple arguments, causing issues. For example, if there's a file named "file with space.txt", the 'ls' command would output that as one entry, but when the for loop iterates, it splits on spaces, leading to incorrect handling.

To fix that, I should use a method that handles filenames with spaces properly. Using a for loop with a glob and the nullglob option would help. Also, using a while read loop with a find command might be better. Alternatively, using a for loop with a glob and handling each file correctly.

Another issue is when there are no .txt files. The original script would run the loop, but if there are no files, the 'ls' would return nothing, so the for loop doesn't run. However, the script then proceeds to the next line, which is the 'done' part. But in that case, the script doesn't check if any files were processed. So if there are no .txt files, it would exit with 0, but the original script may exit with an error.

Wait, looking at the original code: the script does a for loop over the list of .txt files. If there are none, the loop doesn't run. Then, the script ends. But the original script's problem is that when there are no .txt files, it prints errors and exits with non-zero status. So the original code may have an error in that case.

Wait, the original code doesn't have any error checking. So when there are no .txt files, the for loop doesn't run. The script just exits normally. But the original script's problem is that when there are no .txt files, it prints errors and exits with non-zero status. So the original code must be doing something that causes an error when there are no .txt files.

Looking at the original code:

for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

If there are no .txt files, then 'ls $src/*.txt' would return nothing, so the for loop doesn't run. Then, the script ends. But the original script fails with errors and exits non-zero. So maybe the original code had a check after the loop that exits with error if no files were processed.

Wait, the original script's problem is that when SRC_DIR has no .txt files, it prints errors and exits with non-zero status. So the original code must have some error checking that triggers when no files are found.

But in the code given, the loop is over the list of .txt files. If there are none, the loop doesn't run. Then, the script proceeds to the end. So the original code may have an error in that case.

Wait, perhaps the original code uses 'ls' and if there are no files, it returns an error code. For example, if the 'ls' command returns nothing, then the for loop is empty. But the script may not check for that. So in that case, the script would exit with 0. But according to the problem, when there are no ..txt files, it should exit with 0, not an error. Wait, the problem says: "when SRC_DIR has no .txt files it prints errors and exits with a non-zero status (it should copy nothing and exit 0)".

So the original script is printing errors and exiting with non-zero when there are no .txt files. So the original code must have some error checking that triggers when no files are found.

Looking at the original code again: the code uses 'ls $src/*.txt' in the for loop. If there are no .txt files, then 'ls' would return an error (if the pattern doesn't match any files). For example, if SRC_DIR is a directory with no .txt files, then 'ls $src/*.txt' would return nothing, and the for loop would not run. However, the 'ls' command would return an exit code of 1 if no files match. So the for loop would not run, and the script would exit with code 1, which is the error.

So the original code fails when there are no .txt files because 'ls' returns an error code, and the script exits with non-zero. But according to the problem, it should exit with 0 when there are no .txt files.

So the problem is that the original script checks for the existence of .txt files via 'ls', and if none are found, it exits with error. But the script should copy nothing and exit 0.

Therefore, the fix is to check if there are any .txt files, and if not, exit 0. Also, handle filenames with spaces properly.

So, to fix the space issue, we can use a glob with nullglob set, and iterate over each file. Also, check if there are any files to process. If none, exit 0.

So, the steps:

1. Use a glob that handles spaces, like using a for loop with a glob and nullglob.

2. Check if there are any files. If none, exit 0.

3. For each file, copy it with .bak suffix.

So, the script can be rewritten as:

- Set nullglob so that if no files match, the glob expands to nothing, not an error.

- Use a for loop over the files.

- Check if the list is empty. If so, exit 0.

But how to check if there are any files?

In Bash, if the glob is expanded to nothing (with nullglob set), then the for loop will not run. So we can check if the list of files is empty.

So, in the script:

src=$1
dest=$2

shopt -s nullglob
files=($src/*.txt)
if [ ${#files[@]} -eq 0 ]; then
    exit 0
fi

for f in "${files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But also, need to handle the case where the directory doesn't exist. But the original script may not have that check. However, the problem says that the script should copy nothing and exit 0 when there are no .txt files. So the above approach would handle that.

But also, when using nullglob, if the pattern matches nothing, the array is empty. So the check if [ ${#files[@]} -eq 0 ] would be true, and exit 0.

Also, using double quotes around variables to handle spaces in filenames.

So, the original code's for loop uses 'ls' which splits on spaces. So using a glob in an array is better.

Another way is to use find command.

So, the script could be written as:

src=$1
dest=$2

if [ ! -d "$src" ]; then
    echo "Source directory not found"
    exit 1
fi

if [ ! -d "$dest" ]; then
    echo "Destination directory not found"
    exit 1
fi

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

But this would still have the problem of splitting on spaces when using 'ls' in the for loop. Wait, no, the for loop is over the glob, which in Bash will expand to all matching files, and the for loop will iterate over each file as a separate element, even if they have spaces in their names. So using a for loop with a glob is better.

But the original code uses 'ls $src/*.txt' which would split the output of ls into words. So if a file has a space in its name, the for loop would split it into multiple arguments, leading to incorrect processing.

So, using the glob in the for loop is better.

So, the correct approach is to use a for loop with the glob, and handle each file properly.

So, the script should:

- Use nullglob to handle cases where no files match.

- Check if the list of files is empty, then exit 0.

- For each file, copy it with .bak suffix.

So, putting it all together:

#!/bin/bash
src="$1"
dest="$2"

shopt -s nullglob
files=("$src"/*.txt)
if [ ${#files[@]} -eq 0 ]; then
    exit 0
fi

for f in "${files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But also, need to make sure that the destination directory exists. The original script may not check that. However, the problem says that the script should copy nothing and exit 0 when there are no .txt files. So if the destination directory doesn't exist, the script would fail with an error, but the problem may not require handling that. However, the original script may not have that check.

But the original script may not have that check, so the problem may not require it. The original script may assume that the directories exist.

So, the main fixes are handling spaces in filenames and exiting 0 when no .txt files.

So, the original code uses 'ls $src/*.txt' which splits the filenames. Using a glob in an array is better.

Thus, the corrected script would use a for loop over the glob, handle spaces with quotes, and check if there are any files.

So, the final script would be:

#!/bin/bash
src="$1"
dest="$2"

shopt -s nullglob
files=("$src"/*.txt)
if [ ${#files[@]} -eq 0 ]; then
    exit 0
fi

for f in "${files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But also, need to ensure that the destination directory exists. If not, the cp command will fail. However, the problem may not require that check. The original script may not check for that either.

But the original script may have errors when there are no .txt files. So the check for files[@] being empty is important.

Another thing: the original code uses 'ls $src/*.txt' which, if the pattern matches nothing, returns an error code. But with nullglob, the glob expands to nothing, and the for loop doesn't run. So the check [ ${#files[@]} -eq 0 ] would be true, and exit 0.

So this script should handle the cases correctly.

So the final code is:

#!/bin/bash
src="$1"
dest="$2"

shopt -s nullglob
files=("$src"/*.txt)
if [ ${#files[@]} -eq 0 ]; then
    exit 0
fi

for f in "${files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But also, need to make sure that the destination directory exists. However, the original script may not check that. If the destination directory doesn't exist, the cp command will fail, and the script will exit with non-zero. But the problem may not require handling that case.

So, the main fixes are handling spaces and exiting 0 when no files are found.

Another point: the original code may have used 'ls $src/*.txt' which can have issues with spaces. Using the glob in the array avoids that.

Thus, the corrected script should use the glob in the array, handle spaces with quotes, and check for empty files array.
</think>

```bash
#!/bin/bash
src="$1"
dest="$2"

shopt -s nullglob
files=("$src"/*.txt)
if [ ${#files[@]} -eq 0 ]; then
    exit 0
fi

for f in "${files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done
```