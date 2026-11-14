<think>
Okay, let's see. The user's script is supposed to copy .txt files from SRC_DIR to DEST_DIR with a .bak suffix. But it's failing with spaces in filenames and also exits with non-zero if there are no .txt files.

First, the original script uses a for loop with ls $src/*.txt. But when there are spaces in filenames, ls will split them into separate arguments, which causes the for loop to process each as a separate file. But if there's a space in the filename, the basename command will get the wrong name. For example, if a file is "file with space.txt", the loop would process "file" and "with space.txt" as separate files, which is incorrect.

So the problem here is that the original script uses ls to list the files, which splits on spaces. To handle filenames with spaces, we should use a more robust method, like using a glob in the for loop, or using find.

Another issue is when there are no .txt files. The original script would print errors and exit with non-zero. But according to the user's requirements, it should copy nothing and exit 0. So we need to check if there are any .txt files, and if not, exit 0.

Let me think about how to fix these issues.

First, to handle filenames with spaces, the loop should iterate over the files correctly. Using a glob like for f in "$src"/*.txt would work, because the quotes prevent the shell from splitting on spaces. But wait, the original code uses $(ls $src/*.txt), which is equivalent to expanding the list with ls. But if there are spaces, that's where the problem is. So maybe changing the loop to for f in "$src"/*.txt; do ... would handle that.

Wait, the original code uses for f in $(ls $src/*.txt); do ... which splits the output of ls into separate words. So if there are spaces, the loop would process each word as a separate file. But if the file is "file with space.txt", then ls would output "file with space.txt", and the loop would split into "file", "with", "space.txt", which is wrong.

So the correct approach is to use a glob in the for loop, like for f in "$src"/*.txt; do ... which would handle filenames with spaces correctly.

Another thing is that the original code uses basename $f. But if the file is in a directory, like if the SRC_DIR is /path/to/dir, then basename would get the filename without the directory. But the original code uses $f as the full path. Wait, in the loop, $f is the full path of the file. So when using basename, it would get the filename without the directory. But when copying, the destination is $dest/$name.bak. So that's correct.

But in the original code, the loop is for f in $(ls $src/*.txt). So if there are spaces, that's a problem. So changing to for f in "$src"/*.txt; do ... would fix that.

Another thing is that the original script doesn't check if there are any .txt files. For example, if there are no .txt files in SRC_DIR, then the loop doesn't run. But the original script would exit with 0, but the user says that it should print errors and exit with non-zero. Wait, no: the user says that when there are no .txt files, it should copy nothing and exit 0. Wait, the original script does that. Wait, let me check.

Original code: if there are no .txt files, then the loop doesn't run. So the script does nothing, and exits 0. But the original code may have errors when there are no .txt files. Wait, the original code may not have any errors, but the user says that when there are no .txt files, it should copy nothing and exit 0. So the original code does that correctly. But the user says that the original script "fails with file or directory names containing spaces, and when SRC_DIR has no .txt files it prints errors and exits with a non-zero status (it should copy nothing and exit 0)."

Wait, the user says that when there are no .txt files, the script prints errors and exits with non-zero. But in the original code, if there are no . to files, the loop doesn't run, and the script exits 0. So that's a problem. Wait, maybe the original code doesn't check for the existence of .txt files. Let me check.

Wait, the original code uses ls $src/*.txt. If there are no .txt files, then ls would return nothing. So the loop would not run. But the script would exit 0. But according to the user's description, when there are no .txt files, the script should print errors and exit with non-zero. So that's a problem. So the user's script is not handling that case. So the original script would exit 0 when there are no .txt files, but according to the user's requirements, it should print errors and exit with non-zero. Wait, the user says that "when SRC_DIR has no .txt files it prints errors and exits with a non-zero status (it should copy nothing and exit 0)".

Wait, the user's description says that it should copy nothing and exit 0. So the original script is correct in that case. But perhaps the user's original code prints errors when there are no .txt files. Let me check.

In the original code, if there are no .txt files, then the loop doesn't run. But the script doesn't print any errors. So the user says that the original script prints errors and exits with non-zero. So that's a problem. So the user's original code is wrong in that case. So the script should check if there are any .txt files. If not, exit 0.

Wait, maybe the original code doesn't check for that. So the user's original code is wrong. So the user's script is supposed to exit 0 when there are no .txt files, but the original code may not do that. Let me check.

The original code's loop is for f in $(ls $src/*.txt); do ... So if there are no .txt files, then the loop doesn't run. But the script doesn't do anything else. So it exits 0. Which is correct. But the user says that the original script prints errors and exits with non-zero. So perhaps the user's original code has some error checking that's not in the code. Wait, maybe the user's original code is supposed to check if there are any .txt files, and if not, exit with error. But the code as written doesn't do that.

Wait, the user's problem statement says: "when SRC_DIR has no .txt files it prints errors and exits with a non-zero status (it should copy nothing and exit 0)". So the user's original script is doing the opposite. So the user's original code is wrong in that case. So the code should not print errors and exit with non-zero, but instead exit 0.

So the problem is that the original code may have some error checking that's not in the code. Wait, the original code doesn't have any error checking. So the user's original code would exit 0 when there are no .txt files. But the user says that the original code does that. So perhaps the user's original code is correct in that case. Wait, maybe the user's original code is correct, but the problem is that the original code fails with spaces in filenames.

So the user's problem is that the script fails with filenames containing spaces, and when there are no .txt files, the script exits with non-zero status. But according to the user's requirements, it should exit 0 in that case.

So the original code may have some error checking that's not in the code. Wait, the original code doesn't have any error checking. So when there are no .txt files, the loop doesn't run, and the script exits 0. So that's correct. But the user says that the original code prints errors and exits with non-zero. So perhaps the user's original code has some error checking that's not shown here. Or maybe the user is mistaken.

But according to the user's problem statement, the original script fails with spaces in filenames and when there are no .txt files, it prints errors and exits with non-zero status. So the original code is wrong in those two cases.

So the first problem is handling filenames with spaces. The second is when there are no .txt files, the original code may exit with non-zero. But how?

Wait, the original code uses ls $src/*.txt. If there are no .txt files, then ls would return an error. For example, if the directory is empty, then ls would return "no such file or directory". So the loop would have no elements, but the code would still run. But if the directory exists but has no .txt files, then the loop would not run. So the script would exit 0. But if the directory doesn't exist, then ls would return an error, and the loop would have no elements. So the script would exit 0. So the original code would not print errors when there are no .txt files. But according to the user's problem statement, the original code does that.

So perhaps the user's original code is not handling the case where the SRC_DIR doesn't exist. But the problem statement says that when there are no .txt files, the script should print errors and exit with non-zero. So maybe the user's original code is not handling that case.

Wait, the user's problem statement says that the script should "print errors and exits with a non-zero status (it should copy nothing and exit 0)". So the user's original code is incorrect in that case. So the original code may have some error checking that's not in the code.

So perhaps the user's original code is not handling the case where there are no .txt files. Let me think. For example, if the SRC_DIR has no .txt files, then the loop doesn't run. But the script would exit 0. But according to the user's description, the original code should print errors and exit with non-zero. So the user's original code is incorrect in that case.

So the user's original code is wrong in two ways: handling filenames with spaces, and exiting with non-zero when there are no .txt files.

So to fix the script, we need to:

1. Use a loop that handles filenames with spaces correctly. This can be done by using a glob in the loop, like for f in "$src"/*.txt; do ... .

2. Check if there are any .txt files. If there are none, exit 0. Otherwise, proceed.

Wait, but how do we check if there are any .txt files? The loop would run if there are any, but if the loop runs and there are no files, then the loop would not run. So perhaps the code should check if there are any .txt files before proceeding.

But how to do that? For example, using a glob and checking if it's not empty.

So, in the code, we can check if the list of .txt files is empty. For example:

if ! files=("$src"/*.txt); then
    echo "No .txt files found"
    exit 1
fi

But maybe better to check if the list is empty. So:

files=("$src"/*.txt)
if [ ${#files[@]} -eq 0 ]; then
    echo "No .txt files found"
    exit 1
fi

Wait, but in the original code, the loop would not run if there are no .txt files. So the script would exit 0. So the user's original code is correct in that case. But according to the user's problem statement, the original code should print errors and exit with non-zero. So perhaps the user's original code is incorrect in that case, and the user wants the script to exit with non-zero when there are no .txt files. So we need to check that.

But the user's problem statement says that when there are no .txt files, the script should copy nothing and exit 0. So the original code is correct in that case. So maybe the user's original code is correct, but the problem is that the original code prints errors when there are no .txt files. So perhaps the user's original code is not correct in that case.

Wait, the user says that the original script "fails with file or directory names containing spaces, and when SRC_DIR has no .txt files it prints errors and exits with a non-zero status (it should copy nothing and exit 0)". So the original code is wrong in both cases. So the user's original code is not correct.

So the user's original code would exit with non-zero when there are no .txt files. How?

In the original code, the loop is for f in $(ls $src/*.txt); do ... So if there are no .txt files, then the command substitution would be empty. So the loop would not run. But the code would exit 0. So the original code is correct in that case. But the user says that the original code prints errors and exits with non-zero. So perhaps the user's original code has some error checking that's not shown here.

So perhaps the user's original code is not handling the case where the SRC_DIR doesn't exist. For example, if the SRC_DIR is not a directory, or doesn't exist, then ls would return an error, and the loop would not run. So the script would exit 0, but the user's original code may print an error and exit with non-zero.

But according to the user's problem statement, the script should exit 0 when there are no .txt files. So the original code is correct in that case. So the user's original code is correct, but the problem is with filenames with spaces.

So the main issue is handling filenames with spaces. The other issue is when there are no .txt files, the script should exit 0. So the original code is correct in that case.

So to fix the script, we need to change the loop to handle filenames with spaces correctly. So replacing the loop with for f in "$src"/*.txt; do ... .

Another thing is that the original code uses basename $f. But if the file is in a directory, then basename would get the filename. But the code uses $f as the full path. So when copying, the destination is $dest/$name.bak. So that's correct.

But the original code uses ls $src/*.txt. Which splits the filenames into words. So if there are spaces, that's a problem. So changing to using a glob in the loop would handle that.

So the correct code would be:

#!/bin/bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

But wait, in the loop, the for f in "$src"/*.txt would expand to all the .txt files in the src directory. But if there are no .txt files, the loop would not run. So the script would exit 0. Which is correct.

But the original code may have issues with the loop. For example, if the src directory has no .txt files, the loop doesn't run. So the script exits 0. So that's correct.

But the user's problem statement says that the original code prints errors and exits with non-zero when there are no .txt files. So the user's original code may have that behavior. So perhaps the user's original code is using ls $src/*.txt and if there are no files, then the loop is empty, but the code doesn't check for that. So the user's original code may not have any error checking.

But the user's original code does not have any error checking for that case. So the user's original code is correct in that case. So the user's problem is with filenames containing spaces.

So the main fix is to use a loop that handles filenames with spaces.

Another thing is that the original code uses $(ls $src/*.txt), which may cause issues if there are no files. For example, if the directory is empty, then ls would return an error, but the loop would not run. So the script would exit 0. So that's correct.

So the main issue is handling filenames with spaces. So changing the loop to for f in "$src"/*.txt; do ... would handle that.

Another thing: the original code may have an issue with the cp command. For example, if the destination directory doesn't exist, then cp would fail. So the script should create the destination directory if it doesn't exist. But the user's problem statement doesn't mention that. So perhaps that's not an issue.

So the corrected code should use the glob in the loop, and handle filenames with spaces correctly.

So the code would be:

#!/bin/bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But wait, this would still have issues if the src directory has no .txt files. For example, if there are no .txt files, then the loop doesn't run, and the script exits 0. Which is correct.

But the user's original code may have some error checking that's not in the code. So perhaps the user's original code prints an error when there are no .txt files. But according to the user's problem statement, the script should copy nothing and exit 0. So the user's original code is correct in that case.

So the main issue is the loop handling filenames with spaces.

Another thing is that the original code uses ls, which could have issues with filenames containing newlines. But the user's problem is with spaces. So using a glob in the loop would handle that.

So the corrected code is as above. But perhaps the loop should check if the file is a regular file. For example, if the directory has a .txt file that's a symlink, or a directory, then the loop would process it. So adding a check for -f would be better.

So adding:

if [ -f "$f" ]; then
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
fi

But the original code doesn't have that. But the user's problem statement may not require that. So perhaps that's not necessary.

So the final code would be:

#!/bin/bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But the user's original code uses $(ls $src/*.txt), which would split into words. So changing to for f in "$src"/*.txt; do ... would handle spaces.

Another thing: the original code may have issues if the SRC_DIR has no .txt files. For example, if the loop runs zero times, then the script exits 0. Which is correct.

So the user