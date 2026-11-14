<think>
Okay, let's see. The user provided a Bash script that's supposed to copy .txt files from SRC_DIR to DEST_DIR with a .bak suffix. But it's failing with spaces in filenames and also exits with non-zero status when there are no .txt files.

First, I need to figure out why the original script is failing. Let's look at the loop: for f in $(ls $src/*.txt); do ... done. Using ls here can cause problems if filenames have spaces because it splits them into separate words. For example, if there's a file named "file with space.txt", ls would output two files, "file" and "with space.txt", which would be treated as separate entries in the loop. That's definitely a problem.

Also, the original script uses basename on the filename. But if the file is in a directory with spaces, basename might not handle it correctly. Wait, no, basename is supposed to take the filename part, but if the path has spaces, maybe the problem is in how the loop is structured.

Another issue is when there are no .txt files. The script would run the loop, but if there are no matches, the loop doesn't run. Then, it would exit with 0. But the user says it should print errors and exit with non-zero status when there are no .txt files. Wait, the original script doesn't do that. So the user wants it to exit with non-zero if there are no .txt files, but the current script would exit with 0. So that's another problem.

So, the script needs to check if there are any .txt files in SRC_DIR. If not, print an error and exit with non-zero. Also, handle filenames with spaces correctly.

How to handle filenames with spaces? Using a for loop with a glob pattern is better. Instead of using ls and splitting on whitespace, we can use a glob in the for loop. Like for f in "$src"/*.txt; do ... done. That way, filenames with spaces are handled properly.

Also, the original script uses ls $src/*.txt, which can generate a list of files. But using a glob in the for loop is more reliable.

So, modifying the loop to for f in "$src"/*.txt; do ... done. Then, check if any files are found. If not, print an error and exit.

But how to check if there are any .txt files? We can use a glob and check if it's empty. For example, if [ -z "$src/*.txt" ]; then ... fi. Wait, but that's not correct because the glob expansion might not be empty. So perhaps using a glob and checking if the number of matches is zero.

Another approach is to use a glob and check if it's empty. For example:

if ! files=("$src"/*.txt); then
    echo "No .txt files found in $src"
    exit 1
fi

Wait, but in Bash, when you assign to an array, like files=("$src"/*.txt), then if there are no matches, the array is empty. So we can check if the array is empty.

Alternatively, we can check if the glob expansion is empty. For example:

if [ ! -e "$src"/*.txt ]; then
    echo "No .txt files found in $src"
    exit 1
fi

Wait, but that's not exactly correct. The -e test checks if the path exists, but if the glob expands to multiple files, it's not correct. Maybe better to check if the array is empty.

So, the script should first check if there are any .txt files in SRC_DIR. If not, print an error and exit with non-zero. Otherwise, proceed.

Also, the original script uses basename $f, which might not be necessary. Because the filename is already in $f. For example, if $f is "/path/to/file with space.txt", then basename would be "file with space.txt". But when copying, we can use $f as the source and $dest/$name.bak as the destination.

So, the script should:

1. Check if there are any .txt files in SRC_DIR. If not, exit with error.
2. Loop over each .txt file in SRC_DIR, handling filenames with spaces.
3. Copy each file to DEST_DIR with .bak suffix.

Let me adjust the script accordingly.

First, check for .txt files. So:

src=$1
dest=$2

if [ ! -d "$src" ]; then
    echo "SRC_DIR $src is not a directory"
    exit 1
fi

if [ ! -d "$dest" ]; then
    echo "DEST_DIR $dest is not a directory"
    exit 1
fi

files=("$src"/*.txt)
if [ ${#files[@]} -eq 0 ]; then
    echo "No .txt files found in $src"
    exit 1
fi

Then, loop over each file in files. So:

for f in "${files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

Wait, but in the loop, using for f in "$src"/*.txt; do ... done would handle the filenames with spaces correctly. So perhaps the check for empty can be done by checking if the glob expansion is empty.

Alternatively, the code can be written as:

src=$1
dest=$2

if [ ! -d "$src" ]; then
    echo "SRC_DIR $src is not a directory"
    exit 1
fi

if [ ! -d "$dest" ]; then
    echo "DEST_DIR $dest is not a directory"
    exit 1
fi

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

But the original script didn't check for the existence of the files. However, in the loop, the glob would match only existing files. So maybe the check is redundant. But in case of a glob that includes directories, perhaps. But the original script uses $src/*.txt, which would include files and directories ending with .txt. So maybe we should check if each item is a regular file.

But the user's original script didn't do that. However, the problem is that when there are no .txt files, the loop doesn't run, and the script exits with 0. But the user wants it to print an error and exit with non-zero status in that case.

So, how to check if there are any .txt files in SRC_DIR. One way is to check if the glob expansion has at least one element.

So:

src=$1
dest=$2

if [ ! -d "$src" ]; then
    echo "SRC_DIR $src is not a directory"
    exit 1
fi

if [ ! -d "$dest" ]; then
    echo "DEST_DIR $dest is not a directory"
    exit 1
fi

files=("$src"/*.txt)
if [ ${#files[@]} -eq 0 ]; then
    echo "No .txt files found in $src"
    exit 1
fi

for f in "${files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But in this case, the loop is over the files array. However, the original script uses ls $src/*.txt, which can have issues with filenames with spaces. Using the array approach with double quotes is better.

Another thing: the original script didn't check if the destination directory exists. So we should add that check.

Putting it all together, the script should:

- Check if SRC_DIR and DEST_DIR are directories.
- Check if there are any .txt files in SRC_DIR.
- Loop over each .txt file, handling spaces.
- Copy each to DEST_DIR with .bak suffix.

So the corrected script would be:

#!/bin/bash
# Usage: backup.sh SRC_DIR DEST_DIR
src=$1
dest=$2

if [ ! -d "$src" ]; then
    echo "SRC_DIR $src is not a directory"
    exit 1
fi

if [ ! -d "$dest" ]; then
    echo "DEST_DIR $dest is not a directory"
    exit 1
fi

files=("$src"/*.txt)
if [ ${#files[@]} -eq 0 ]; then
    echo "No .txt files found in $src"
    exit 1
fi

for f in "${files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

Wait, but in the loop, the variable 'f' is each file in the array. So the loop is over each file. But the original script uses ls $src/*.txt, which would split the list into words, which could cause problems with spaces. Using the array approach with double quotes handles spaces properly.

Another thing: the original script doesn't check if the files are actually files. But the glob "$src"/*.txt would include directories ending with .txt. So maybe we should check if each item is a regular file. However, the user's original script didn't do that, so perhaps it's acceptable for this script to copy directories ending with .txt as well. But the problem statement says to copy .txt files, so maybe we should check for regular files.

But the user's original script didn't do that. Let's see. The user's original script uses for f in $(ls $src/*.txt); do ... done. So if there are directories named like "file.txt", they would be included. But the user's script may not be handling that. However, the user's problem is about spaces in filenames, not about directories. So perhaps the script is intended to copy only files, not directories. So maybe adding a check for regular files.

But the problem says that the script should copy every .txt file, not recursive. So the code should check that each item is a regular file. So adding:

if [ -f "$f" ]; then
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
fi

But the original loop may have directories. However, the original script may not have that check. So the user's script may have errors in that aspect, but the user's main issue is with spaces and no files.

So, the main fixes are:

- Use a glob in the loop to handle spaces.
- Check if there are any .txt files, and exit with error if not.
- Check if the directories exist.

So the corrected script should be:

#!/bin/bash
# Usage: backup.sh SRC_DIR DEST_DIR
src=$1
dest=$2

if [ ! -d "$src" ]; then
    echo "SRC_DIR $src is not a directory"
    exit 1
fi

if [ ! -d "$dest" ]; then
    echo "DEST_DIR $dest is not a directory"
    exit 1
fi

files=("$src"/*.txt)
if [ ${#files[@]} -eq 0 ]; then
    echo "No .txt files found in $src"
    exit 1
fi

for f in "${files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But wait, the original script didn't check for the existence of the files. However, the glob expansion would include only existing files. Wait, no. The glob "$src"/*.txt would expand to all matching files and directories. For example, if there's a directory named "file.txt", it would be included. So the loop would process it, and cp would try to copy it, which would result in an error. But the user's script may not handle that. However, the problem statement says to copy .txt files, so perhaps the code should check that each item is a file. But the user's original script didn't do that. So maybe it's not required, but the user may have intended to copy only files.

But according to the problem statement, the script should copy .txt files. So perhaps the code should check that each item is a regular file.

So, adding a check for each f:

for f in "${files[@]}"; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

But the original code didn't have that check. However, the user's problem may not require that. The user's original script may have that issue, but the problem is about spaces and no files.

So, the main fixes are:

- Handle spaces in filenames by using a glob in the loop.
- Check if there are any .txt files, and exit with error if not.
- Check if SRC_DIR and DEST_DIR exist.

So the final script would be as above.

Let me test the script with an example. Suppose there's a file named "file with space.txt" in SRC_DIR. The loop would process it correctly. The basename would be "file with space.txt", and the destination would be "file with space.txt.bak".

If there are no .txt files, the script would output "No .txt files found in $src" and exit 1.

So the script should now handle spaces and exit with 0 when there are no .txt files.

Wait, the original script would exit with 0 when there are no .txt files, but the user says it should exit with non-zero. So the corrected script checks for that and exits with 1.

So the answer is the script as above.

Now, putting it all together into the code block.
</think>

```bash
#!/bin/bash
# Usage: backup.sh SRC_DIR DEST_DIR
src=$1
dest=$2

if [ ! -d "$src" ]; then
    echo "SRC_DIR $src is not a directory"
    exit 1
fi

if [ ! -d "$dest" ]; then
    echo "DEST_DIR $dest is not a directory"
    exit 1
fi

files=("$src"/*.txt)
if [ ${#files[@]} -eq 0 ]; then
    echo "No .txt files found in $src"
    exit 1
fi

for f in "${files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done
```