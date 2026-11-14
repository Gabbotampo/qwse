<think>
Okay, let's see. The user's Bash script is supposed to copy .txt files from SRC_DIR to DEST_DIR with a .bak suffix. But it's failing with spaces in filenames and also exits with an error when there are no .txt files.

First, the problem with spaces. The original script uses a for loop with $(ls $src/*.txt). If there are spaces in filenames, the ls command will split them into multiple arguments, but the for loop will treat each as a separate item. Wait, no, actually, when using for f in $(...), it splits on whitespace. So if a filename has a space, it would split into multiple variables, which is wrong. So that's a problem.

So, to handle filenames with spaces, we should use a different approach. Like using a glob with a for loop that properly handles each file. Maybe using a nullglob or using a while read loop with find.

Another issue is when there are no .txt files. The script currently prints errors and exits with non-zero. But the user says it should copy nothing and exit 0. So, the script needs to check if there are any files to copy, and if not, exit 0.

Let me think about the original script. The for loop is over $(ls $src/*.txt). If there are no .txt files, then the ls would return nothing, and the for loop would not run. But in that case, the script would exit 0? Wait, no. Because if there are no .txt files, the for loop doesn't run, and the script just exits. But the original script might be printing errors. Wait, the original script doesn't have any error checking. Wait, the user says that when SRC_DIR has no .txt files, it prints errors and exits with non-zero. So maybe the original script is doing something like checking if the files exist, but maybe not.

Wait, let's look at the original code:

for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

If there are no .txt files, then the ls command would return nothing, so the for loop doesn't run. But the script doesn't print any error. Wait, but maybe the user's script is doing something else. Wait, maybe the original script is using ls and if there are no files, then the for loop doesn't run, but the script exits 0. But the user says that in that case, it prints errors and exits with non-zero. So perhaps the original script is using something like checking if the files exist, but maybe not. Or maybe the user's original script is using a different approach.

Wait, the user says that the original script fails with file names containing spaces. So the first problem is that the for loop is using command substitution, which splits on whitespace. So if a file has a space, like "file with space.txt", then ls would list it as one entry, but the for loop would split it into two variables, which would cause errors.

So, to fix that, we need to iterate over the files correctly. One way is to use a glob with a for loop that handles filenames with spaces. For example, using a for loop with a glob pattern, like for f in $src/*.txt; do ... done. But that's the same as the original code. Wait, the original code uses for f in $(ls ...), which is different. So the original code is using ls to list the files and then splitting them. So for example, if there are multiple files, the ls would output them, and the for loop would split them into variables. But if a filename has a space, that would split into multiple variables, leading to incorrect handling.

So the correct approach is to use a glob in the for loop. Like for f in $src/*.txt; do ... done. But that would still split on whitespace. Wait, no. The for loop with globbing would expand the pattern, and each file is a separate element. So for example, if the pattern matches multiple files, the for loop would iterate over each file. But if the filenames have spaces, that's handled correctly because the glob expansion would take care of it. So the original script's for loop is using command substitution with ls, which is splitting the output into words, which is the problem.

So the fix is to change the for loop to iterate over the files directly using a glob. So replacing the for f in $(ls ...) with for f in $src/*.txt; do ... done. But then, we also need to check if there are any files. Because if there are no .txt files, then the for loop doesn't run. But the original script might have printed an error. So maybe the original script is checking if the files exist, but in the original code, there's no error checking.

Wait, the user says that when there are no .txt files, the original script prints errors and exits with non-zero. So perhaps the original code is using something like checking if the list of files is empty. But in the original code, the for loop would not run, and the script would exit 0. So the user's original code is not handling that case correctly. So the script should exit 0 when there are no .txt files.

So, the original code's problem is:

1. Using ls and splitting into words, which fails with spaces.
2. When there are no .txt files, it exits 0, but according to the user, it should exit 0. Wait, maybe the user's original code is doing something else. Wait, the user says that the original script prints errors and exits with non-zero status when there are no .txt files. So how is that happening?

Let me think. Suppose the original code is:

for f in $(ls $src/*.txt); do
    ...
done

If there are no .txt files, then the ls command would return nothing, so the for loop doesn't run. But the script would exit 0. Unless there's some error in the ls command. Wait, if the directory doesn't exist, then ls would return an error. But the user's case is when SRC_DIR has no .txt files. So in that case, the ls command would return nothing, and the for loop would not run. So the script would exit 0. But according to the user, the original script prints errors and exits with non-zero. So maybe the original code is using something like checking if the list is empty. For example, maybe the original code is using a check like:

if [ -z "$f" ]; then
    echo "No files found"
    exit 1
fi

But that's not in the original code. So perhaps the original code is not handling that case, and the user is saying that the original code does that. So maybe the original code is using a different approach.

Alternatively, maybe the original code is using a command like ls $src/*.txt and if there are no files, then the list is empty, and the for loop doesn't run. But the script is not exiting with 0. Wait, maybe the original code is using a command like:

for f in $(ls $src/*.txt); do
    ...
done

If there are no .txt files, then the list is empty, so the for loop doesn't run. But the script proceeds to exit 0. But the user says that in that case, the script prints errors and exits with non-zero. So maybe the original code is using something like:

if [ -z "$(ls -1 $src/*.txt)" ]; then
    echo "No .txt files found"
    exit 1
fi

But that's not in the original code. So perhaps the original code is not handling that case. So the user's original code is not doing that, but the user says that the original script does that. So maybe the original code is using some other method.

Wait, the user says that the original script fails with file or directory names containing spaces. So the first problem is the use of ls and splitting into words. The second problem is when there are no .txt files, the script prints errors and exits with non-zero. So perhaps the original script is using a command like:

if [ -z "$(ls -1 $src/*.txt)" ]; then
    echo "No .txt files found"
    exit 1
fi

But that's not in the original code. So maybe the user's original code is missing that check. Let me re-examine the original code.

Original code:

src=$1
dest=$2
for f in $(ls $src/*.txt); do
    name=$(basename $f)
    cp $f $dest/$name.bak
done

So, if there are no .txt files, then the ls command returns nothing, and the for loop doesn't run. The script then exits 0. But according to the user, the original script prints errors and exits with non-zero. So why is that happening?

Ah, maybe the original code uses the ls command and if there are no files, then the ls command returns an error. For example, if the directory doesn't exist, but in the case of no files, the ls command returns nothing. So the for loop doesn't run, and the script exits 0. Unless there's an error in the ls command. So maybe the original code is not handling that case. Therefore, the user's original code is not doing that, but the user says that it does. So perhaps there's a mistake in the original code.

Alternatively, maybe the original code is using a different approach. For example, maybe the original code is using a command like:

if [ -z "$src" ] || [ -z "$dest" ]; then
    echo "Usage: backup.sh SRC_DIR DEST_DIR"
    exit 1
fi

But that's not in the original code. So perhaps the user's original code is not handling the case where there are no .txt files, and the script exits 0. But according to the user, the original script prints errors and exits with non-zero. So there's a contradiction here. Maybe the user's original code is using a different approach, like checking if the list is empty.

Alternatively, perhaps the original code is using a command like:

if [ -n "$(ls -1 $src/*.txt)" ]; then
    for f in $(ls -1 $src/*.txt); do
        ...
    done
else
    echo "No .txt files found"
    exit 1
fi

But that's not in the original code. So the user's original code is missing that check, but the user says that it does. So perhaps the user's original code is different.

In any case, the user says that the original script fails with spaces in filenames and also exits with error when there are no .txt files. So the script needs to be fixed.

So to address the first issue: using ls and splitting into words. The correct approach is to use a glob in the for loop. So changing the for loop to:

for f in $src/*.txt; do
    ...
done

But that would still split on whitespace. Wait, no. The for loop with a glob pattern expands to all the matching files. So if there are spaces in the filenames, the for loop would iterate over each file correctly. For example, if the pattern matches "file with space.txt", then the for loop would process it as one file. So using the glob in the for loop is better than using ls and splitting.

So the original code's for loop is using ls, which splits into words. So changing that to a glob is better.

Another thing is that the original code uses basename $f, which is okay. But when using the glob, the $f would be the full path. So for example, if the src is /home/user/docs, and the file is "file with space.txt", then $f would be /home/user/docs/file with space.txt. Then basename would be "file with space.txt", which is correct.

But the original code uses ls $src/*.txt, which would list the files, and then the for loop splits them. So if a file has a space, the ls would output it as one entry, but the for loop would split it into multiple variables, which would cause the code to process each part as a separate file. Which is wrong.

So the first fix is to change the for loop to iterate over the files directly with a glob.

Now, for the second issue: when there are no .txt files, the script should exit 0, but the original script prints errors and exits with non-zero. So how to fix that.

The original code's for loop would not run if there are no .txt files. So the script would not do anything. But according to the user, the original script prints errors and exits with non-zero. So maybe the original code is using something like:

if [ -z "$f" ]; then
    echo "No .txt files found"
    exit 1
fi

But that's not in the original code. So perhaps the original code is using a different approach. For example, maybe the original code is using a command like:

if [ -z "$(ls -1 $src/*.txt)" ]; then
    echo "No .txt files found"
    exit 1
fi

But that's not in the original code. So the original code may not have that check. Therefore, the user's original code is not doing that, but the user says it does. So perhaps the user's original code is using a different approach. For example, maybe the original code is using a command like:

for f in $(ls $src/*.txt); do
    ...
done

If there are no .txt files, then the ls command returns nothing, and the for loop doesn't run. Then, the script would exit 0. But the user says that the original script prints errors and exits with non-zero. So perhaps the original code is using a check like:

if [ ! -e "$src" ]; then
    echo "Directory not found"
    exit 1
fi

But that's not in the original code. So the user's original code may not have that check, but the user says that the script does.

In any case, the user's original code needs to be fixed to handle spaces and also exit 0 when there are no .txt files.

So, to fix the space issue, replace the for loop with a glob.

Then, to handle the case when there are no .txt files, we can check if the glob expands to any files. If not, then exit 0.

So, the code can be modified as follows:

src=$1
dest=$2

# Check if SRC_DIR and DEST_DIR are provided
if [ -z "$src" ] || [ -z "$dest" ]; then
    echo "Usage: backup.sh SRC_DIR DEST_DIR"
    exit 1
fi

# Check if SRC_DIR exists
if [ ! -d "$src" ]; then
    echo "SRC_DIR $src does not exist"
    exit 1
fi

# Check if DEST_DIR exists, create if not
mkdir -p "$dest"

# Find all .txt files in SRC_DIR
txt_files=($src/*.txt)

# If no .txt files, exit 0
if [ ${#txt_files[@]} -eq 0 ]; then
    exit 0
fi

for f in "${txt_files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

Wait, but the original code may not have the checks for SRC_DIR and DEST_DIR. But the user's problem is about handling spaces and the exit status when there are no .txt files.

So, the main fixes are:

1. Use a glob in the for loop to handle filenames with spaces.
2. Check if there are any .txt files. If not, exit 0.

So, the original code's for loop is using ls and splitting into words. Changing that to using a glob in the for loop.

Another thing: using a glob in the for loop, like for f in $src/*.txt; do ... done. But that would split on whitespace. So if the files are in the current directory, that's okay. But the original code uses ls and splits into words. So the code should be changed to for f in $src/*.txt; do ... done.

But also, to avoid issues with spaces, using a glob is better.

So the fixed code would be:

src=$1
dest=$2

for f in $src/*.txt; do
    if [ -f "$f" ]; then
        name=$(basename "$f")
        cp "$f" "$dest/$name.bak"
    fi
done

But even that may not handle the case when there are no .txt files. Because if there are no .txt files, the for loop doesn't run, and the script exits 0. Which is correct. But the user says that the original script prints errors and exits with non-zero when there are no .txt files. So perhaps the original code is using a check like:

if [ -z "$f" ]; then
    echo "No .txt files found"
    exit 1
fi

But that's not in the original code. So the user's original code may not have that check, and the user says that the script does. So perhaps the user's original code has a different approach.

So, to make sure that when there are no .txt files, the script exits 0, the code should check if there are any .txt files. So the code can be modified to:

src=$1
dest=$2

# Check if SRC_DIR and DEST_DIR are provided
if [ -z "$src" ] || [ -z "$dest" ]; then
    echo "Usage: backup.sh SRC_DIR DEST_DIR"
    exit 1
fi

# Check if SRC_DIR exists
if [ ! -d "$src" ]; then
    echo "SRC_DIR $src does not exist"
    exit 1
fi

# Check if DEST_DIR exists, create if not
mkdir -p "$dest"

# Find all .txt files in SRC_DIR
txt_files=($src/*.txt)

# If no .txt files, exit 0
if [ ${#txt_files[@]} -eq 0 ]; then
    exit 0
fi

for f in "${txt_files[@]}"; do
    name=$(basename "$f")
    cp "$f" "$dest/$name.bak"
done

But this code would handle the case where there are no .txt files, and exit 0. Also, using the array to store the files and check if it's empty.

But the original code may not have these checks, but the user says that the original script prints errors and exits with non-zero when there are no .txt files. So perhaps the original code is using a check like:

if [ -z "$txt_files" ]; then
    echo "No .txt files found"
    exit 1
fi

But the user's original code may have that.

In any case, the main issues are:

- Using ls and splitting into words, which fails with spaces.
- Exiting with non-zero when there are no .txt files.

So, to fix the first issue, replace the for loop with a glob.

To fix the second issue, check if there are any files and exit 0 if not.

So