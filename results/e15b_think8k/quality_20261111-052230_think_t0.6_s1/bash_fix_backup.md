<think>
Okay, let's see. The user provided a Bash script that's supposed to copy .txt files from SRC_DIR to DEST_DIR with a .bak suffix. But it's failing with spaces in filenames and also exits non-zero when there are no .txt files.

First, I need to figure out why the original script fails with spaces. The original uses `ls $src/*.txt` which expands to a list of files. If a filename has spaces, `ls` will output them as separate entries, but when using `for f in $(ls ...)`, the shell splits on spaces, so each file name with spaces would be split into multiple variables. That's a common issue with command substitution.

So, to handle spaces, I should use a glob pattern in the for loop directly, like `for f in $src/*.txt; do ...`. That way, the glob expands to all the files, preserving spaces in names.

Next, the script checks for .txt files. If there are none, the loop doesn't run. Then, it prints errors and exits with non-zero. But according to the problem statement, if there are no .txt files, it should copy nothing and exit 0. So the current script is exiting with 0 only if there are files, but if there are none, it's not exiting with 0.

Wait, looking at the original code: the loop is over `$(ls $src/*.txt)`, which would be empty if no .txt files. Then, the loop doesn't run. But the script doesn't check if any files were copied. So if there are no .txt files, the script just exits with 0? Or does it exit with 0? Let me check.

The original script doesn't have any exit codes except for the cp command. If there are no files, the loop doesn't run, and the script ends normally, which is exit 0. But the problem says that when SRC_DIR has no .txt files, it should print errors and exit with non-zero. Wait, the original script does that? Or not?

Wait the original script's code is:

for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

If there are no .txt files, the loop doesn't run. So the script exits 0. But according to the problem, when there are no .txt files, it should print errors and exit with non-zero. So the original script is not doing that. So the user's script fails in two ways: 1) spaces in filenames, 2) when no .txt files, it exits 0 instead of non-zero.

So the fix should address these two issues.

First, handle spaces in filenames by using a glob in the for loop. So change `for f in $(ls $src/*.txt)` to `for f in $src/*.txt; do`.

Second, check if there are any .txt files. If not, print an error and exit non-zero. How to do that?

We can check if the list of files is empty. For example, using a conditional like if [ -z "$files" ]; then ... but how to capture the list.

Alternatively, we can check if the glob expands to any files. So, after expanding the glob, check if there are any files.

So, in the script:

src=$1
dest=$2

if [ ! -d "$src" ]; then
    echo "Error: SRC_DIR is not a directory"
    exit 1
fi

if [ ! -d "$dest" ]; then
    echo "Error: DEST_DIR is not a directory"
    exit 1
fi

for f in $src/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

Wait, but the original script doesn't check if the directories exist. So maybe the script should check if src and dest are valid directories. But the problem statement says that when there are no .txt files, it should print errors and exit non-zero. So if there are no .txt files, the loop doesn't run, and the script exits 0. But according to the problem, it should print errors and exit non-zero.

So, the original script doesn't do that. So the fix is to check if there are any .txt files. How?

We can check if the glob $src/*.txt matches any files. So:

files=($src/*.txt)
if [ ${#files[@]} -eq 0 ]; then
    echo "No .txt files found in $src"
    exit 1
fi

But in the original script, the loop is over $src/*.txt, which may include non-regular files. So perhaps we should check if there are any regular files.

Alternatively, we can check if the list of files is empty after expansion.

So, the script should first check if there are any .txt files in src_dir. If not, print error and exit 1. Otherwise, proceed.

So, putting it all together:

src=$1
dest=$2

if [ -z "$src" ] || [ -z "$dest" ]; then
    echo "Usage: $0 SRC_DIR DEST_DIR"
    exit 1
fi

if [ ! -d "$src" ]; then
    echo "Error: SRC_DIR is not a directory"
    exit 1
fi

if [ ! -d "$dest" ]; then
    echo "Error: DEST_DIR is not a directory"
    exit 1
fi

# Check if there are any .txt files
txt_files=($src/*.txt)
if [ ${#txt_files[@]} -eq 0 ]; then
    echo "No .txt files found in $src"
    exit 1
fi

for f in $src/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But wait, the original script's problem is that when there are no .txt files, it should print errors and exit with non-zero. So in this case, the script checks if txt_files is empty, and exits 1. But the problem says that when there are no .txt files, it should copy nothing and exit 0. Wait, the user's problem says:

"when SRC_DIR has no .txt files it prints errors and exits with a non-zero status (it should copy nothing and exit 0)."

Wait, the original script's behavior is: when no .txt files, it exits 0. But according to the problem, it should print errors and exit non-zero. So the user's original script is doing the opposite. So the fix is to, when there are no .txt files, print an error and exit non-zero.

So the script should check if there are any .txt files. If none, print error and exit 1. Otherwise, proceed.

So the code would have that check.

Also, the original script uses `ls $src/*.txt` which can fail if there are no files, but the loop is over the list. So, the code should check if there are any files.

So, in the code, after expanding the glob, check if the array is empty.

Now, also, the original script uses `basename $f`, which could have issues if the filename has a slash in it. But since we're using the glob $src/*.txt, the files are in src_dir, so the basename is safe.

Also, using double quotes around variables to prevent word splitting and globbing.

So, the for loop should be `for f in "$src"/*.txt; do` to handle spaces in the directory name.

Wait, the original code uses `for f in $(ls $src/*.txt); do` which splits on spaces. So changing to `for f in "$src"/*.txt; do` would handle spaces in filenames, as the glob expansion would include all files, and the for loop would iterate over each file path.

So, the corrected code would:

- Check for valid directories.

- Check if there are any .txt files.

- For each .txt file, copy with .bak suffix.

Now, in the original code, if there are no .txt files, the loop doesn't run, and the script exits 0. But according to the problem, it should exit 1. So the code needs to check for that.

So, the corrected script would have:

Check if there are any .txt files. If not, exit 1.

So, the code:

src=$1
dest=$2

if [ -z "$src" ] || [ -z "$dest" ]; then
    echo "Usage: $0 SRC_DIR DEST_DIR"
    exit 1
fi

if [ ! -d "$src" ]; then
    echo "Error: SRC_DIR is not a directory"
    exit 1
fi

if [ ! -d "$dest" ]; then
    echo "Error: DEST_DIR is not a directory"
    exit 1
fi

# Check for .txt files
txt_files=("$src"/*.txt)
if [ ${#txt_files[@]} -eq 0 ]; then
    echo "No .txt files found in $src"
    exit 1
fi

for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

Wait, but in the line txt_files=("$src"/*.txt), that's an array with the glob expansion. So if there are no files, the array is empty.

But in bash, when you do txt_files=($src/*.txt), it expands the glob. So if no files, the array is empty.

So, the check [ ${#txt_files[@]} -eq 0 ] would be true.

So, the script would exit 1 in that case.

But the original script's loop is over the same glob. So in the for loop, even if there are no .txt files, the loop doesn't run.

So, the corrected code adds the check for .txt files, and exits 1 if none.

Now, the original script also fails with spaces in filenames. The original loop was `for f in $(ls $src/*.txt); do`, which splits on spaces. Changing to `for f in "$src"/*.txt; do` handles spaces in filenames, as the glob expansion includes them as separate entries.

So, the corrected code should:

- Use for f in "$src"/*.txt; do

- Check for .txt files existence.

- Handle spaces.

Also, in the cp command, use quotes around the filenames to handle spaces.

So, the final code would be:

#!/bin/bash
src="$1"
dest="$2"

if [ -z "$src" ] || [ -z "$dest" ]; then
    echo "Usage: $0 SRC_DIR DEST_DIR"
    exit 1
fi

if [ ! -d "$src" ]; then
    echo "Error: SRC_DIR is not a directory"
    exit 1
fi

if [ ! -d "$dest" ]; then
    echo "Error: DEST_DIR is not a directory"
    exit 1
fi

txt_files=("$src"/*.txt)
if [ ${#txt_files[@]} -eq 0 ]; then
    echo "No .txt files found in $src"
    exit 1
fi

for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But wait, in the loop, the 'for f in "$src"/*.txt; do' will iterate over all .txt files in src, including those with spaces in names. The basename command will correctly get the filename, and the cp will handle spaces in the filename.

So, this should fix the issues.

Now, test case: if no .txt files, the script exits 1. If there are .txt files, copies them with .bak suffix.

Also, the script checks if src and dest are valid directories.

So the code should be correct.
</think>

```bash
#!/bin/bash
src="$1"
dest="$2"

if [ -z "$src" ] || [ -z "$dest" ]; then
    echo "Usage: $0 SRC_DIR DEST_DIR"
    exit 1
fi

if [ ! -d "$src" ]; then
    echo "Error: SRC_DIR is not a directory"
    exit 1
fi

if [ ! -d "$dest" ]; then
    echo "Error: DEST_DIR is not a directory"
    exit 1
fi

txt_files=("$src"/*.txt)
if [ ${#txt_files[@]} -eq 0 ]; then
    echo "No .txt files found in $src"
    exit 1
fi

for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done
```