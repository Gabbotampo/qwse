<think>
Okay, let's see. The user's Bash script is supposed to copy .txt files from SRC_DIR to DEST_DIR with a .bak suffix. But it's failing when there are spaces in filenames and also exits with an error when there are no .txt files.

First, the problem with spaces. The original script uses ls $src/*.txt and then splits on whitespace. That's bad because if a filename has spaces, the for loop will treat each part as a separate file. So instead, I should iterate over the files using a proper loop structure that handles spaces.

Maybe using a for loop with a glob pattern and quote the variables. Like for f in "$src"/*.txt; do ... done. That way, each filename is treated as a single argument, even with spaces.

Next, the error when no .txt files exist. The original script runs ls $src/*.txt, which would output nothing if there are no files. Then the for loop doesn't run, so the script exits 0. But the user says it prints errors and exits non-zero. Wait, maybe when there are no files, the ls command returns an error? Let me think. If SRC_DIR doesn't have any .txt files, then ls $src/*.txt would list nothing, but the exit code is 0 if there are no files. Wait, no. If the pattern matches nothing, ls returns 0. So the for loop doesn't run, and the script exits 0. But the user says that when there are no .txt files, it prints errors and exits with non-zero. Hmm, maybe the original script has a problem here. Wait, maybe the user's original script uses ls $src/*.txt and if there are no files, the for loop doesn't run, but the script doesn't print any error. So why does the user say it prints errors? Maybe the original script uses something else. Let me check the original code again.

Original code: for f in $(ls $src/*.txt); do ... done. So if there are no .txt files, the ls command returns nothing, so the for loop doesn't run. But the script doesn't print any error. So the user says that when SRC_DIR has no .txt files, it prints errors and exits with non-zero. So the original script must be doing something else. Wait, maybe the user's original code uses ls $src/*.txt and if that command fails (like if SRC_DIR doesn't exist), but in the case of no files, ls returns 0. So maybe the user's original code has a different issue. Wait, maybe the original code uses ls $src/*.txt and if there are no files, the for loop runs with zero elements, so the script exits 0. But the user says that in that case, it prints errors and exits with non-zero. So perhaps the original code has a different error. Maybe when there are no files, the ls command outputs nothing, but the for loop is empty, and the script exits 0. But the user says it should exit 0 when there are no files. Wait, the user says that the original script prints errors and exits with non-zero when there are no .txt files. So maybe the original script is doing something else. Let me check again.

Original code: for f in $(ls $src/*.txt); do ... done. So if there are no .txt files, the ls command returns 0, and the for loop doesn't run. So the script exits 0. But the user says that in this case, it prints errors and exits non-zero. So why is that happening? Maybe the original code uses ls $src/*.txt and if there are no files, the ls command outputs nothing, and the for loop runs with zero elements. So no errors. So maybe the user's original code has a different problem. Wait, maybe the user's original code uses something like 'ls $src/*.txt' and if there are no files, the command returns 0, but the script checks if the list is empty. Or perhaps the original code uses a different approach. Wait, maybe the original code uses 'ls $src/*.txt' and if that command returns an error (like if SRC_DIR doesn't exist), then the for loop would have no elements, leading to an error. But in the case where SRC_DIR exists but has no .txt files, the ls command returns 0, so no error. So why does the user say that when there are no .txt files, it prints errors and exits non-zero? Maybe the original code has a different error. Let me think again.

Wait, maybe the original code uses 'ls $src/*.txt' and if there are no files, the for loop runs with zero elements, but then the script proceeds. But perhaps the original code uses 'cp' and if there are no files, the cp command returns 0. So the script would exit 0. But the user says that the original script prints errors and exits with non-zero when there are no .txt files. So maybe the original code has a different issue. Maybe the user's original code uses 'ls $src/*.txt' and if that command fails (like if SRC_DIR is not a directory), then it would exit with an error. But in the case of no .txt files, it's okay. So maybe the user is mistaken. Or perhaps the original code has a different approach.

Alternatively, maybe the user's original code uses 'ls $src/*.txt' and then if there are no files, the for loop doesn't run, but then the script checks if any files were processed. For example, if the script does something like:

count=0
for f in ...; do
    count=$((count+1))
done
if [ $count -eq 0 ]; then
    echo "No files copied"
    exit 1
fi

But in the original code, there's no such check. So the user says that the original script exits with non-zero when there are no .txt files. So maybe the original code has an error in that part.

Wait, the user says that when SRC_DIR has no .txt files, the script prints errors and exits with non-zero. But according to the original code, if there are no .txt files, the for loop doesn't run, so the script exits 0. So the original code is not doing that. Therefore, the user's original code must have a different issue. Wait, maybe the original code uses 'ls $src/*.txt' and if that command fails (like if SRC_DIR doesn't exist), then the for loop doesn't run, and the script exits with the error code from ls. But in the case where SRC_DIR exists but has no .txt files, the ls returns 0, so the script exits 0. So the user's original code would only exit non-zero if SRC_DIR doesn't exist or if there's an error in ls. But the user says that when there are no .txt files, it prints errors and exits non-zero. So perhaps the user's original code is different. Maybe the original code uses something like:

for f in $(ls $src/*.txt); do
    cp ... || exit 1
done

But then, if there are no files, the for loop doesn't run, so the script exits 0. So that's not the case.

Alternatively, maybe the original code uses 'ls $src/*.txt' and if that command returns no files, then the for loop runs with zero elements, but then the script tries to process them, and the cp command fails. For example, if the loop runs zero times, but the script does something else. But in the original code, the loop is empty, so nothing is done. So the script exits 0.

Hmm, maybe the user made a mistake in describing the problem. But according to the user's description, the original script fails when there are spaces in filenames and when there are no .txt files, it prints errors and exits with non-zero. So the original code must have some error in that case.

Let me think again. The original code is:

for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

If there are no .txt files, then ls $src/*.txt returns nothing, so the for loop doesn't run. So the script exits 0. But the user says that in this case, it prints errors and exits with non-zero. So why is that happening? Maybe the user's original code uses something like:

if [ -z "$f" ]; then
    echo "Error: no files found"
    exit 1
fi

But that's not in the original code. So perhaps the user's original code has a different structure. Maybe the original code uses a different approach, like:

files=$(ls $src/*.txt)
if [ -z "$files" ]; then
    echo "No files found"
    exit 1
fi
for f in $files; do
    ...
done

In that case, if there are no files, the script would print an error and exit 1. But the original code doesn't have that. So maybe the user's original code is different. But according to the user's description, the original code has that behavior.

So, to fix the original code, we need to:

1. Handle filenames with spaces correctly. The original code uses $(ls ...) which splits on whitespace, leading to incorrect handling of filenames with spaces. So we should iterate over the files using a for loop with the glob pattern, and quote the variables.

2. When there are no .txt files, the script should exit 0, not print errors and exit with non-zero. So we need to ensure that in that case, the script doesn't print any errors and exits 0.

So the fix would be:

- Change the for loop to iterate over the files directly, using for f in "$src"/*.txt; do ... done. This handles filenames with spaces correctly.

- Remove any code that would print errors when there are no files. The original code may have a check that's causing that. But according to the original code provided, there's no such check. So perhaps the user's original code is different. Wait, the user says that the original script prints errors when there are no .txt files and exits non-zero. So maybe the original code has a check like:

if [ ! -d "$src" ]; then
    echo "Error: SRC_DIR does not exist"
    exit 1
fi

But that's not in the original code. Or maybe the original code uses a different approach. Let me think again.

Wait, in the original code, if there are no .txt files, then the for loop runs zero times. So the script exits 0. But the user says that the original script prints errors and exits non-zero. So perhaps the original code uses a different approach. Maybe the original code uses ls $src/*.txt and if that command returns an error (like if SRC_DIR is not a directory), then the script exits with error. But when there are no .txt files, the ls command returns 0, so the script exits 0. So the user's description may be incorrect. But according to the user, the original script does exit with non-zero when there are no .txt files. So perhaps the user's original code has a different structure. For example, maybe the original code uses:

for f in $(ls $src/*.txt); do
    ...
done

But if there are no .txt files, the for loop runs zero times. So the script exits 0. But the user says it prints errors and exits non-zero. So maybe the original code has a check after the loop, like:

if [ $? -ne 0 ]; then
    echo "Error"
    exit 1
fi

But that's not in the original code. So perhaps the user's original code is different. But given the problem description, we need to fix the original code to handle spaces and exit 0 when there are no .txt files.

So the fix would be:

Use a for loop that iterates over the files correctly, handling spaces. Then, if there are no files, the script exits 0. So the original code's problem is that when there are no .txt files, it may print an error. But in the original code, it doesn't. So maybe the user's original code has a different issue. But according to the user's description, the original script does print errors when there are no .txt files. So perhaps the user's original code has a check that's causing that.

But given the code provided by the user, the original code doesn't have that. So maybe the user's description is incorrect. But we have to follow the user's instructions.

So the correct approach is to fix the space handling and ensure that when there are no .txt files, the script exits 0.

So the corrected code would be:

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

Wait, but even if there are no .txt files, the for loop runs zero times, so the script exits 0. So that's correct.

But the user says that the original script prints errors and exits non-zero when there are no .txt files. So perhaps the original code uses ls $src/*.txt and if that command returns zero files, but the script checks if the list is empty. For example:

files=$(ls "$src"/*.txt)
if [ -z "$files" ]; then
    echo "No .txt files found"
    exit 1
fi

But in the original code, that's not present. So perhaps the user's original code is different, but according to the problem statement, we have to fix the code to handle spaces and exit 0 when no .txt files.

So the corrected code would handle spaces by iterating over the files directly, and exit 0 when no files are found.

So the code would be:

#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But wait, what if there are no .txt files? Then the for loop runs zero times, and the script exits 0. That's correct.

But the user says that the original script prints errors and exits non-zero. So perhaps the original code has a check like:

if [ ! -d "$src" ]; then
    echo "Error: SRC_DIR does not exist"
    exit 1
fi

But that's not in the original code. So maybe the user's original code is different. But according to the code provided, the original code doesn't have that. So the user's description may be incorrect, but we need to fix the code as per the problem statement.

So the main fix is handling spaces. So changing the loop to iterate over the files correctly.

Another thing: using basename on $f. If $f is a file with spaces, basename would still work because $f is quoted.

So the corrected code is:

#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But wait, if there are no .txt files, the script exits 0. Which is correct.

But the user says that the original script prints errors and exits non-zero in that case. So maybe the original code uses ls $src/*.txt and if that returns nothing, then the for loop runs zero times, but the script checks if any files were processed. For example, if the script does:

count=0
for f in ...; do
    count=1
done
if [ $count -eq 0 ]; then
    echo "No files copied"
    exit 1
fi

But that's not in the original code. So perhaps the user's original code has that. But according to the code provided, there's no such check.

So the original code as given doesn't print errors when there are no .txt files. Therefore, the user's description may have an error. But we need to fix the code to handle spaces and exit 0 when no files are copied.

So the correct code is as above.

But wait, what if SRC_DIR doesn't exist? Then the for loop would run zero times, and the script exits 0. Which is correct.

Another possible problem: if SRC_DIR is not a directory. For example, if SRC_DIR is a file. Then "$src"/*.txt would expand to that file's name plus .txt, which may not be correct. But the original code doesn't check for that. However, the problem statement doesn't mention that, so we don't need to handle that.

So the main fix is changing the for loop to iterate over the files correctly.

Therefore, the corrected code is:

#!/usr/bin/env bash
# Usage: backup.sh SRC_DIR DEST_DIR
src="$1"
dest="$2"

for f in "$src"/*.txt; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But wait, what if the DEST_DIR doesn't exist? The cp command would fail. But the problem statement doesn't mention that. So we don't need to handle that.

So the answer is the code above.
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