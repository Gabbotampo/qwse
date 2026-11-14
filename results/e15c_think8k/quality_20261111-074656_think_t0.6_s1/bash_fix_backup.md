<think>
Okay, let's see. The user provided a Bash script that's supposed to copy .txt files from SRC_DIR to DEST_DIR with a .bak suffix. But it's failing with spaces in filenames and also exits with an error when there are no .txt files.

First, I need to figure out why the original script isn't working. The original uses $(ls $src/*.txt) to list the files. But when there are spaces in filenames, the ls command will output each file as a separate argument, but when you use command substitution like $(ls ...), it splits on spaces, so the for loop would get each file name as a separate item. Wait, no, actually, the for loop is using the output of the command substitution, which splits on whitespace. So if the filenames have spaces, the for loop would process each part as a separate file. Wait, no, because the ls command would output each file name as a separate line. For example, if there's a file named "file with space.txt", then ls would output that as a single line. Then the for loop would get that as a single element. Wait, no. Wait, the command substitution $(ls ...) would split the output into words, so if the filenames have spaces, they would be split into multiple words. So the for loop would iterate over each word, which would be each part of the filename. So for example, if the file is "a b.txt", then the for loop would have f as "a", then "b.txt", which would be wrong. So that's a problem. So the original script uses a for loop that splits on whitespace, which causes issues with filenames containing spaces.

So the correct approach is to use a glob pattern in the for loop, which handles spaces properly. So instead of using ls and splitting, we can iterate over the files directly with for f in "$src"/*.txt; do ... done. That way, the glob expansion handles the filenames with spaces correctly.

Another issue is when there are no .txt files. The original script would run the loop with no files, but then the code inside the loop would not run. However, the original script prints errors and exits with non-zero status. But according to the problem statement, when there are no .txt files, the script should copy nothing and exit 0. So the original script is exiting with 0 only if there are files, but if there are none, it's not exiting with 0. Wait, the original script doesn't have any error checking. Let me check the original code again.

Original code:

for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

If there are no .txt files, then ls $src/*.txt would output nothing, so the for loop would not run. But the script doesn't check if any files were copied. So if there are no .txt files, the script would exit with 0 (since the loop didn't run, but no errors were printed). Wait, but the original script prints errors and exits with non-zero when there are no .txt files. Wait, the user says that when SRC_DIR has no .txt files, the script prints errors and exits with non-zero. But in the original code, if there are no .txt files, the for loop doesn't run, so the script just exits with 0. So that's a problem. The original script should check if there are any .txt files, and if not, exit with 0. But the user says that when there are no .txt files, the script should exit with 0, not print errors and exit with non-zero. Wait, the problem says: "when SRC_DIR has no .txt files it prints errors and exits with a non-zero status (it should copy nothing and exit 0)." Wait, the original script does that. So the user says that the original script is incorrect in that case. So the original script, when there are no .txt files, the for loop doesn't run, so the script exits with 0. But according to the problem statement, the original script is printing errors and exiting with non-zero. Wait, maybe the original script is doing that. Let me check again.

Original code: the for loop is over $(ls $src/*.txt). If there are no .txt files, then the ls command would output nothing, so the for loop would not run. But the original script doesn't have any error checking. So in that case, the script would exit with 0. But the user says that the original script prints errors and exits with non-zero. So perhaps the original script is doing that. Wait, maybe the original script uses ls and if there are no files, the ls would output nothing, and the for loop would not run. But the original code doesn't check for that. So maybe the user's original script is not checking for that case. Wait, the user says that the original script fails with file names containing spaces and when there are no .txt files, it prints errors and exits with non-zero. But according to the original code, if there are no .txt files, the script would exit with 0. So that's a problem. Therefore, the original script is incorrect in that case. So the user wants to fix that.

So the first fix is to handle filenames with spaces. The original script uses ls and splits the output into words. So to fix that, we should use a glob in the for loop. So changing the loop to for f in "$src"/*.txt; do ... done. That way, the glob expansion handles filenames with spaces.

Another issue is when there are no .txt files. In that case, the loop would not run. So the script would exit with 0, which is correct. But according to the problem statement, the original script was printing errors and exiting with non-zero. So perhaps the original script had some error checking. Wait, maybe the original script was using ls and if there are no files, the ls would return an error. For example, if the SRC_DIR doesn't exist, but in the problem statement, the user says that the script fails when there are no .txt files. So maybe the original script is not checking for that case. So in the original code, if there are no .txt files, the loop doesn't run, and the script exits with 0, which is correct. But the user says that the original script prints errors and exits with non-zero. So perhaps the original script was using a different approach. Maybe the original script used ls and if the list is empty, it prints an error. For example, if the command substitution $(ls ...) is empty, then the for loop would not run. But maybe the original script uses a check for that. Wait, perhaps the original script had something like:

if [ -z "$f" ]; then ... ?

But in the original code, the loop is for f in $(ls ...). If there are no files, then the loop doesn't run. So the script would exit with 0. But the user says that the original script prints errors and exits with non-zero when there are no .txt files. So that suggests that the original script had some error checking. But maybe in the original code, the loop is over the list of files, and if there are none, the script exits with 0. But the user says that the original script does the opposite. So perhaps the user's original code was different. Let me recheck the problem statement.

The user says: "when SRC_DIR has no .txt files it prints errors and exits with a non-zero status (it should copy nothing and exit 0). Fix it."

So the original script was doing the opposite. So the original script, when there are no .txt files, would print errors and exit with non-zero. But the correct behavior is to exit with 0. So the original script must have some error checking. Let me think. How could that happen?

Maybe the original script used ls and if there are no files, the ls command returns an error. For example, if the SRC_DIR is empty, then ls $src/*.txt would output nothing, but the exit code of ls would be 0 if there are files, or 1 if not. Wait, no. The ls command returns 0 if it finds files, and 1 if there are no files. So for example, if there are no .txt files, then ls $src/*.txt would return 1. Then, the for loop would have no elements. But in the original script, the code doesn't check for that. So the original script would exit with 0. But the user says that the original script prints errors and exits with non-zero. So maybe the original script had a check for that. For example, if the list is empty, then it prints an error. But how?

Alternatively, maybe the original script uses a command substitution and checks if the list is empty. For example:

files=$(ls $src/*.txt)
if [ -z "$files" ]; then
    echo "No .txt files"
    exit 1
fi

But in the original code, the loop is over the list. So if the list is empty, the loop doesn't run. But the original script doesn't have any error checking. So perhaps the original script was not doing that. So the user's original script is not checking for that case, and thus when there are no .txt files, the script exits with 0. But according to the problem statement, the original script was printing errors and exiting with non-zero. So perhaps the user's original code had that.

But in the original code provided, the user's code does not have any error checking. So the original code would exit with 0 when there are no .txt files, which is correct. But the user says that the original script was printing errors and exiting with non-zero. So there's a discrepancy here. Maybe the user's original code had a different approach, like using ls and checking if the list is empty. For example, the original code could be:

for f in $(ls $src/*.txt); do
    ...
done

if [ -z "$f" ]; then
    echo "No .txt files"
    exit 1
fi

But that would be incorrect because the for loop would assign $f to each file, and if there are none, then $f would be empty. So the check would be [ -z "$f" ] which would be true, and exit 1. But that's not correct because the loop would have run if there were files. Wait, in the original code, the loop is for f in $(ls ...), so if there are no files, the loop doesn't run. So after the loop, the variable f would be empty. So the code would check if f is empty and exit with 1. But that's not correct because the loop didn't run. So the original code might have that check, leading to an error when there are no .txt files. So the user's original code had that check, which caused it to exit with non-zero when there are no .txt files, but the correct behavior is to exit with 0.

So the original code is:

for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

But if there are no .txt files, then the loop doesn't run. So after the loop, the variable f is empty. So maybe the original code had something like:

if [ -z "$f" ]; then
    echo "No .txt files"
    exit 1
fi

But that would be incorrect because the loop is over the list of files. So if there are no files, the loop doesn't run, and f is empty. So the check would trigger, leading to an error. So the original code may have that check, causing the script to exit with 1 when there are no .txt files. But the user says that the original script should exit with 0 in that case. So the user wants to fix that.

So the fixes needed are:

1. Handle filenames with spaces. The original uses ls and splits on spaces. So change the loop to iterate over the files directly with a glob.

2. When there are no .txt files, the script should exit with 0. So remove any error checking that causes it to exit with 1.

So the corrected code would be:

src=$1
dest=$2

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

Wait, but the loop is over "$src"/*.txt. If there are no .txt files, the loop doesn't run. So the script exits with 0, which is correct. Also, the loop uses the glob, which handles spaces correctly. So the for loop would iterate over each file, even with spaces.

But what about if the SRC_DIR has no .txt files? The loop doesn't run, and the script exits with 0. So that's correct.

But what if the SRC_DIR is not a directory? Well, the script doesn't check for that. But the problem statement doesn't mention that.

So the original script had issues with spaces and with the error checking when there are no files. The corrected code should handle those.

So putting it all together:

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

Wait, but the for loop is over the glob, which would include all .txt files in SRC_DIR. The check for -f is redundant because the glob expansion would only include files, but maybe if the pattern matches a directory. For example, if there's a directory named "file.txt" (which is a directory), but that's unlikely. So the check for -f is optional. However, the original code may have had that. But in this case, the loop is over the files, so the check is not needed.

So the corrected code would be:

#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But what if the SRC_DIR has no .txt files? Then the loop doesn't run, and the script exits with 0. Which is correct.

But the original code may have had an error check. So the user's original script may have had a check that caused it to exit with 1 when there are no .txt files. So the corrected code should not have that.

So the final code is as above. Let me check for spaces. For example, if a file is named "test file.txt", then the glob would include it as a single element, and the loop would process it correctly. The basename command would get "test file.txt", and the cp command would copy it to the destination with .bak suffix. The quotes around $f in the cp command would handle spaces correctly.

So the corrected code should be:

#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But wait, the original code uses $f in the cp command. So if the file is "a b.txt", then the name is "a b.txt", and the destination is $dest/a b.txt.bak. But with quotes around the variables, that's correct.

Yes. So this script handles filenames with spaces correctly.

So the original code's problem was using ls and splitting on spaces. The corrected code uses a glob in the for loop, which handles spaces. Also, the script exits with 0 when there are no .txt files, which is correct.

So the answer is the code above.
</think>

```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done
```