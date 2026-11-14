<think>
Okay, I need to write a Bash script that takes a directory as an argument. The script should process all regular files under that directory recursively. For each file, it needs to determine its extension based on the last dot in the filename. If there's no dot, the extension is (none). Then, it should count how many files have each extension and output lines with <extension> <count>, sorted by count descending and then extension ascending. Also, handle errors if DIR is missing or not a directory.

First, check if the argument is provided. If not, print error to stderr and exit 1. Also check if it's a directory. So, in the script, first check if $# -eq 0, then check if the DIR exists and is a directory.

Next, find all regular files recursively. Using find command with -type f. For each file, extract the extension.

How to extract the extension? For a filename, split on the last dot. For example, "file.tar.gz" becomes "gz", "file" becomes (none). So, using parameter expansion in bash. For a variable filename, we can do:

ext="${filename##*.}" 

But if the filename has no dot, then ext is the whole filename. So, for those cases, we need to check if ext is the same as the original filename. Wait, for example, if the filename is "file", then ${filename##*.} would be "file", which is the same as the original. So, in that case, we can check if the extension is the same as the original filename. If yes, then it's (none).

So, for each file, process:

filename=$(basename "$file")

then:

ext="${filename##*.}"

if [ "$ext" = "$filename" ]; then
    extension="none"
else
    extension="$ext"
fi

But wait, what if the filename is "file.tar.gz"? Then ext is "gz", which is correct. So that logic works.

Once we have the extension, we can count occurrences.

So, the plan is:

- Use find to get all regular files in DIR recursively.

- For each file, process its name to get extension.

- Use a associative array (declare -A) to count the extensions.

Once all files are processed, loop through the keys of the associative array, sort by count descending, then extension ascending.

Now, how to sort. The counts are stored in the array. For each key, we have the count. So, we can generate a list of keys and their counts, then sort.

In bash, to sort by count descending and then extension ascending, we can use sort with -k1, -k2.

But first, we need to create a list of extension and count. For example, for each extension, output the count and the extension.

So, for each extension in the array:

echo "${extension} ${count}"

Then, sort this list. The sort command can be used with:

sort -t ' ' -k2,2nr -k1,1

Wait, the first key is the count (second field), sorted numerically in reverse order (so highest first), then the extension (first field) sorted in ascending order.

So, the command would be:

sort -t ' ' -k2,2nr -k1,1

But how to generate the list. For the associative array, we can loop through the keys:

for ext in "${!count_ext[@]}"; do
    echo "${ext} ${count_ext[$ext]}"
done

But the order of the keys is not guaranteed. So, we need to process them all and then sort.

Putting it all together:

First, check the arguments:

if [ $# -ne 1 ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

Then, process files:

declare -A ext_count

find "$DIR" -type f | while read -r file; do
    filename=$(basename "$file")
    ext="${filename##*.}"
    if [ "$ext" = "$filename" ]; then
        ext="none"
    fi
    ext_count["$ext"]=$((ext_count["$ext"] + 1))
done

Then, generate the list and sort:

for ext in "${!ext_count[@]}"; do
    echo "${ext} ${ext_count[$ext]}"
done | sort -t ' ' -k2,2nr -k1,1

Wait, but the sort command's keys: the first key is the count (second field), sorted numerically in reverse (so highest first), then the extension (first field) sorted in ascending order.

Yes. So the sort command is correct.

But what about the case where the extension is "none"? The sort will handle it as a normal key.

Testing this logic.

Now, some edge cases:

- A file named "file" → extension "none".

- A file named "file.tar" → extension "tar".

- A file named "file.tar.gz" → extension "gz".

- A file with spaces in name, like "my file.txt" → basename is "my file.txt", ext is "txt".

Yes, the basename command handles spaces correctly.

Now, the find command: when using find with -type f, it will list all regular files, including those with spaces in names. The read -r file will read each line as a file path, which is correct.

But when using find, the file names are passed as arguments. So, for example, if a file is named "my file.txt", the find command will output "my file.txt", and the read command will capture that as the file variable.

Yes.

Now, the script:

Putting all together:

#!/bin/bash

if [ $# -ne 1 ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A ext_count

find "$DIR" -type f | while read -r file; do
    filename=$(basename "$file")
    ext="${filename##*.}"
    if [ "$ext" = "$filename" ]; then
        ext="none"
    fi
    ext_count["$ext"]=$((ext_count["$ext"] + 1))
done

for ext in "${!ext_count[@]}"; do
    echo "${ext} ${ext_count[$ext]}"
done | sort -t ' ' -k2,2nr -k1,1

But wait, the sort command's -k2,2nr means sort by the second field numerically, reverse. Then -k1,1 means sort by first field (extension) in default order (ascending).

Yes.

Testing this script.

Sample case:

DIR has files:

file1.txt
file2.txt
file3.jpg
file4
file5.tar.gz
file6.tar.gz
file7.tar.gz
file8.tar.gz
file9.tar.gz

Then, for extensions:

txt: 2
jpg: 1
none: 1 (file4)
tar.gz: 4 (file5-8, file9?)

Wait, for file5.tar.gz, the ext is "gz". So the count for gz is 4 (assuming 4 files with .tar.gz).

So the output should be:

gz 4
txt 2
jpg 1
none 1

sorted by count descending, then extension ascending.

So the script should output:

gz 4
none 1
jpg 1
txt 2 ?

Wait, no. Wait, the sort command is -k2,2nr -k1,1.

So first sort by count (second field) descending. So the first key is count, so 4, 2, 1, 1.

Then, for same counts, sort by extension (first field) ascending.

So for the same count (like 1 for jpg and none), the first field is 'jpg' and 'none'. Since 'none' comes after 'jpg' lexically, the order would be jpg, none?

Wait, no. The first key is the first field (extension), sorted ascending. So for the same count, the extensions are sorted in ascending order. So 'jpg' comes before 'none' (since 'none' starts with 'n', which is after 'j'). So the order would be:

gz 4
txt 2
jpg 1
none 1

Wait, no. The count for txt is 2, which is higher than 1. So the order is:

gz 4

then txt 2

then jpg 1 and none 1. Since jpg comes before none, the order is jpg, none.

So the output lines would be:

gz 4
txt 2
jpg 1
none 1

Which is correct.

So the script should handle that.

Another test case: if a file has multiple dots, like "data.tar.gz", the ext is "gz".

Another case: "data.tar.gz" → ext is "gz".

Now, what about a file named "data.tar.gz" and another named "data.tar.gz"?

The count for gz would be 2.

Now, the script should handle that.

Now, what about the case where the filename is ".hiddenfile"? The basename is ".hiddenfile", ext is "hiddenfile" (since the last dot is at the start). So the extension is "hiddenfile", which is correct.

Another case: "file.tar.gz" → ext is "gz".

So the code seems correct.

Potential issues:

- The 'find' command may have issues with filenames containing newlines. But assuming that filenames don't have newlines, which is standard.

- The 'read -r file' command reads each line as a file path. If the file names have spaces, it's handled correctly.

Now, the script should be written as a bash script, with shebang line.

So the code is as written above.
</think>

```bash
#!/bin/bash

if [ $# -ne 1 ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A ext_count

find "$DIR" -type f | while read -r file; do
    filename=$(basename "$file")
    ext="${filename##*.}"
    if [ "$ext" = "$filename" ]; then
        ext="none"
    fi
    ext_count["$ext"]=$((ext_count["$ext"] + 1))
done

for ext in "${!ext_count[@]}"; do
    echo "${ext} ${ext_count[$ext]}"
done | sort -t ' ' -k2,2nr -k1,1
```