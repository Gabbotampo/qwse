<think>
Okay, I need to write a Bash script that takes a directory as an argument and counts the file extensions in that directory recursively. Let me think about how to approach this.

First, the script should check if the provided DIR is a valid directory. If not, it should print an error to stderr and exit with code 1. So I'll start by checking if the argument is given. Then, check if it's a directory using the -d test.

Next, I need to find all regular files under DIR recursively. Using find command with -type f to get all files. Then, for each file, extract the extension.

The extension is the part after the last dot. If there's no dot, it's (none). So for each file name, I need to process it. Let's think about how to get the extension. Maybe using basename to get the filename, then using parameter expansion in Bash.

For example, for a filename like "example.tar.gz", the extension is "gz". For "data.txt", it's "txt". For "image", it's (none). So the approach would be: take the filename, split on the last dot.

In Bash, to get the part after the last dot, I can use ${var##*.} which gives the substring after the last dot. But if there's no dot, then it's the entire string. So that's perfect. But then, I need to make sure that if the extension is empty, it's considered as (none). Wait, no. For example, if the filename is "file", then ${var##*.} would be "file", which is the entire name. So in that case, the extension is (none). So maybe check if the extension is empty? Or maybe the extension is the part after the last dot, and if there's no dot, then it's (none).

Wait, the problem says: "the text after the last dot of the file name, converted to lowercase; files whose name has no dot are counted under (none)". So for example, "file" has no dot, so extension is (none). For "file.tar", the extension is "tar". For "file.tar.gz", it's "gz".

So, for each file, get the extension as follows: take the filename, split on the last dot, then take the part after. If that part is empty, then it's (none). Wait, no. Wait, if the filename is "file.tar", then the part after last dot is "tar". If the filename is "file", then the part after last dot is "file", which is the entire name. So in that case, the extension is (none). So how to determine that.

Wait, maybe the extension is the part after the last dot. So if the filename has at least one dot, then the extension is that part. Otherwise, it's (none). So for example, "file" → (none), "file.tar" → tar, "file.tar.gz" → gz.

So the way to get the extension is:

basename $file | awk -F. '{print (NF>1 ? $NF : "(none)")}'

Wait, but maybe using Bash's parameter expansion. For example:

filename=$(basename "$file")
ext="${filename##*.}"
if [[ "$ext" == "$filename" ]]; then
    ext="(none)"
fi

But that would work. Because if the filename has no dot, then the part after the last dot is the entire filename, so we replace it with (none). But wait, if the filename is "file.tar", then the ext is "tar", which is correct. If the filename is "file.tar.gz", then ext is "gz".

So that's the way to get the extension.

Once I have the extension, I need to count how many times each extension occurs.

So I can use a associative array in Bash to count the occurrences. Or maybe use sort and uniq with some processing.

But for the script, perhaps using a while loop with find, processing each file, and updating the counts.

So here's the plan:

1. Check that DIR is provided and is a directory. If not, error and exit.

2. Use find to get all regular files under DIR recursively.

3. For each file, process its name to get the extension.

4. Count each extension.

5. After counting, output each line as <extension> <count>, sorted by count descending, then extension ascending.

Now, how to process the files.

Let me think about using find with -type f to get all files.

Then, for each file, extract the extension.

Let's write that in a loop.

In Bash, perhaps:

find "$DIR" -type f | while read -r file; do
    # process file
done

But when using find with -print, the filenames are passed as arguments. However, if filenames have spaces, the read command will handle them correctly if using -r.

But in the loop, for each file, we need to get its basename.

So inside the loop:

filename=$(basename "$file")

Then, process the filename to get the extension.

So:

ext="${filename##*.}"
if [[ "$ext" == "$filename" ]]; then
    ext="(none)"
fi

Then, we can increment the count for that extension.

So, in Bash, we can use an associative array for counts. For that, we need to declare declare -A counts.

So putting it all together:

declare -A counts

find "$DIR" -type f | while read -r file; do
    filename=$(basename "$file")
    ext="${filename##*.}"
    if [[ "$ext" == "$filename" ]]; then
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

Then, after processing all files, we need to output the counts.

But how to sort them by count descending, then extension ascending.

So, for each key in the counts array, we need to print the key and the value.

Then, sort by count descending, then by extension ascending.

In Bash, we can use a loop to generate the lines, then sort them.

So:

for ext in "${!counts[@]}"; do
    echo "${ext} ${counts[$ext]}"
done | sort -t' ' -k2,2nr -k1,1

Wait, the sort command: -k2,2nr means sort by the second field numerically in reverse order (so highest first), then -k1,1 means sort by the first field in ascending order.

Yes. So that would sort by count descending, then extension ascending.

But the keys in the associative array are the extensions, including (none).

So that's the plan.

Putting all together.

Now, the script steps:

Check if the argument is given. So:

if [ -z "$1" ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

Check if it's a directory:

if [ ! -d "$1" ]; then
    echo "Error: '$1' is not a directory" >&2
    exit 1
fi

Then, process the files.

But what about the case where the directory is a symlink? Well, the problem says to check if DIR is a directory. So the -d test should handle that.

Now, the code:

#!/bin/bash

DIR="$1"

if [ -z "$DIR" ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

if [ ! -d "$DIR" ]; then
    echo "Error: '$DIR' is not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f | while read -r file; do
    filename=$(basename "$file")
    ext="${filename##*.}"
    if [[ "$ext" == "$filename" ]]; to check if the extension is (none)
    then
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t' ' -k2,2nr -k1,1

Wait, but in the if condition, the code is:

if [[ "$ext" == "$filename" ]]; then

But the ext is the part after the last dot. So, for example, if the filename is "file", then the ext is "file", which equals the filename. So we set ext to (none). That's correct.

But wait, what if the filename is "file.tar"? Then, the ext is "tar", which is not equal to the filename "file.tar", so the condition is false, and the ext remains "tar".

Yes. So that's correct.

Now, testing this code.

But wait, the code uses the variable 'filename' which is the basename of the file. So for example, if the file is "dir/file.txt", the basename is "file.txt", which is correct.

Now, what about files with spaces in their names? For example, "file with space.txt". The basename would be "file with space.txt", and the ext would be "txt". So that's handled correctly.

Now, the code.

But in the loop, the 'read -r file' will read the entire filename, including spaces. So that's correct.

Now, what about the case where the file is in a directory with spaces? For example, "dir with space/file.txt" — the find command will output the full path, and the basename is "file.txt".

Yes.

Now, the code seems correct.

Testing edge cases:

Case 1: DIR is a directory with no files. Then, output is nothing.

Case 2: DIR has a file with no extension. Then, counted under (none).

Case 3: multiple files with same extension. Counts are correct.

Now, the code should handle all that.

Now, the code as a script.

Putting it all together:

The script must be written in a single fenced code block.

So, the code:

#!/bin/bash

DIR="$1"

if [ -z "$DIR" ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

if [ ! -d "$DIR" ]; then
    echo "Error: '$DIR' is not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f | while read -r file; do
    filename=$(basename "$file")
    ext="${filename##*.}"
    if [[ "$ext" == "$filename" ]]; then
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t' ' -k2,2nr -k1,1

Wait, but in the 'if' condition, the code is:

if [[ "$ext" == "$filename" ]]; then ... fi

But in the code, the variable 'ext' is the part after the last dot. So, for example, if the filename is "file.tar", then the ext is "tar", which is not equal to the filename "file.tar", so the condition is false. So the code is correct.

But wait, what if the filename is "file.tar.gz"? Then, the ext is "gz", which is not equal to the filename. So the code is correct.

Another case: filename is "file.tar.gz", ext is "gz".

But if the filename is "file.tar", then ext is "tar".

So the code is correct.

Now, the code should work.

Now, let's test the code.

For example, suppose the directory has:

file1.txt
file2.txt
file3.tar
file4
file5.gz

Then, the counts would be:

txt: 2
tar: 1
gz: 1
none: 1

The output should be sorted by count descending, then extension ascending.

So:

txt 2
tar 1
gz 1
none 1

Wait, no. The count for tar is 1, same as gz. So the order between them is by extension ascending. So tar comes before gz, since 'tar' is lex smaller than 'gz'? Wait, no. Wait, the sort is by extension ascending. So for same counts, the extensions are sorted in ascending order.

So, for the extensions 'tar' and 'gz', 'gz' comes before 'tar' lexically. Wait, no. 'gz' is 'g' followed by 'z', and 'tar' is 't' followed by 'ar'. So 'gz' is lex smaller than 'tar'. So in the output, the order would be:

txt 2
gz 1
tar 1
none 1

Wait, no. Because the sort command is:

sort -t' ' -k2,2nr -k1,1

So the primary key is the count (descending), then the extension (ascending).

So for two entries with same count, the extensions are sorted in ascending order. So 'gz' comes before 'tar', since 'gz' is lex smaller than 'tar'.

But in the example, the counts for tar and gz are both 1. So the order would be:

gz 1
tar 1
none 1

Wait, but the 'none' is also counted. So the code would output:

txt 2
gz 1
tar 1
none 1

Wait, no. The 'none' is an extension. So in the example, the code would have:

count for 'txt' is 2, then for 'gz' and 'tar' and 'none' each 1. So the lines would be:

txt 2
gz 1
tar 1
none 1

But wait, the 'none' is the extension for the file 'file4'.

So the code would output those lines sorted by count descending, then extension ascending.

So the order between 'gz' and 'tar' is determined by the extension's lex order. Since 'gz' comes before 'tar' lexically, the output would have 'gz' before 'tar'.

But the code's sort command is:

sort -t' ' -k2,2nr -k1,1

So the -k1,1 is the second key. So the extensions are sorted in ascending order.

Yes.

So the code should handle that.

Thus, the script seems correct.

Now, the code needs to be written in a single code block.

So the final code is as written above.
</think>

```bash
#!/bin/bash

DIR="$1"

if [ -z "$DIR" ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

if [ ! -d "$DIR" ]; then
    echo "Error: '$DIR' is not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f | while read -r file; do
    filename=$(basename "$file")
    ext="${filename##*.}"
    if [[ "$ext" == "$filename" ]]; then
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t' ' -k2,2nr -k1,1
```