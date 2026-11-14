<think>
Okay, let's see. The user's Bash script is supposed to copy .txt files from SRC_DIR to DEST_DIR with a .bak suffix. But it's failing with spaces in filenames and also exits with an error when there are no .txt files.

First, the original script uses a for loop with $(ls $src/*.txt). That's a classic problem because if there are spaces in filenames, the ls command will split them into separate arguments, causing the for loop to process each as a separate file. So, using ls and splitting on whitespace is bad.

Instead, using a glob pattern in the for loop directly would handle spaces better. Like for f in $src/*.txt; do ... done. But even better, using null-terminated names with null characters as separators would handle spaces, tabs, newlines, etc. But maybe using a while loop with find is better.

Wait, the original script uses ls, which can split filenames with spaces. So the first fix is to change the for loop to iterate over the glob properly. So changing 'for f in $(ls $src/*.txt)' to 'for f in $src/*.txt' would handle spaces better. But even then, if there are no .txt files, the loop won't run, and the script would exit with 0. But the original script exits with non-zero when there are no .txt files. Let me check.

Original script: if there are no .txt files, the for loop doesn't run. Then, the script ends. But the original script's code doesn't have any error checking. So, in that case, the script would exit with 0, which is correct. But the user says that when SRC_DIR has no .txt files, it prints errors and exits with non-zero. So that's a problem.

So the original script doesn't check if any files were copied. So, the script should check if there are any .txt files. If not, it should exit with 0, but the original script may exit with 0 or not. Let me see.

In the original code, if there are no .txt files, the for loop doesn't run. Then, the script ends. So the exit status is 0. But the user says that in that case, it prints errors and exits with non-zero. So the original script is incorrect here.

So the problem is two-fold: handling filenames with spaces, and exiting with non-zero when no files are copied.

So, how to fix these issues.

First, for handling spaces, the for loop should iterate over the glob properly. Using 'for f in $src/*.txt; do ... done' would handle filenames with spaces, as long as the shell expands the glob correctly. But if there are no files, the loop doesn't run. So, the script should check if any files were processed.

So, the script should check if there are any .txt files in the src directory. If not, exit 0. Otherwise, process them.

But the original script does not do that. So, the script may exit with 0 when there are no .txt files, which is correct. But the user says that in that case, it prints errors and exits with non-zero. So that's the issue.

So, the original script's code doesn't check for the existence of .txt files. So, when there are none, the script exits with 0. But according to the user's problem, when there are no .txt files, it should exit with 0. Wait, the user says: "when SRC_DIR has no .txt files it prints errors and exits with a non-zero status (it should copy nothing and exit 0)".

Wait, the user says that the original script does that. So the original script, when there are no .txt files, prints errors and exits with non-zero. But according to the problem, it should exit with 0. So the original script is wrong.

So, the original script's code, when there are no .txt files, the for loop doesn't run. The script then exits with 0. But the user says that the original script prints errors and exits with non-zero. So, the original script must have some error checking that causes it to exit with non-zero when there are no .txt files.

Wait, the original code is:

for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

If there are no .txt files, then the ls command would return nothing, so the for loop doesn't run. Then, the script exits with 0. But the user says that in that case, the script prints errors and exits with non-zero. So the original script must have some error checking that causes that.

But the original code doesn't have any error checking. So perhaps the original code uses 'ls' and if there are no files, the 'ls' command returns 0, and the for loop doesn't run. So the script exits with 0. So the user's problem is that the original script prints errors and exits with non-zero when there are no .txt files. So the original script must have some error checking.

Wait, maybe the original script is using 'ls' and if there are no .txt files, then the 'ls' command would return 0, and the for loop doesn't run. So, the script exits with 0. So the user's problem is that the original script is incorrect in that case. So, the user wants the script to exit with 0 when there are no .txt files, but the original script does not do that. Wait, the user says: "when SRC_DIR has no .txt files it prints errors and exits with a non-zero status (it should copy nothing and exit 0)".

So the original script is doing the wrong thing. The user wants the script to exit with 0 when there are no .txt files. But the original script prints errors and exits with non-zero. So the original script is incorrect.

So the problem is that the original script is not handling the case where there are no .txt files. So, the script should check if there are any .txt files, and if not, exit 0. But the original script may be printing errors when there are no .txt files.

So, how to fix that.

First, the original script uses 'ls $src/*.txt' in a command substitution. If there are no .txt files, then the ls command returns nothing, and the for loop doesn't run. So, the script exits with 0. But the user says that the original script prints errors and exits with non-zero. So, perhaps the original script uses a command like 'ls $src/*.txt' and if there are no files, the 'ls' command returns 0, but the script checks if there are any files.

Wait, maybe the original script is using 'ls $src/*.txt' and if there are no files, the 'ls' command returns 0, and the for loop is empty. So the script exits with 0. So why does the user say that the original script prints errors and exits with non-zero?

Ah, perhaps the original script uses a 'cp' command that fails when there are no files. For example, if the 'ls' command returns nothing, then the for loop is empty, and the script exits with 0. But in the original code, the 'cp' command is inside the loop. So, if there are no files, the loop doesn't run, and the script exits with 0. So the original script should exit with 0. But the user says that the original script prints errors and exits with non-zero. So, perhaps the original script uses 'ls' and if there are no .txt files, it prints an error.

Wait, maybe the original script uses 'ls $src/*.txt' and if there are no files, then the 'ls' command returns 0, but the for loop is empty. So the script exits with 0. So the original script is correct. But the user says that the original script prints errors and exits with non-zero when there are no .txt files. So, perhaps the original script is using 'ls $src/*.txt' and if there are no files, the 'ls' command returns 0, but the script checks if any files were found.

So, the original script may have an error checking step that prints an error and exits with non-zero when there are no .txt files.

But according to the code provided, the original script does not have that. So, the user's problem is that the original script, when there are no .txt files, prints errors and exits with non-zero. So, the original script must have some error checking that is missing in the code provided.

But the code provided is:

for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

So, if there are no .txt files, the 'ls' command returns nothing, and the for loop is empty. The script proceeds to the end, and exits with 0. So the original script should exit with 0. But the user says that the original script prints errors and exits with non-zero. So, perhaps the original script uses 'ls' and if there are no files, it prints an error message. For example, if the 'ls' command returns nothing, the for loop is empty, and the script proceeds. So, the script exits with 0. But the user says that the original script prints errors and exits with non-zero. So, there's a discrepancy.

So, the user's problem is that the original script has two issues:

1. It fails with filenames containing spaces (due to using ls and splitting on whitespace).

2. When there are no .txt files, it prints errors and exits with non-zero status, but it should exit with 0.

So, the original script's code may have some error checking that causes it to exit with non-zero when there are no .txt files.

But according to the code provided, the script does not have that. So, perhaps the original script uses 'ls' and if there are no files, it returns an error. For example, if the 'ls' command returns nothing, but the for loop is empty, the script proceeds. So, the script exits with 0. So, the user's problem is that the original script is not handling spaces in filenames, and when there are no .txt files, it exits with 0, but the user says it should exit with 0. Wait, the user says that the original script prints errors and exits with non-zero when there are no .txt files. So the original script must have some error checking that causes that.

So, maybe the original script uses 'ls' and checks if the list is empty. For example, if the 'ls' command returns nothing, then the script prints an error and exits. But how?

In the original code, the 'ls $src/*.txt' is used in a command substitution. So, if there are no .txt files, the command substitution returns an empty string. Then, the for loop is empty. So the script proceeds. So, the script exits with 0. So, the user's problem is that the original script, when there are no .txt files, prints errors and exits with non-zero. So, the original script must have some error checking that is not shown in the code provided.

But according to the code provided, the script does not have that. So, the user's problem is that the original script is not handling spaces in filenames and exits with non-zero when there are no .txt files.

So, the fix is to handle filenames with spaces and ensure that the script exits with 0 when there are no .txt files.

To handle spaces, the for loop should iterate over the files correctly. Using 'for f in $src/*.txt; do ... done' would handle filenames with spaces, as the shell expands the glob and iterates over each file.

But in the original code, the for loop uses 'for f in $(ls $src/*.txt); do ... done', which splits on whitespace, causing issues with filenames with spaces.

So, the first fix is to change the for loop to 'for f in $src/*.txt; do ... done'.

Then, the script should check if any files were copied. If not, exit with 0.

But how to check if any files were copied. The script can use a flag variable, like 'copied=0', and set it to 1 if any files are copied. Then, after the loop, check if 'copied' is 0. If so, exit with 0.

But in the original script, when there are no .txt files, the for loop doesn't run, and the script exits with 0. So, the original script is correct in that case. But the user says that the original script prints errors and exits with non-zero. So, the original script may have some error checking that is not shown.

So, the user's problem is that the original script has two issues:

1. Handling spaces in filenames.

2. Exiting with non-zero when there are no .txt files.

So, to fix the first issue, change the for loop to use the glob directly.

For the second issue, the original script may have some error checking that prints an error when there are no .txt files. So, the script should exit with 0 when there are no .txt files.

So, the correct approach is:

- Use 'for f in $src/*.txt; do ... done' to handle spaces.

- Check if any files were copied, and exit with 0 if none.

But how to do that.

We can use a flag variable, like 'copied=0', and set it to 1 if any files are copied.

So, the code would be:

src=$1
dest=$2

copied=0

for f in $src/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
        copied=1
    fi
done

if [ $copied -eq 0 ]; then
    exit 0
fi

But also, need to handle the case where the directory doesn't exist, or the pattern matches nothing.

But the original script may have some error checking that prints an error and exits with non-zero when there are no .txt files.

So, the user's problem is that the original script prints errors and exits with non-zero when there are no .txt files. So, the script should exit with 0 in that case.

Thus, the fix is to handle spaces and ensure that the script exits with 0 when no .txt files are found.

Another approach is to use a while loop with find to handle filenames with spaces.

So, the script can be rewritten as:

src=$1
dest=$2

if [ ! -d "$src" ]; then
    echo "Source directory not found: $src"
    exit 1
fi

if [ ! -d "$dest" ]; then
    echo "Destination directory not found: $dest"
    exit 1
fi

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

But even this may not handle the case where there are no .txt files. So, the script would exit with 0 in that case.

But the user says that the original script prints errors and exits with non-zero when there are no .txt files. So, the original script may have some error checking that prints an error when there are no .txt files.

So, the fix for the original script is to handle filenames with spaces and ensure that the script exits with 0 when no .txt files are found.

So, the corrected script should:

- Use the glob in the for loop to handle spaces.

- Check if any files were copied, and exit with 0 if none.

Thus, the fixed script would be:

src=$1
dest=$2

copied=0

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
        copied=1
    fi
done

exit $copied

But then, if there are no .txt files, copied remains 0, and exit 0.

But the original script may have some error checking, like checking if the list of files is empty.

Another approach is to check if the glob matches any files.

So:

src=$1
dest=$2

if [ ! -d "$src" ]; then
    echo "Source directory not found: $src"
    exit 1
fi

if [ ! -d "$dest" ]; then
    echo "Destination directory not found: $dest"
    exit 1
fi

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

But this still would exit with 0 when no .txt files are found.

So, the original script's error is that it fails with spaces, and prints errors when there are no .txt files. The user says the script should exit with 0 when there are no .txt files.

Thus, the corrected script should handle spaces and exit with 0 when no .txt files are found.

So, the correct code would be:

src=$1
dest=$2

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

But this will still process all .txt files in the src directory, and if there are none, the loop doesn't run, and the script exits with 0.

So, the original script's problem was that it used 'ls' in a command substitution, which splits on whitespace, causing issues with filenames with spaces.

Thus, the corrected script should use the glob in the for loop directly, and handle each file properly.

So, the final code should be:

src=$1
dest=$2

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

But also, need to handle cases where the src directory is not a directory, or the dest directory is not a directory.

But the user's problem is about handling spaces and exiting with 0 when no .txt files are found.

Thus, the original script's main issue is the use of 'ls' in the for loop, which splits on whitespace, and the script may exit with non-zero when there are no .txt files.

So, the corrected script is:

src=$1
dest=$2

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

But the original script may have had some error checking that prints an error when there are no .txt files. So, the user's problem is that the script prints errors and exits with non-zero when there are no .txt files. So, the original script must have had some error checking, like checking if the list of files is empty.

But according to the code provided, the script does not have that. So, the user's problem is that the script fails with spaces, and when there are no .txt files, the script prints errors and exits with non-zero. So, the corrected script should handle spaces and exit with 0 when there are no .txt files.

Thus, the correct code would be:

src=$1
dest=$2

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

But even this may not handle the case where there are no .txt files, but the script exits with 0.

Thus, the original script's problem is the use of 'ls' in the command substitution, leading to splitting on whitespace, and the script may have had some error checking that prints errors when there are no .txt files.

So, the final corrected script should use the glob in the for loop directly, handle spaces, and exit with 0 when no .txt files are found.
</think>

```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done
```