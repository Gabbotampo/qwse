<think>
Okay, let's see. The user provided a Bash script that's supposed to copy .txt files from SRC_DIR to DEST_DIR with a .bak suffix. But it's failing with spaces in filenames and also exits with non-zero when there are no .txt files.

First, the problem with spaces. The original script uses "ls $src/*.txt" which lists all .txt files. But when you use $(ls ...), it splits the output by newlines, which can cause issues with filenames containing spaces. For example, if a file is "my file.txt", the for loop would split it into two arguments, leading to errors.

So, the for loop should iterate over the files correctly. Using a for loop with globbing is better. Instead of using ls and splitting, we can use a glob pattern directly. Like for f in $src/*.txt; do ... done. That way, the shell handles the globbing and expands to the list of files, preserving spaces.

Next, the error when there are no .txt files. The original script does a for loop on the list of files. If there are none, the loop doesn't run. Then, the script proceeds to the end, but the user says it prints errors and exits with non-zero. So, the script needs to check if any files were copied.

But in the original script, there's no check. So, if no files are found, the loop doesn't run, and the script exits 0. But the user says it should exit 0 when no files are copied. Wait, the problem says when SRC_DIR has no .txt files, it prints errors and exits with non-zero. Wait, the original script's behavior is that if there are no .txt files, the loop doesn't run, so the script exits 0. But according to the problem, it should exit 0 when no files are copied. Wait, the problem says: "when SRC_DIR has no .txt files it prints errors and exits with a non-zero status (it should copy nothing and exit 0)". Wait, the original script prints errors and exits with non-zero when there are no .txt files? Or is that the problem?

Wait, the problem says that the original script fails in two ways: 1) with filenames with spaces, and 2) when no .txt files, it prints errors and exits with non-zero. But according to the problem, when there are no .txt files, it should copy nothing and exit 0. So the original script is doing the opposite: when no .txt files, it prints errors and exits with non-zero.

So, the original script's code is:

for f in $(ls $src/*.txt); do ... done

If there are no .txt files, then ls $src/*.txt would return nothing. So the for loop would not run. But then, the script proceeds to the end, and exits 0. But according to the problem, when there are no .txt files, it should exit 0. So the original script's behavior is correct in that case. But the problem says that the original script prints errors and exits with non-zero. So maybe the original script has a check after the loop?

Wait, the original script's code is as given. Let me check again.

Original script:

src=$1
dest=$2
for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

So if there are no .txt files, the for loop doesn't run. The script ends, and exits 0. But the problem says that in that case, it should exit 0. So that's correct. But the problem says that the original script prints errors and exits with non-zero. So maybe the original script has an error check?

Wait, maybe the original script is missing a check for the existence of files. For example, if the SRC_DIR doesn't exist, or if the pattern $src/*.txt doesn't match any files, then the for loop would not run. But the script doesn't check for that. So, perhaps the original script is not handling the case where the SRC_DIR is invalid, or no files found, leading to errors?

Wait, the problem says that when SRC_DIR has no .txt files, the script prints errors and exits with non-zero. But according to the original code, it would not print any errors and exit 0. So the original script is not doing that. Therefore, the problem says that the original script is wrong in that case. So the original script should check if there are any .txt files, and if not, exit 0. But the original script is not doing that. So the problem is that the original script is not handling the case where there are no .txt files, and perhaps the user's script is exiting with 0, but the problem says it should exit 0. Wait, the problem says that when there are no .txt files, the script should copy nothing and exit 0. So the original script is correct in that case. But the problem says that the original script prints errors and exits with non-zero. So maybe the original script has an error check that is not present?

Wait, perhaps the original script uses 'ls $src/*.txt' and if there are no files, it would output nothing, and the for loop would not run. So the script would exit 0. But the problem says that when there are no .txt files, the script prints errors and exits with non-zero. So perhaps the original script has an error check that is not present in the code provided.

Wait, the user's code is:

for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

So if there are no .txt files, the for loop is empty. The script proceeds to the end, and exits 0. So the original script would exit 0 when there are no .txt files, which is correct according to the problem's requirement. But the problem says that the original script prints errors and exits with non-zero. So maybe the original script has an error check that is not in the code provided?

Wait, perhaps the original script is using 'ls' and if the pattern doesn't match, it returns an error. For example, if SRC_DIR is a directory that doesn't exist, then 'ls $src/*.txt' would fail. But the problem says that when SRC_DIR has no .txt files, it prints errors and exits with non-zero. So perhaps the original script is not handling the case where the SRC_DIR has no .txt files, but the code is correct?

Hmm, maybe the problem is that the original script uses 'ls' and then splits the output, leading to issues with spaces. Also, when there are no .txt files, the for loop is empty, so the script exits 0. But the problem says that in that case, it should exit 0. So the original script is correct in that case. So the problem with the original script is the handling of spaces and the error when no files are found. But according to the problem statement, the original script prints errors and exits with non-zero when no .txt files. So the original script must have some error checking.

Wait, maybe the original script uses 'ls $src/*.txt' and if there are no files, it returns an error code. For example, if the pattern is not matched, 'ls' returns 1. So the script would have an error. But in the original code, the script does not check the exit code of 'ls'.

So, for example, if SRC_DIR is empty, then 'ls $src/*.txt' would return 1, and the for loop would have no elements. Then, the script would proceed to the end, and exit 0. But the problem says that when there are no .txt files, the script should exit 0. So that's correct. However, if the SRC_DIR is not a directory, then 'ls' would fail, and the script would exit with non-zero, but the problem says that it should exit 0 when no .txt files. So perhaps the problem is that the original script is not handling the case where the SRC_DIR is not a directory or has no .txt files.

But according to the problem statement, the original script fails with file names containing spaces and when SRC_DIR has no .txt files, it prints errors and exits with non-zero. So the original script must have some error checking that's causing it to exit non-zero when there are no .txt files.

So, the original script may have a check that if no files are found, it prints an error and exits. But in the code provided, there's no such check. So the original script's code may not have that check, but the problem says that it does. So perhaps the original script is using 'ls' and if the list is empty, it returns an error code, and the script checks that.

But in the code given, the for loop is for f in $(ls $src/*.txt); do ... done. If the list is empty, the for loop is empty. So the script proceeds to the end. So the script would exit 0. But the problem says that when there are no .txt files, the script prints errors and exits with non-zero. So the original script must have some error checking.

So, perhaps the original script uses a command that returns an error when no files are found. For example, if the pattern is not matched, then 'ls' returns 1, and the script checks for that. For example, if the for loop is empty, then the script may have an error check.

But in the code provided, there's no error checking. So the original script may not have that, and the problem says that it does. So perhaps the original script uses a command like 'find' or something else that returns an error code when no files are found.

But according to the given code, the script is as follows:

src=$1
dest=$2
for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

So, in this code, if there are no .txt files, the for loop is empty. The script does nothing and exits 0. So the problem says that it should exit 0 when no files are copied, which is correct. But the problem says that the original script prints errors and exits with non-zero. So perhaps the original script has a check after the loop, like:

if [ -z "$f" ]; then
    echo "No files found"
    exit 1
fi

But that's not in the code provided. So the problem may be that the original script uses 'ls' and if the list is empty, the for loop is empty, and the script proceeds. But the problem says that the script prints errors and exits non-zero. So the original script may have a check after the loop.

But the code given doesn't have that. So perhaps the original script is as written, and the problem is that the user's script has an error in the case where the SRC_DIR has no .txt files. But according to the code, it exits 0. So the problem says that the original script should exit 0 in that case, so the code is correct. So why is the problem saying that the original script prints errors and exits with non-zero?

Hmm, maybe the original script uses 'ls' and if there are no .txt files, the 'ls' command returns an error code (non-zero), and the script checks that. For example:

for f in $(ls $src/*.txt); do
    ...
done
if [ $? -ne 0 ]; then
    echo "error"
    exit 1
fi

But that's not in the code. So perhaps the original script is written in a way that, when no files are found, the loop is empty, and the script proceeds, but the 'ls' command returns an error code. So, the script would have an error code of 1, and the user's script exits with non-zero. But in the code given, the script doesn't check for that. So the original script's code may have an error.

So, the original script may have an error when no .txt files are found, because the 'ls' command returns 1, and the script doesn't check that. So the script exits with 0, but the 'ls' command may have returned 1. However, the for loop is still executed, even if 'ls' returns an error. Because the for loop is using the output of the command, not the exit code.

So, for example, if the pattern is not matched, 'ls' returns 1, but the for loop still runs with the list of files (which is empty). So the loop doesn't run, and the script exits 0. So the original script would exit 0 when there are no .txt files, which is correct.

So the problem with the original script is the handling of spaces in filenames. The original code uses 'ls $src/*.txt' and then splits the output using $( ... ), which splits on newlines and spaces. So if a filename has spaces, the for loop would split it into multiple arguments, leading to errors.

So the first fix is to use a for loop that correctly handles filenames with spaces. Instead of using ls and splitting, we can use a glob pattern in the for loop.

So, changing the loop to:

for f in $src/*.txt; do
    ...
done

This way, the shell expands the glob to all .txt files in the directory, and the for loop iterates over each file, preserving spaces in filenames.

Another issue is the use of basename. If the file is in a subdirectory, basename would take the filename, but in this case, the files are in the SRC_DIR, so the basename is correct. However, if the SRC_DIR is a path with spaces, the code may have issues. But the code is written to handle that.

Another thing: the original code uses 'ls $src/*.txt', which may not handle cases where the pattern is not matched. But the for loop using the glob pattern handles that.

So, the corrected script should use:

for f in $src/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

Also, the script should handle the case when no files are found. In that case, the loop doesn't run, and the script exits 0, which is correct.

But the original script may have a problem when the SRC_DIR is not a directory. For example, if SRC_DIR is a file, then $src/*.txt would expand to the file's name with .txt, which may not be correct. But the problem says that SRC_DIR is a directory, so we can assume that.

So the main fixes are:

1. Replace the for loop with a glob pattern to handle spaces.
2. Quote the variables in the cp command to prevent issues with spaces.

Also, the original script may not check if the destination directory exists. But the problem doesn't mention that, so we can assume that DEST_DIR exists.

So the corrected script would be:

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

Wait, but the loop is over "$src"/*.txt, which would expand to all .txt files in the directory. So the 'if [[ -f "$f" ]]; then' is redundant, as the glob would only match files. However, if the pattern is not matched, the loop would not run. So the code is okay.

But in the original code, the for loop is over $(ls $src/*.txt), which would list the files, but if there are no files, the loop is empty.

So the corrected code would be:

src="$1"
dest="$2"

for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But then, if there are no .txt files, the loop runs zero times, and the script exits 0, which is correct.

But the problem says that the original script prints errors and exits with non-zero when there are no .txt files. So perhaps the original script's code is not handling that case, and the problem says that it should exit 0. So the original script's code is correct in that case.

So the main fixes are handling spaces in filenames by using the glob in the for loop and quoting variables.

Thus, the corrected script would be:

#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But also, we should check if the src directory exists and is a directory. However, the problem does not mention that, so we can assume that the script is called correctly.

Another thing: the original script uses 'ls $src/*.txt', which may expand to multiple files, but the for loop in the original code uses $(ls ...), which splits the output into words. So, for example, if a file is named "file with space.txt", then the for loop would split it into two arguments, leading to errors. Using the glob pattern in the for loop avoids that.

So the corrected script should use the glob pattern in the for loop, and quote the variables.

So the final corrected script is:

#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But also, the script should handle the case where the SRC_DIR has no .txt files. In that case, the loop runs zero times, and the script exits 0, which is correct.

So the original script's error was with spaces in filenames and possibly with the exit code when no files are found. But according to the problem, the original script prints errors and exits with non-zero when no .txt files. So perhaps the original script had a check after the loop.

But in the code provided, there's no such check. So the problem may be that the original script's code is missing the check, and the user's script is supposed to exit 0 when no files are copied.

So the corrected script is as above, handling spaces and exiting 0 when no files are copied.

Another thing to consider: the original script uses 'ls $src/*.txt', which may not handle cases where the pattern has spaces. Using the glob in the for loop handles that.

So, the final code is as above.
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