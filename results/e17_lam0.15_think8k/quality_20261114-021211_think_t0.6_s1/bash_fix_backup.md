<think>
Okay, let's see. The user provided a Bash script that's supposed to copy .txt files from SRC_DIR to DEST_DIR with a .bak suffix. But it's failing with spaces in filenames and also exits with an error when there are no .txt files.

First, the problem with spaces. The original script uses $(ls $src/*.txt) which splits the output of ls into words. If a filename has spaces, ls will output it as one word, but the for loop will split it into multiple arguments. That's why it's failing. So instead of using ls, maybe we should use a glob with a for loop that handles spaces properly.

Next, the error when there are no .txt files. The original script uses a for loop, and if there are no files, the loop doesn't run. Then it doesn't print any error, but the script exits with 0. Wait, the user says that when there are no .txt files, it prints errors and exits with non-zero. But the original script doesn't do that. So the problem is that the script should exit 0 when there are no files, but the current code might be exiting with 0 even when there are no files, but the user says it prints errors and exits non-zero. Wait, the user says: "when SRC_DIR has no .txt files it prints errors and exits with a non-zero status (it should copy nothing and exit 0)". Wait, the original script, when there are no .txt files, the for loop doesn't run, so the script just exits 0. But the user says that in that case, the script prints errors and exits non-zero. So the original script is wrong in that case. Wait, the user says: "it fails with file or directory names containing spaces, and when SRC_DIR has no .txt files it prints errors and exits with a non-zero status (it should copy nothing and exit 0)". So the original script, when there are no .txt files, it's printing errors and exiting with non-zero, but according to the user, it should exit 0. So the original script is doing the opposite.

Wait, let me re-read the user's problem. The original script fails when there are no .txt files by printing errors and exiting with non-zero. But the user says that when there are no .txt files, it should copy nothing and exit 0. So the original script is incorrect in that case. So the problem is that the original script is exiting with non-zero when there are no files, but it should exit 0.

So the original script has two issues: handling spaces in filenames, and exiting with non-zero when no files are found.

So how to fix the space issue? Using a for loop with the glob, but making sure that each filename is treated as a single argument. The original script uses for f in $(ls ...), which splits on whitespace. Instead, we can use a glob in the for loop, like for f in $src/*.txt; do ... done. But that would still split on spaces if the filenames have spaces. Wait, no. If we use for f in $src/*.txt; do ... done, then the shell will split the glob into individual files, treating each as a separate argument. So if there's a file with space, it would be considered as one argument. So that's better than using ls. Because ls can split filenames with newlines, but in a normal case, it's okay. So maybe that's the way to go.

But in the original code, the for loop is written as for f in $(ls $src/*.txt); do ... done. So that's using ls to list the files, then splitting the output into words. Which is why spaces are causing issues.

So changing that to for f in $src/*.txt; do ... done would handle spaces better, because the shell expands the glob into the list of files, and each file is treated as a separate argument, even if they have spaces.

But wait, what if there are no .txt files? Then the glob would expand to nothing, so the for loop doesn't run. Then the script would exit 0, which is correct. But the original script, when there are no .txt files, would have the for loop not run, but the user says that the original script prints errors and exits with non-zero. So why does the original script print errors?

Looking at the original code: the for loop is over the output of ls. If there are no .txt files, ls $src/*.txt would output nothing, so the for loop doesn't run. Then the script exits 0. But according to the user, in that case, the script prints errors and exits non-zero. So the original script is not doing that. So the user is saying that when there are no .txt files, the script should exit 0, but the original script is exiting with non-zero. Wait, no. Let me check again.

The user says: "when SRC_DIR has no .txt files it prints errors and exits with a non-zero status (it should copy nothing and exit 0)". So the original script is printing errors and exiting non-zero when there are no .txt files, but according to the user, it should exit 0. So the original script is incorrect in that case.

So how does the original script print errors when there are no .txt files? Let's see. If there are no .txt files, then the for loop doesn't run. So the script does nothing. So how does it print errors? Maybe the original script has some error checking. Wait, the original code is:

for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

If there are no .txt files, then the ls command would output nothing. So the for loop would not run. Then the script exits 0. But the user says that in that case, the script prints errors and exits with non-zero. So the original script must have some error checking that's causing that.

Wait, perhaps the original script uses ls, and if there are no files, the ls command returns an error? No, ls $src/*.txt when there are no files would just output nothing and return 0. So the for loop would not run, and the script exits 0. So why does the user say that the original script prints errors and exits with non-zero when there are no .txt files?

Maybe the user is mistaken, or perhaps the original script has some other code. Wait, the user provided the code as:

#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src=$1
dest=$2
for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

So in this code, when there are no .txt files, the for loop is over an empty list. So the loop doesn't run. Then the script exits 0. So the user says that in that case, the script prints errors and exits with non-zero. So the user must have a different original script, but according to the code given, the original script exits 0 when there are no .txt files. So perhaps the user's description is incorrect, or there's a misunderstanding.

But according to the user's problem statement, the script should exit 0 when there are no .txt files, but the original script is printing errors and exiting non-zero. So maybe the original script has some error checking, like checking if the directories exist, and if not, it prints an error and exits.

Wait, in the original code, the script doesn't check if the directories exist. So if SRC_DIR or DEST_DIR doesn't exist, then the ls or cp commands would fail, and the script would exit with non-zero. But the user's problem says that when there are no .txt files, it prints errors and exits with non-zero. So perhaps the original script has some error checking that is causing that.

Alternatively, maybe the user is referring to the case where there are no .txt files, and the script's for loop is empty, but the user expects that the script should print an error message. But the original script doesn't do that.

So the user says that when there are no .txt files, the script should exit 0, but the original script is exiting with non-zero. So perhaps the original script is using a command that returns non-zero when there are no files.

But according to the code provided, the original script would exit 0 when there are no .txt files. So maybe the user made a mistake in the description. But regardless, the user wants the script to fix two issues: spaces in filenames and exiting with non-zero when there are no .txt files.

So the original script's for loop is using ls, which can split filenames with spaces. So to fix that, we can change the for loop to use a glob in the for statement, which handles spaces.

Also, when there are no .txt files, the script should exit 0. But the original code does that. So maybe the user's problem is that the original script is not handling the case where there are no .txt files correctly. Wait, perhaps the original script is using a command that returns an error when there are no files. For example, if the ls command returns an error when there are no files. But ls $src/*.txt returns 0 if there are no files, and the for loop is empty. So the script exits 0.

So the user's problem is that the original script prints errors and exits non-zero when there are no .txt files. So perhaps the user's original script has some error checking that is causing that. But according to the code given, the original script doesn't do that.

So perhaps the user is mistaken, but the problem is to fix the spaces and the exit status when there are no files.

So to fix the space issue, we can change the for loop to:

for f in $src/*.txt; do

This way, the shell expands the glob into the list of files, and each file is treated as a separate argument, even if they have spaces.

Then, for the exit status when there are no .txt files: the original script would exit 0, which is correct. So the user says that the original script exits with non-zero in that case, but according to the code, it exits 0. So maybe the user's original code is different, but the code given is correct. So perhaps the user's problem is that the original script is not handling spaces, and when there are no .txt files, the script should exit 0, which it does. So the user's description might have a mistake.

But regardless, the user wants to fix the script. So the main issues are:

1. Using ls in the for loop causes splitting of filenames with spaces.

2. The original script may exit with non-zero when there are no .txt files, but the user says it should exit 0.

So to fix the first issue, change the for loop to use the glob directly.

Also, to handle the case when there are no .txt files, the script should exit 0. But the original code does that. So perhaps the user's original code had a check that was causing the non-zero exit.

But according to the given code, the original script is correct in that aspect. So maybe the user's description is incorrect, but we need to fix the space issue and ensure that the script exits 0 when there are no .txt files.

So the fixed script would be:

#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src=$1
dest=$2
for f in "$src"/*.txt; do
    if [[ -f "$f" ]]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

Wait, but the original code didn't have any checks for files. So maybe when there are no .txt files, the for loop runs zero times, and the script exits 0. So that's correct.

But the user says that the original script prints errors and exits with non-zero status when there are no .txt files. So perhaps the original script has a check for the existence of files. For example, if the glob is empty, then it prints an error. But in the given code, there's no such check.

So perhaps the user's original script is different, but the code provided is as given.

So the main issue is the space handling. So changing the for loop to use the glob directly.

Another thing: the original code uses basename $f, but if the file is in a directory, basename would give the filename. But when copying, the destination is $dest/$name.bak. So if the file is in a subdirectory of src, but the original code is not recursive, so the src is a directory, and the files are in src. So the code is correct.

But the problem is the spaces. So using for f in "$src"/*.txt; do ... done would handle spaces, because the shell expands the glob into the list of files, and each file is a separate argument.

But what if the src directory has no .txt files? Then the for loop runs zero times, and the script exits 0, which is correct.

So the fixed code would be:

#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"
for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

Wait, but in this code, if there are no .txt files, the for loop doesn't run, and the script exits 0. So that's correct. But the user says that in that case, the original script prints errors and exits non-zero. So maybe the user's original script had an error check like:

if [ ! -e "$src" ] || [ ! -e "$dest" ]; then
    echo "Error: directories do not exist"
    exit 1
fi

But in the given code, there's no such check. So perhaps the user's original script had that, but the code provided doesn't. So the problem is that the original script fails when there are no .txt files because it prints errors and exits with non-zero. But according to the given code, it doesn't. So the user's description may be conflicting.

But the user wants to fix the script, so we need to address the two issues mentioned: spaces and exit status when no files.

So perhaps the original script had a check for the existence of .txt files. For example, if the glob is empty, then it prints an error. But in the given code, there's no such check.

So to make sure that when there are no .txt files, the script exits 0, the code is already correct. So the main issue is the space handling.

So the fix is to change the for loop to use the glob directly, and quote the variables to handle spaces.

But in the original code, the for loop is:

for f in $(ls $src/*.txt); do

Which splits on whitespace. So changing to:

for f in "$src"/*.txt; do

But to handle cases where the src directory has no files, we need to make sure that the glob is properly expanded.

So the fixed code would be:

#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"
for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But what if the src directory has no .txt files? Then the for loop doesn't run, and the script exits 0. Which is correct.

But the user says that the original script prints errors and exits with non-zero when there are no .txt files. So maybe the original script has a check like:

if [ ! -e "$src"/*.txt ]; then
    echo "No .txt files found"
    exit 1
fi

But in the given code, there's no such check. So the user's problem might be that the original script is not handling spaces, and when there are no files, the script exits 0, which is correct. So the user's description might have a mistake.

But regardless, the user wants to fix the script. So the main issue is handling spaces. So the fix is to change the for loop to use the glob directly and quote variables.

Another thing: in the original code, the variables src and dest are not quoted, which could cause issues if the directory names have spaces. So adding quotes around them.

So the corrected code should quote the variables src and dest, and use the glob in the for loop.

So the final code would be:

#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"
for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

This handles spaces in filenames, and exits 0 when there are no .txt files.

But the user says that the original script prints errors and exits with non-zero when there are no .txt files. So perhaps the original script had an error check that was causing that. But according to the given code, it doesn't. So maybe the user's original script had an error check, but the code provided is the one that's incorrect.

So the answer is to fix the for loop to handle spaces and ensure that the script exits 0 when there are no .txt files. The code above does that.
</think>

```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"
for f in "$src"/*.txt; do
    if [[ -f "$f" ]]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done
```