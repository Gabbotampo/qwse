<think>
Okay, let's see. The user provided a Bash script that's supposed to copy .txt files from SRC_DIR to DEST_DIR with a .bak suffix. But it has some issues.

First, the problem mentions that it fails with filenames containing spaces. Oh right, because when using $(ls ...), if there are spaces in filenames, the for loop will split them incorrectly. So using a for loop with ls and splitting on whitespace is problematic.

Then, the script checks for .txt files in SRC_DIR, but not recursively. Wait, the original code uses $src/*.txt, which is correct for non-recursive. But the issue is with handling spaces.

Also, when there are no .txt files, it prints errors and exits with non-zero. But it should exit 0 if nothing is copied. So the script needs to check if any files were copied, and exit 0 if not.

Let me think about how to fix this.

First, to handle filenames with spaces, I should use a more robust way to loop through the files. Using a glob with a for loop in bash is better. Like for f in $src/*.txt; do ... done. Wait, but that might still split on spaces if the glob expands to multiple files. Wait, no, in bash, when you do for f in ...; do ... done, the glob expansion is done first. So if the glob is $src/*.txt, then the loop will iterate over each file, even if they have spaces. Wait, but if the glob expands to multiple files, like "file with space.txt", then the for loop would handle each as a separate element. Wait, no, the glob expansion would split into individual files, so the for loop would handle them correctly. Wait, maybe the original code was using ls, which would split the output into words, which is why it failed with spaces. So changing the loop to use a glob instead of ls would fix that.

So the original code uses for f in $(ls $src/*.txt); do ... done. That's bad because ls will split on newlines and spaces. So replacing that with for f in $src/*.txt; do ... done would be better. But wait, in bash, if you have for f in $src/*.txt; do ... done, then the glob expansion is done, and each file is a separate element. So that's better.

Another thing: the original code uses basename $f. But if the file is in a directory, basename would get the filename. But if the SRC_DIR is not the current directory, then the full path is needed. Wait, the code is using $f, which is the full path. So basename would get the filename. Then, the destination is $dest/$name.bak. So that's okay.

But what if there are no .txt files? Then the loop doesn't run. So the script would exit with 0? Or does it print errors?

Looking at the original code: if there are no .txt files, the for loop doesn't run. So the script would exit with 0? But the original script prints errors and exits with non-zero. Wait, the user says that when SRC_DIR has no .txt files, it prints errors and exits with non-zero. So that's a problem.

So how does the original code handle that? Let's see. The original code uses for f in $(ls $src/*.txt); do ... done. If there are no .txt files, then ls $src/*.txt would return nothing, and the for loop would not run. But the script doesn't check for that. So the script would exit with 0, but according to the user, it should exit 0 if nothing is copied. Wait, the user says that the original script prints errors and exits with non-zero when there are no .txt files. So that's a problem. So the original code must be printing errors when there are no .txt files.

Wait, how does that happen? Let me think. If there are no .txt files, then the command ls $src/*.txt would return nothing. So the for loop would have no elements. So the loop doesn't run. But the script doesn't check if any files were copied. So the script would exit with 0, but according to the user, the original script prints errors and exits with non-zero. So maybe the original code uses some other way to check.

Wait, maybe the original code uses a different approach. Let me recheck the original code.

Original code:

for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

If there are no .txt files, then the ls command would return nothing. So the for loop would have no elements. So the loop doesn't run. But the script doesn't check for that. So the script would exit with 0. But according to the user, when there are no .txt files, the script prints errors and exits with non-zero. So why?

Ah, maybe the original code uses a different approach. Wait, maybe the original code uses ls and then checks if there are any files. But in the original code, the for loop is using ls $src/*.txt, which could be empty. So if there are no .txt files, then the loop doesn't run, and the script exits 0. But the user says that the original script prints errors and exits with non-zero in that case. So that's a problem. So the original code must have an error when there are no .txt files.

Wait, maybe the original code uses a command like 'ls $src/*.txt' and if that returns nothing, then the for loop doesn't run. But the script doesn't check for that. So how does it print an error? Maybe the original code uses a different method. Wait, maybe the original code uses a command like 'cp' and if there are no files, it returns an error. But the original code is using the for loop. Let me think.

Wait, the original code is:

for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

If there are no .txt files, then the ls command would return nothing. So the for loop would have no elements. So the loop doesn't run. So the script would exit with 0. But according to the user, the original script prints errors and exits with non-zero. So this suggests that the original code is not handling that case. Therefore, the user says that the script should copy nothing and exit 0 when there are no .txt files. So the original code is wrong in that case.

So, the original code is failing in two ways:

1. When filenames have spaces, because of using ls in the for loop.

2. When there are no .txt files, the script exits with 0, but the user says it should print errors and exit with non-zero. Wait, no, the user says that the script should copy nothing and exit 0. So the original code is wrong in that case. Wait, the user says: when SRC_DIR has no .txt files, it prints errors and exits with non-zero status (it should copy nothing and exit 0). So the original code is printing errors and exiting with non-zero when there are no .txt files, but it should exit 0. So the original code is wrong.

So the problem is that the original code is not checking if any files were copied, and in the case of no .txt files, it's printing errors and exiting with non-zero.

So how does the original code do that?

Wait, perhaps the original code uses a command like 'ls $src/*.txt' and if there are no files, it returns an error. For example, if the command is 'ls $src/*.txt' and there are no files, then the exit code is 1. Then, the for loop would have no elements. But the script doesn't check if any files were copied, so it would exit 0. But the user says that the original code prints errors and exits with non-zero in that case. So maybe the original code has an error message when there are no .txt files.

Wait, maybe the original code checks if the list of files is empty. For example, if the code does something like:

if [ -z "$f" ]; then
    echo "No .txt files found"
    exit 1
fi

But that's not in the original code.

So the original code may not have that check. So the user says that in the original code, when there are no .txt files, it prints errors and exits with non-zero. So perhaps the original code is doing that.

But how?

Wait, maybe the original code is using 'ls $src/*.txt' and if there are no files, then the command returns an error. For example, if the directory is not found, or no files match. So the script would have an error. But the original code doesn't check for that. So the script would exit with 0, but perhaps the 'ls' command returns an error, which would make the script exit with non-zero?

Wait, no. The for loop is using the output of ls. If there are no files, then the ls command returns nothing, and the for loop doesn't run. The script would then exit with 0. But if the ls command returns an error (like if the directory doesn't exist), then the for loop would have no elements, and the script would exit with non-zero. But the user says that when there are no .txt files, the script prints errors and exits with non-zero. So maybe the original code is doing that.

But how? Let me think. For example, if the code is:

for f in $(ls $src/*.txt); do
    ...
done

If there are no .txt files, then the ls command would return nothing. So the for loop would not run. The script would exit with 0. But if the directory $src doesn't exist, then ls would return an error, and the script would exit with non-zero. But the user's problem says that when there are no .txt files, the script prints errors and exits with non-zero. So perhaps the original code is using a different approach. For example, perhaps the original code uses 'ls -1 $src/*.txt' and checks if there are any files. But in any case, the user says that the original code has that problem.

So, the original code's issues are:

1. Using ls in the for loop, which splits on spaces and newlines. So filenames with spaces would cause problems.

2. When there are no .txt files, the script may exit with non-zero, but should exit with 0.

So to fix the first issue, we need to use a more robust way to iterate over the files. Using a glob in the for loop is better. For example:

for f in $src/*.txt; do ... done

But in bash, this would expand to all .txt files in the src directory. So that's better. Also, using a glob is better for handling spaces.

The second issue is when there are no .txt files. The original code may exit with 0, but the user says that the original code prints errors and exits with non-zero. So perhaps the original code checks for that. But in the original code, the script doesn't do that. So perhaps the original code is using a different approach.

Wait, maybe the original code uses a command like:

if [ -z "$(ls -1 $src/*.txt)" ]; then
    echo "No .txt files found"
    exit 1
fi

But the original code doesn't have that. So the user says that the original code does that. So perhaps the original code is using a different approach. Maybe the original code is using a for loop and if there are no files, then the loop doesn't run, and the script exits with 0. But the user says that the original code prints errors and exits with non-zero. So perhaps the original code uses a command like 'ls' and checks if there are any files.

But the user says that the original script is failing in that case. So the fix is to make sure that when there are no .txt files, the script exits with 0.

So, the steps to fix:

1. Use a for loop with a glob to handle filenames with spaces.

2. Check if any files were copied, and exit 0 if none were copied.

So, the original code may not have a check for that. So in the new code, we need to make sure that if no files are copied, the script exits 0.

How to do that?

We can have a flag that is set if any files are copied. Then, after the loop, check if the flag is set. If not, exit 0.

So, for example:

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

But wait, the original code may have an error when there are no .txt files. So the original code may have printed an error message and exited with non-zero. So the user says that it should exit with 0 in that case.

So, the new code should not print any error messages when there are no .txt files. So the original code's error message is part of the problem.

So the original code may be doing something like:

for f in $(ls $src/*.txt); do
    ...
done

But if there are no .txt files, then the for loop doesn't run. But the script may have an error message if the ls command returns an error. For example, if the directory is not found. But the user says that when there are no .txt files, the script prints errors and exits with non-zero. So perhaps the original code is doing that.

But how?

Maybe the original code is using a command like:

if [ -z "$f" ]; then
    echo "No .txt files found"
    exit 1
fi

But that's not in the original code.

Alternatively, maybe the original code uses a command like 'ls $src/*.txt' and if there are no files, then the ls command returns an error, which the script then checks.

But the original code doesn't have that.

So, perhaps the original code is not handling that case. So the user says that the original code prints errors and exits with non-zero when there are no .txt files. So the fix is to make sure that when there are no .txt files, the script exits with 0.

So, in the new code, we need to check if any files were copied. If none were copied, exit 0.

Putting it all together:

The new code should:

- Use a for loop with a glob to handle filenames with spaces.

- Check for each file in the directory, and copy it.

- Use a flag to track if any files were copied.

- If no files were copied, exit 0.

So, the code would be:

#!/bin/bash
src="$1"
dest="$2"

copied=0

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
        copied=1
    fi
done

if [ $copied -eq 0 ]; then
    exit 0
fi

But wait, what if the directory src doesn't exist? Or if there are no .txt files? The code would check for each file in the src directory. If there are no .txt files, then the loop doesn't run, and copied remains 0. So the script exits 0, which is correct.

But the original code may have printed an error when there are no .txt files, but the user says that it should exit 0. So this code would fix that.

Also, using double quotes around variables to prevent issues with spaces.

Another thing: the original code uses 'basename $f' which may not be necessary. For example, if the file is in a directory, but the loop is over the full path. So basename would get the filename. But when we copy, we need to construct the destination path. So the code is correct.

But using basename is okay.

Another thing: the original code uses 'cp $f $dest/$name.bak'. But if the destination directory doesn't exist, cp would fail. So perhaps the script should check that the destination directory exists. But the user's problem doesn't mention that. So we can assume that DEST_DIR exists.

So, the new code should handle filenames with spaces, and exit 0 when no files are copied.

So the final code would be:

#!/bin/bash
src="$1"
dest="$2"

copied=0

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
        copied=1
    fi
done

if [ $copied -eq 0 ]; then
    exit 0
fi

Wait, but what if the loop runs but there are no files? Like, if the src directory has some files but they are not .txt. Then the loop would not run. But the code would exit 0. But that's correct.

So this code should handle the cases.

Another thing: the original code uses 'ls $src/*.txt', which could have multiple files. Using the glob in the for loop is better.

So this should fix the issues.

Another thing: the original code may have a problem with the 'ls' command. For example, if there are no .txt files, then the ls command returns nothing, and the for loop doesn't run. But the script would exit 0, which is correct.

So this code should be correct.
</think>

```bash
#!/bin/bash
src="$1"
dest="$2"

copied=0

for f in "$src"/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
        copied=1
    fi
done

if [ $copied -eq 0 ]; then
    exit 0
fi
```