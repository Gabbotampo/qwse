<think>
Okay, let's see. The user's Bash script is supposed to copy .txt files from SRC_DIR to DEST_DIR with a .bak suffix. But it's failing with spaces in filenames and also exits with an error when there are no .txt files.

First, the problem with spaces. The original script uses a for loop with $(ls $src/*.txt). If there are spaces in filenames, the ls command will split them into multiple arguments, but the for loop will treat each as a separate item. Wait, no, actually, when using command substitution like $(...), the shell splits the output by newlines and word splitting. So if a filename has spaces, the for loop would split it into multiple variables, leading to incorrect processing. For example, if there's a file named "file with space.txt", the ls would output it as one entry, but the for loop would split it into "file" and "with space.txt", which is wrong.

So the correct approach is to use a more robust way to iterate over the files. Using a glob with a for loop without splitting the output. Like for f in $src/*.txt; do ... done. But wait, that might still split on spaces if the glob expands to multiple files. Wait, no. If you use for f in $src/*.txt; do ... done, then the shell expands the glob into a list of files, and the for loop iterates over each file name, even if they have spaces. Because the glob expansion handles the splitting correctly. Wait, maybe the original code used $(ls ...), which would split the output of ls into words. So if there are spaces in the filenames, the for loop would process each part as a separate file. But using the glob directly in the for loop would handle it correctly.

So the original code's for loop is using $(ls $src/*.txt), which is problematic. For example, if there's a file named "test file.txt", then ls would output that as one line, but the command substitution would split it into "test" and "file.txt", which would be treated as two separate files. That's why the script fails with spaces.

So the fix is to use a glob in the for loop. Change the for loop to 'for f in $src/*.txt; do ... done'. But wait, what if there are no .txt files? Then the glob would expand to nothing, and the loop wouldn't run. Then the script would exit with a non-zero status? Wait, the original script would print errors and exit with non-zero if there are no .txt files. Let me check.

In the original code, if there are no .txt files, the for loop would not run. Then the script would exit with 0? Or does it print errors? Let me see. The original code doesn't have any error checking. So if there are no .txt files, the for loop does nothing, and the script exits with 'the exit status of the last command, which is 0. But the user says that when there are no .txt files, it should print errors and exit with non-zero. Wait, the user says that the original script does that. Let me check the original code.

Original code:

for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

If there are no .txt files, then the ls command would output nothing, so the for loop would have no iterations. But the script would exit with 0. However, the user says that the original script prints errors and exits with non-zero status when there are no .txt files. So that's a problem.

So the original script's problem is that when there are no .txt files, the ls $src/*.txt would return nothing, and the for loop would not run. But the script doesn't check for that. So the script would exit with 0, but according to the user's requirement, it should exit with non-zero and print an error.

Wait, but how does the original script print errors? Let me check. The original code doesn't have any error checking. So when there are no .txt files, the for loop doesn't run. The script doesn't print any error, and exits with 0. But the user says that in this case, the script prints errors and exits with non-zero. So the original script is wrong in that aspect.

So the problem is that the original script doesn't check if there are any .txt files. So the fix needs to handle that.

So the steps to fix:

1. Use a glob in the for loop to handle spaces correctly. So change the for loop to 'for f in $src/*.txt; do ... done'.

2. Check if there are any .txt files. If not, print an error and exit with non-zero.

But how to do that?

Well, the original code uses ls $src/*.txt, which would return a list. If there are no files, then the list is empty. So the for loop would not run. So the script would exit with 0. But the user wants to exit with non-zero and print an error.

So the fix would be to check if there are any .txt files. For example, using a test like:

if [ -z "$files" ]; then ... fi

But how to capture the list of files?

Alternatively, we can check if the glob expands to any files. For example:

if [ ! -e "$src/*.txt" ]; then ... fi

Wait, but that's not sufficient. For example, if the directory is empty, or if the pattern doesn't match any files.

Another approach is to check if the glob expansion has any files. So:

files=($src/*.txt)
if [ ${#files[@]} -eq 0 ]; then
    echo "No .txt files found in $src"
    exit 1
fi

But this would work. However, in the case where there are no .txt files, the array would be empty, and the script would exit with 1.

But how to handle that in the script.

So modifying the script:

src=$1
dest=$2

files=($src/*.txt)
if [ ${#files[@]} -eq 0 ]; then
    echo "No .txt files found in $src"
    exit 1
fi

for f in "${files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

Wait, but the original code uses ls $src/*.txt, which could have filenames with spaces. But using the array approach with files=($src/*.txt) would split the filenames into words, which could still have spaces. Wait, no. The files array would have each file name as an element, even if it contains spaces. Because the glob expansion is split into words by the shell. For example, if there's a file named "file with space.txt", then the array would have one element, "file with space.txt".

So using the array approach would handle spaces correctly.

But the original code's for loop was using $(ls ...), which would split the output of ls into words, but that's not the same as the glob expansion. For example, if a file is named "file with space.txt", then ls would output it as one line, and the command substitution would split into one element. So the original code's for loop would have the same behavior as the array approach. But the original code's for loop would process each file correctly.

Wait, the original code's for loop is:

for f in $(ls $src/*.txt); do ... done

But if there are multiple files, the ls command would output each file name on a separate line. The command substitution would split them into words. So the for loop would iterate over each file name. However, if a file name has spaces, then the ls command would output it as a single line, and the command substitution would split it into one word. So the for loop would correctly process it.

Wait, but the original code's for loop is using the output of ls, which splits on newlines. So if there are files with spaces, the ls would output them as a single line. So the command substitution would split them into one element. So the for loop would process them correctly. Wait, but the original code's for loop is using the output of ls, which would split into words. So if a file has spaces, the ls command would output that file as a single line, and the command substitution would split into one word. So the for loop would process it correctly.

But the original code's for loop is using ls $src/*.txt, which may not be the best approach. For example, if the directory has a lot of files, or if there are filenames with newlines, but for the purpose of this problem, the main issue is spaces. So the original code's for loop would handle spaces correctly. But maybe the problem is that using ls could have other issues, like if the directory is not readable, but the user's problem is with spaces.

But the user says that the original script fails with spaces. So perhaps the original code's for loop is using ls, which outputs each file name as a separate line, but when you do $(ls ...), the shell splits the output into words. For example, if there are two files, "file1.txt" and "file2.txt", then ls would output them as two lines. The command substitution would split into two words. So the for loop would process each correctly. But if a file has a space in the name, like "file with space.txt", then ls would output that as one line, and the command substitution would split into one word. So the for loop would process it correctly.

So why does the original code fail with spaces? Maybe because the original code uses ls, but when there are multiple files, the ls command may not be the best way. For example, if the user has a file named "file with space.txt", then ls would output that as one line. The command substitution would split into one word, and the for loop would process it. So the original code should handle spaces correctly. Wait, but maybe the original code is using ls and then splitting into words, which could cause problems if the filename has newlines. But the problem is spaces, not newlines.

Hmm. Maybe the original code's problem is that when using ls, it's possible that the output is not properly quoted. For example, if a filename has spaces, the for loop would process it as a single file. So the original code should handle spaces. But the user says that it fails with spaces. So maybe the original code is using ls and then splitting into words, but in the cp command, the original code uses $f, which is not quoted. For example, if a file is named "file with space.txt", then the name variable is set to "file with space.txt" (without quotes), and then the cp command is written as cp $f ... which would expand to cp file with space.txt ... which would be correct if the filename is properly quoted. Wait, but in the original code, the cp command is written as:

cp $f $dest/$name.bak

But $f is the full path of the file. For example, if $f is "/path/to/file with space.txt", then expanding $f would result in the arguments being passed to cp. However, if the filename has spaces, then the shell would split $f into multiple arguments. Wait, no. The variable $f is a single string, but when you do cp $f ... it would split the variable into words. For example, if $f is "file with space.txt", then cp $f would expand to "cp file with space.txt ...", which would be incorrect. Because the shell would split the filename into multiple arguments. So that's the problem. The original code does not quote $f in the cp command, leading to incorrect splitting of filenames with spaces.

Ah! That's the main issue. The original code uses cp $f ... which splits $f into words. So if the filename has spaces, it would split into multiple arguments, causing the cp command to process them as separate files. For example, if the file is "file with space.txt", then the cp command would be cp file with space.txt dest/... which would copy the file "file" and "with space.txt" into the destination. That's wrong.

So the fix is to quote $f in the cp command. So changing the line to:

cp "$f" "$dest/$name.bak"

That way, the entire filename is passed as a single argument, even if it contains spaces.

So the original code's problem is that the cp command is not quoted. So that's one issue.

Another issue is when there are no .txt files. The original code would not print any error, and exit with 0. But the user says that in that case, it should print an error and exit with non-zero.

So the script needs to check if there are any .txt files. How to do that?

We can check if the list of files is empty. For example:

files=($src/*.txt)
if [ ${#files[@]} -eq 0 ]; then
    echo "No .txt files found in $src"
    exit 1
fi

But this would work. However, the original code's for loop is using ls $src/*.txt, which could have zero files. So the for loop would not run. So the script would exit with 0. But the user wants to exit with non-zero in that case.

So the fix is to check for the presence of .txt files and exit with error if none are found.

Putting it all together:

The script should:

1. Check that SRC_DIR and DEST_DIR are provided.

But the original script uses $1 and $2. So the user probably expects that the script is called with two arguments.

But the original script doesn't check if there are two arguments. So maybe that's another issue. However, the user's problem is about the .txt files, so perhaps that's not the case. The user's problem is when there are no .txt files, the script prints errors and exits with non-zero.

So the steps to fix:

- Use a for loop with glob expansion, not ls, to avoid splitting into words.

Wait, the original code uses for f in $(ls ...), which is splitting the output of ls into words. So using the glob in the for loop would be better. For example:

for f in $src/*.txt; do ... done

But this would split the glob into words, which could have spaces. However, the original code's for loop is using the output of ls, which is similar.

But the main problem is that the original code's cp command is not quoted. So that's a key issue.

So the corrected script would:

- Use quoted variables in the cp command.

- Check for existence of .txt files and exit with non-zero if none found.

So putting it all together:

src=$1
dest=$2

# Check if src and dest are provided
if [ -z "$src" ] || [ -z "$dest" ]; then
    echo "Usage: $0 SRC_DIR DEST_DIR"
    exit 1
fi

# Check if there are any .txt files in src
files=($src/*.txt)
if [ ${#files[@]} -eq 0 ]; then
    echo "No .txt files found in $src"
    exit 1
fi

for f in "${files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

Wait, but in the for loop, using "${files[@]}" would expand each file name as a separate element. So that's correct. And the cp command is quoted, which handles spaces.

But also, the original code's for loop may have issues with filenames that have newlines. But the user's problem is with spaces.

Another thing: the original code uses basename $f. If the file is in a directory, basename would get the filename. But using the full path from the glob, which is correct.

So the corrected script would handle spaces correctly, and exit with non-zero if no .txt files are found.

So the final code would be:

#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src=$1
dest=$2

if [ -z "$src" ] || [ -z "$dest" ]; then
    echo "Usage: $0 SRC_DIR DEST_DIR"
    exit 1
fi

files=($src/*.txt)
if [ ${#files[@]} -eq 0 ]; then
    echo "No .txt files found in $src"
    exit 1
fi

for f in "${files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

Wait, but the original code didn't check for the existence of the directories. For example, if the SRC_DIR doesn't exist, the script would fail. But the user's problem is about .txt files, not about directory existence. However, the original code may not check for that. But the user's problem is when there are no .txt files, so maybe that's not required. However, the original code may not check for that. But the user's problem is the case where there are no .txt files, so the script should exit with error.

But the user says that the original script prints errors and exits with non-zero when there are no .txt files. However, in the original code, when there are no .txt files, the for loop doesn't run, and the script exits with 0. So the fix is to add the check for the number of files.

So the corrected script should have that check.

Another thing: the original code uses ls $src/*.txt, which would expand to the list of files. However, using the glob in the array is better.

So the final code would be as above.

Another possible issue: if the SRC_DIR is not a directory. For example, if the user passes a file as SRC_DIR. But the original code would still process it as a directory. But the user's problem is about .txt files, so perhaps that's not considered.

So the final script should handle spaces in filenames by quoting the variables in the cp command, and check for presence of .txt files, exiting with error if none found.
</think>

```bash
#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src=$1
dest=$2

if [ -z "$src" ] || [ -z "$dest" ]; then
    echo "Usage: $0 SRC_DIR DEST_DIR"
    exit 1
fi

files=($src/*.txt)
if [ ${#files[@]} -eq 0 ]; then
    echo "No .txt files found in $src"
    exit 1
fi

for f in "${files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done
```