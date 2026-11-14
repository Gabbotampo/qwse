<think>
Okay, let's see. The user provided a Bash script that's supposed to copy .txt files from SRC_DIR to DEST_DIR with a .bak suffix. But it has some issues.

First, the problem mentions that it fails with filenames containing spaces. Oh right, because using $(ls $src/*.txt) will split the filenames on spaces. So if a file name has spaces, the for loop will treat them as separate files, which would cause errors. So that's a problem.

Also, when there are no .txt files, it prints errors and exits with non-zero, but it should exit 0. So the script needs to check if there are any files to copy, and if not, just exit 0.

Let me think about how to fix these issues.

First, the loop. Instead of using ls and splitting on spaces, we should use a glob pattern with a for loop that handles spaces. Like using a for loop with the glob directly. For example, for f in "$src"/*.txt; do ... done. But wait, in Bash, if there are multiple files, this would iterate over each. But if there are no files, then the loop doesn't run. So that's better.

But then, we need to check if any files were found. So maybe we can check if the glob expands to any files. Like using the glob qualifier, or checking if the array is empty.

Another thing: the original code uses ls $src/*.txt, which could have issues with filenames with newlines. But using a glob in the for loop is better.

So the first fix is to change the for loop to for f in "$src"/*.txt; do ... done. Wait, but the original code uses ls, which can have issues with spaces. So using the glob directly in the for loop is better.

Then, the problem with the original code is that when there are no .txt files, the loop doesn't run. So the script would exit with 0, but the original code would print errors and exit non-zero. Wait, the original code's problem is that when there are no .txt files, it prints errors and exits with non-zero. But the user says that it should copy nothing and exit 0.

So the original code's problem is that when there are no .txt files, the loop doesn't run, but the script doesn't check for that. So maybe the original code doesn't have any error messages, but the user says that it does. Wait, the original code's for loop is using ls $src/*.txt, which would list the files. If there are no files, then the for loop doesn't run. But the original code's code doesn't check if any files were found. So maybe the original code doesn't print any errors. But the user says that when there are no .txt files, it prints errors and exits with non-zero.

Wait, maybe the original code has some error checking. Let me check the original code again.

Original code:

src=$1
dest=$2
for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

Wait, if there are no .txt files, then the ls command would return nothing. So the for loop would not run. But the original code would not print any errors. So the user says that when there are no .txt files, it prints errors and exits with non-zero. So maybe the original code has some error checking that's missing.

Wait, perhaps the original code doesn't check if the files exist. For example, if the SRC_DIR doesn't have any .txt files, then the ls command would return nothing, and the for loop would not run. But the script would exit 0. But the user says that in that case, it prints errors and exits with non-zero. So maybe the original code is using some other method.

Wait, maybe the original code uses ls $src/*.txt, which would output the list of files. But if there are none, then the for loop doesn't run. However, the original code may have some error checking. For example, maybe the user is using a command like 'ls $src/*.txt' and if that fails, it would output an error. But in the original code, if there are no .txt files, then the for loop doesn't run, and the script would exit 0. But according to the user, when there are no .txt files, the script prints errors and exits with non-zero. So that's a problem.

So the original code may not have any error checking. Therefore, the user's problem is that when there are no .txt files, the script exits with 0, but according to the user, it should exit 0. Wait, the user says that when there are no .txt files, the script prints errors and exits with non-zero status. But according to the problem, it should copy nothing and exit 0. So the original code is doing that wrong.

Wait, the user says: "when SRC_DIR has no .txt files it prints errors and exits with a non-zero status (it should copy nothing and exit 0)". So the original code is doing that wrong. So the original code must have some error checking that prints an error when there are no .txt files. But how?

Looking at the original code: the for loop is over $(ls $src/*.txt). If there are no .txt files, then the ls command would return nothing, so the for loop doesn't run. But the code doesn't check if any files were found. So the script would just exit 0. But the user says that in that case, the script prints errors and exits with non-zero. So maybe the original code uses a command like 'ls $src/*.txt' and if that returns no files, it would print an error. But how?

Wait, maybe the original code uses a for loop with ls, and if there are no files, the for loop doesn't run. But then, the script would exit 0. But the user says that in that case, it prints errors and exits with non-zero. Therefore, the original code must have some error checking that's not present. So perhaps the original code is missing a check for whether any files were found.

So to fix that, we need to check if there are any .txt files. If there are none, then the script should exit 0. So maybe the original code is using some other method to check for files.

So, the original code's problem is:

1. Using ls and splitting on spaces, which causes issues with filenames with spaces.
2. When there are no .txt files, the script may exit with 0, but according to the user, it should exit 0. Wait, the user says that when there are no .txt files, the script prints errors and exits with non-zero. So the original code is doing that wrong. So the original code must have some error checking that prints an error when there are no .txt files.

Wait, maybe the original code uses a command like 'ls $src/*.txt' and if that returns no files, then the for loop doesn't run. But the code doesn't check that. So maybe the original code is not doing that. So the user's problem is that the original code is not handling the case where there are no .txt files, and exits with 0. But according to the user, it should exit 0. Wait, the user says that when there are no .txt files, the script should copy nothing and exit 0. So the original code is doing that wrong. Wait, the user says that the original code prints errors and exits with non-zero when there are no .txt files. So the original code must have some error messages when there are no .txt files. But how?

Let me think. If the original code uses 'ls $src/*.txt' and if there are no files, then the command returns nothing. So the for loop would not run. But the code may not have any error checking. So maybe the original code is not printing any errors. But the user says that in that case, it prints errors and exits with non-zero. So perhaps the original code is using a command like 'ls $src/*.txt' and if that returns no files, then it prints an error message and exits with non-zero.

But how would that happen? For example, maybe the code is checking if the list is empty. So perhaps the original code has something like:

if [ -z "$(ls -1 $src/*.txt)" ]; then
    echo "No .txt files found"
    exit 1
fi

But the original code doesn't have that. So the user's original code is missing that check, causing it to exit 0 when there are no .txt files, but according to the user, it should exit 0. Wait, the user says that the original code does the opposite. So the original code must have that check. But the code provided by the user doesn't have that.

So perhaps the original code is not handling the case when there are no .txt files. Let me think again.

The user says that the script fails with file names containing spaces. So the original code uses 'ls $src/*.txt' and then splits the output into variables. For example, if there's a file named "file with space.txt", then 'ls' would output that, and the for loop would split it into multiple words. So the for loop would treat it as multiple files, which would cause errors when trying to copy.

So the first fix is to use a for loop that handles spaces. So instead of using ls, we can use a glob in the for loop. Like:

for f in "$src"/*.txt; do ... done

But that would handle spaces in filenames. But also, we need to check if any files were found. So if there are no files, the loop doesn't run. So the script would exit 0, which is correct. But the user says that in that case, the original code prints errors and exits with non-zero. So perhaps the original code is using a different method.

Wait, maybe the original code uses a command substitution that returns an error if no files are found. For example, if the list is empty, then the for loop doesn't run, but the script would exit 0. But the user says that the original code prints errors and exits with non-zero. So maybe the original code is using a command like:

if [ -z "$(ls -1 $src/*.txt)" ]; then
    echo "No files found"
    exit 1
fi

But the original code doesn't have that. So the user's original code is missing that check. Therefore, the original code would not print any error messages when there are no .txt files, and would exit 0. But the user says that in that case, it prints errors and exits with non-zero. So the original code is wrong.

So to fix the original code, we need to:

1. Use a for loop that handles spaces in filenames. So using a glob in the for loop.

2. Check if there are any .txt files. If not, exit 0.

But the user says that the original code prints errors and exits with non-zero. So maybe the original code is not handling that case correctly. So to fix that, perhaps the original code should check if there are any files, and if not, exit 0.

So let's think about the original code. The code is:

src=$1
dest=$2
for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

If there are no .txt files, then the ls command returns nothing. So the for loop doesn't run. The code doesn't do anything else. So the script exits 0. But the user says that the original code prints errors and exits with non-zero. So maybe the original code has some error checking that is not present in the code provided. But according to the code given, it's not.

So the user's problem is that the original code fails with filenames containing spaces and when there are no .txt files it prints errors and exits with non-zero, but it should exit 0.

So perhaps the original code has a check for whether any files were found. For example, if the list is empty, then it prints an error and exits with 1. But the code provided by the user does not have that. So the user's code is missing that check.

So the fix for the original code would be:

- Use a for loop that handles spaces (like using a glob).

- Check if any files were found. If not, exit 0.

So let's write the corrected code.

First, the for loop:

for f in "$src"/*.txt; do ... done

But we need to check if there are any files. So maybe:

if [ ! -e "$src"/*.txt ]; then
    echo "No .txt files found"
    exit 1
fi

Wait, but that's not correct. Because the pattern may match multiple files. So the test [ -e ... ] would be true if there is at least one file. But in the original code, when there are no .txt files, the code would exit with 0. But the user says that the original code exits with non-zero. So the original code may have that check.

So the original code may have that check. But in the code provided, it's missing.

Therefore, the user's original code is missing that check. So the corrected code should include that check.

So the steps to fix:

1. Use a for loop that handles spaces in filenames.

2. Check if there are any .txt files. If not, exit 0.

But the user says that the original code prints errors and exits with non-zero. So maybe the original code has a check that prints an error and exits 1 when there are no .txt files. But the code provided doesn't have that. So the user's original code is incorrect in that aspect.

So the correct code should:

- Handle filenames with spaces.

- If no .txt files, exit 0.

So the code should be:

src=$1
dest=$2

# Check if SRC_DIR exists
if [ ! -d "$src" ]; then
    echo "SRC_DIR not found"
    exit 1
fi

# Check if DEST_DIR exists, create if not
mkdir -p "$dest"

# Iterate over all .txt files in SRC_DIR
for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

Wait, but the original code doesn't check if the files exist. So maybe the code should check if the files are actual files. Also, the original code may not handle the case where the directory is not found.

But the user's problem is about filenames with spaces and no .txt files.

So the main fixes are:

- Use a for loop with a glob to handle spaces.

- Check if there are any .txt files, and if not, exit 0.

But the original code's for loop is using ls, which splits on spaces, but the new code uses the glob in the for loop, which handles spaces.

So the corrected code should be:

src=$1
dest=$2

mkdir -p "$dest"

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

But this would not print any error if there are no .txt files. So the script would exit 0. Which is correct.

But the original code may have had a check that prints an error and exits with 1. So the user's original code may have had that. But the code provided by the user does not have that. So the user's original code is missing that check.

So the original code's problem is that when there are no .txt files, it exits 0. But the user says that the original code prints errors and exits with non-zero. So the original code must have had that check. But the code given by the user doesn't have that. So the user's code is wrong.

Therefore, the corrected code should be:

src=$1
dest=$2

mkdir -p "$dest"

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

But that would exit 0 if there are no .txt files, which is correct.

But the original code may have had a check like:

if [ -z "$(ls -1 "$src"/*.txt)" ]; then
    echo "No .txt files found"
    exit 1
fi

So the user's original code may have that, but the code provided doesn't. So the user's code is missing that check.

Therefore, the correct code should not have that check, and exit 0 when there are no .txt files.

So the corrected code is:

#!/bin/bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

mkdir -p "$dest"

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

But wait, what if there are no .txt files? Then the loop doesn't run. The script exits 0. Which is correct.

But in the original code, the user says that it prints errors and exits with non-zero. So the original code must have had that check. So the user's code is missing that check.

So the user's code is wrong, and the corrected code should not have that check.

So the answer is to use the for loop with the glob, handle spaces, and not check for the existence of files. So the code should be:

src=$1
dest=$2

mkdir -p "$dest"

for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

Wait, but what if there are no .txt files? Then the loop doesn't run. The script exits 0. Which is correct.

But the original code may have printed errors when there are no .txt files. So the user's original code is wrong in that aspect.

So the answer is to use the for loop with the glob, which handles spaces, and not check for the existence of files. So the code should be:

src="$1"
dest="$2"

mkdir -p "$dest"

for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But wait, what if the directory doesn't exist? The original code may not check that. So the script may fail if the SRC_DIR doesn't exist. So adding a check for that would be better.

But the user's problem is about filenames with spaces and no .txt files. So the code should handle those cases.

So the code should be:

src="$1"
dest="$2"

mkdir -p "$dest"

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

But the original code may not have the check for the directory, but the user's problem is about the other issues.

So the main fixes are:

- Use a for loop with the glob to handle spaces.

- Check if the files are actual files (to avoid issues with directories named .txt).

But the original code's for loop is using ls, which could have directories named .txt. So the code may copy directories as well. So the check for -f is needed.

So the corrected code should include that check.

So putting it all together, the corrected code is:

#!/bin/bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

mkdir -p "$dest"

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

But the original code may not have the check for -f. So the code would copy directories as well, which is a problem. So adding that check is important.

So the user's original code may not have that check, leading to errors.

So the final code should include that check, handle spaces, and exit 0 when no .txt files are found.

So the answer is the code provided above.
</think>

```bash
#!/bin/bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

mkdir -p "$dest"

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done
```