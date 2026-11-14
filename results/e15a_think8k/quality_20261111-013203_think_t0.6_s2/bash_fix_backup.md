<think>
Okay, let's see. The user's Bash script is supposed to copy .txt files from SRC_DIR to DEST_DIR with a .bak suffix. But it's failing with spaces in filenames and also exits with an error when there are no .txt files.

First, the original script uses "ls $src/*.txt" which splits on spaces. So if a filename has spaces, the for loop will break. Instead, using a glob with parentheses and proper handling is better. Maybe using a for loop with the glob directly.

Then, the script uses "basename $f" which might not handle spaces correctly if the filename has them. But basename should handle spaces as long as the path is properly quoted.

Wait, the problem is in the for loop. The original code does "for f in $(ls $src/*.txt); do ...". The ls command lists all .txt files, and the for loop splits on whitespace. So if a filename has spaces, the loop will treat it as multiple files. That's a problem.

So instead, the script should iterate over the files directly using a glob. Like "for f in $src/*.txt; do ...". But then, when there are no .txt files, the loop won't run, and the script will exit with 0. But the original script prints errors and exits with non-zero in that case.

So the original script's error is when there are no .txt files, it exits with non-zero. But according to the problem statement, it should copy nothing and exit 0.

So the original script's error is that when there are no .txt files, the loop doesn't run, but the script exits 0? Or does it exit with an error?

Looking at the original code:

The script does "for f in $(ls $src/*.txt); do ...". If there are no .txt files, the ls command would return nothing, so the for loop doesn't run. Then the script exits 0. But the problem says when SRC_DIR has no .txt files, it prints errors and exits with non-zero. So the original script is doing the opposite. So the original script exits 0 when there are no .txt files, but it should exit 0 when copying nothing. Wait, the problem says: "when SRC_DIR has no .txt files it prints errors and exits with a non-zero status (it should copy nothing and exit 0)".

Wait, the original script, when there are no .txt files, the for loop doesn't run, so the script exits 0. But according to the problem, it should print errors and exit non-zero. So the original script is incorrect in that case.

So the original script's code is:

for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

If there are no .txt files, the for loop doesn't run, and the script exits 0. But the problem says in that case, it should print errors and exit non-zero. So the original script is not handling that case.

So the problem is that the original script doesn't check if there are any .txt files. So, when there are none, it exits 0, but should exit with error.

So the fix would be to check if there are any .txt files. How?

We can use the glob $src/*.txt and check if it's empty. For example:

if [ -z "$src/*.txt" ]; then
    # handle error
fi

But the glob expansion may not be correct. Alternatively, we can check if the list of files is empty.

Another approach is to use a for loop and check if any files were processed.

So, in the original script, if there are no .txt files, the loop doesn't run, and the script exits 0. But according to the problem, it should print an error and exit non-zero.

So to fix that, we can check if the list of files is empty. For example:

files=($src/*.txt)
if [ ${#files[@]} -eq 0 ]; then
    echo "No .txt files found"
    exit 1
fi

But how to handle that in the script.

Also, the original script uses ls $src/*.txt, which can fail if the directory doesn't exist, but the problem says SRC_DIR is given as an argument.

So, the main issues are:

1. The for loop splits on spaces, leading to incorrect handling of filenames with spaces.

2. When there are no .txt files, the script exits 0, but should exit 1 with error.

So, to fix the first issue, the script should iterate over the files directly using a glob, and quote the variables properly.

So, changing the for loop to:

for f in "$src"/*.txt; do
    ...
done

This way, the glob is expanded correctly, and filenames with spaces are handled.

Then, check if any files were found. If not, print error and exit 1.

So, the script should:

- Check if $src/*.txt exists and has files.

- If not, print error and exit 1.

- Else, process each file.

So, the modified script would be:

src=$1
dest=$2

# Check if SRC_DIR exists and has .txt files
if [ ! -d "$src" ]; then
    echo "SRC_DIR $src is not a directory"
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

Wait, but the original script didn't check if the destination directory exists. But the problem doesn't mention that, so maybe we can assume that DEST_DIR exists.

But the original script may fail if DEST_DIR doesn't exist. However, the problem doesn't mention that, so perhaps we can assume that DEST_DIR is valid.

So, the main fixes are:

- Use proper globbing with quotes.

- Check if there are any .txt files, and if not, exit with error.

But in the original script, when there are no .txt files, the loop doesn't run, and the script exits 0. So the original script's code would exit 0 when there are no .txt files, but the problem says it should exit 1.

So, the script needs to check if there are any .txt files.

So, the code should:

- Check if there are any .txt files in SRC_DIR.

- If none, print error and exit 1.

- Else, process each file.

So, the code:

src=$1
dest=$2

# Check if SRC_DIR exists
if [ ! -d "$src" ]; then
    echo "Error: SRC_DIR $src is not a directory"
    exit 1
fi

# Check if DEST_DIR exists (optional)
if [ ! -d "$dest" ]; then
    echo "Error: DEST_DIR $dest is not a directory"
    exit 1
fi

# Find all .txt files in SRC_DIR
txt_files=("$src"/*.txt)

# Check if any .txt files found
if [ ${#txt_files[@]} -eq 0 ]; then
    echo "Error: No .txt files found in $src"
    exit 1
fi

# Process each file
for f in "${txt_files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

exit 0

But the original script didn't have these checks. So, the problem says that when there are no .txt files, it should print errors and exit with non-zero. So, the original script's code would exit 0 in that case, which is wrong.

So, adding the check for txt_files[@] being empty.

Also, the original script uses ls $src/*.txt, which can have issues with filenames containing newlines. But using the glob directly in the for loop is better.

So, the for loop in the original script is "for f in $(ls $src/*.txt); do ...", which splits on whitespace. So, if a filename has spaces, the loop will split into multiple files. For example, if a file is "file with space.txt", the ls would output "file with space.txt", and the for loop would split into "file", "with", "space.txt", which is incorrect.

So, using "for f in "$src"/*.txt; do" would handle filenames with spaces correctly.

So, the revised script should:

- Use the glob in the for loop with quotes.

- Check for existence of .txt files.

So, the final code should be:

src=$1
dest=$2

# Check if SRC_DIR is a directory
if [ ! -d "$src" ]; then
    echo "Error: $src is not a directory"
    exit 1
fi

# Check if DEST_DIR is a directory
if [ ! -d "$dest" ]; then
    echo "Error: $dest is not a directory"
    exit 1
fi

# Find all .txt files in SRC_DIR
txt_files=("$src"/*.txt)

# Check if any .txt files found
if [ ${#txt_files[@]} -eq 0 ]; then
    echo "Error: No .txt files found in $src"
    exit 1
fi

# Process each file
for f in "${txt_files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

exit 0

But the problem says that when there are no .txt files, the script should print errors and exit with non-zero. So, in this code, when there are no .txt files, it prints error and exits 1. Which is correct.

But the original script didn't have these checks, so the code would exit 0 when there are no .txt files.

So, this code should fix the issues.

Now, test case: when SRC_DIR has no .txt files, the script outputs error and exits 1. Which is correct.

Also, filenames with spaces are handled correctly because the for loop uses the glob with quotes.

Another thing: the original script uses "cp $f $dest/$name.bak" which can have issues with spaces if name is not quoted. But in the code, name is obtained via basename, which should handle spaces. So, when we do cp "$f" "$dest/$name.bak", the quotes around $dest and $name.bak are important to handle spaces.

So, the code should have:

cp "$f" "$dest/$name.bak"

Yes.

So, the final code should have:

- Proper handling of filenames with spaces.

- Check for .txt files existence.

- Proper error handling.

So, the answer should be the code with these changes.
</think>

```bash
#!/usr/bin/env bash
src=$1
dest=$2

if [ ! -d "$src" ]; then
    echo "Error: $src is not a directory"
    exit 1
fi

if [ ! -d "$dest" ]; then
    echo "Error: $dest is not a directory"
    exit 1
fi

txt_files=("$src"/*.txt)

if [ ${#txt_files[@]} -eq 0 ]; then
    echo "Error: No .txt files found in $src"
    exit 1
fi

for f in "${txt_files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

exit 0
```