<think>
Okay, I need to write a Bash script that takes a directory as an argument and counts the file extensions in that directory recursively. Let's think about the steps required.

First, check if the DIR argument is provided and is a valid directory. If not, print an error and exit with code 1. So, in the script, I'll start by checking $1. If it's not a directory, use the -d test.

Next, process all files in DIR recursively. For each file, determine its extension. The extension is the part after the last dot. If there's no dot, it's (none). So, for a filename like "file.tar.gz", the extension is "gz". For "file", it's (none).

How to extract the extension? Using basename with a dot as a separator. Maybe using parameter expansion. For a filename, we can do ${filename##*.}, which gives the part after the last dot. But if there's no dot, it will return the entire filename. So, for files with no dot, we need to check that.

So, for each file in the directory, we can do something like:

filename=$(basename "$file")
ext=${filename##*.}
if [ -z "$ext" ]; then
    ext=(none)
fi

Wait, but if the filename is "file.tar.gz", the ext would be "gz". If the filename is "file", then ext is "file", so we need to check if the ext is empty. Wait, no. If the filename has no dot, then ${filename##*.} would be the entire filename. So, for example, if the filename is "file", then ext is "file". So, the check for (none) should be when the filename has no dot. So, how to check that?

We can check if the filename contains a dot. If not, then the extension is (none). So, using [[ $filename == *.* ]] to check if there's at least one dot.

So, for each file:

filename=$(basename "$file")
if [[ $filename == *.* ]]; then
    ext=${filename##*.}
else
    ext=(none)
fi

Then, count how many times each extension appears.

We can use a associative array in Bash to count the extensions. Initialize a declare -A counts.

Then, loop through all files in DIR recursively. Using find command with -type f to get regular files.

So, the find command would be:

find "$DIR" -type f -exec bash -c '...' \;

But perhaps better to use find with -exec to process each file. Or use a while loop with find.

Alternatively, using find to list all files, then process each one.

So, the script outline:

Check DIR exists and is a directory.

Then:

declare -A counts

find "$DIR" -type f | while read -r file; do
    filename=$(basename "$file")
    if [[ $filename == *.* ]]; then
        ext=${filename##*.}
    else
        ext=none
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

Then, after processing all files, output the counts.

Now, sort by count descending, then by extension ascending.

For the output, we can loop through the keys of the counts array, sort them.

First, get all the extensions, then sort.

In Bash, to sort the keys of an associative array, we can do:

for ext in "${!counts[@]}"; do ... done

Then, sort by count descending, then by extension ascending.

So, we can use sort with custom sort keys.

First, create a list of lines with extension and count, then sort.

So, for each ext in the counts:

echo "$ext ${counts[$ext]}"

Then, sort with:

sort -t' ' -k2,2nr -k1,1

The -t' ' sets the field separator as space. -k2,2nr sorts by the second field (count) numerically in reverse order. -k1,1 sorts by the first field (extension) in ascending order.

So, the script would generate the lines, then sort them.

Putting it all together:

Check for DIR:

if [ ! -d "$1" ]; then
    echo "Error: $1 is not a directory" >&2
    exit 1
fi

Then process the files.

Now, handling filenames with spaces. Since find with -print uses the default behavior, which handles spaces in filenames. So using read -r file in the while loop should handle that.

Now, testing for the case where the filename has multiple dots, like "data.tar.gz", which should get "gz" as the extension.

Now, the code:

#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f | while read -r file; do
    filename=$(basename "$file")
    if [[ $filename == *.* ]]; then
        ext=${filename##*.}
    else
        ext=none
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t' ' -k2,2nr -k1,1

Wait, but the for loop for ext in "${!counts[@]}" would iterate over all keys. Then, for each, echo the ext and count.

Then, pipe that to sort.

Testing this script.

Test case 1: DIR has files with various extensions.

For example, if there are 3 .txt files, 2 .log, and 1 .none, and one file with no extension.

The output should be:

txt 3
log 2
none 1

But sorted by count descending, then extension ascending.

Another test case: if there's a file named "file.tar.gz", the extension is "gz".

Edge case: file with no extension, like "file" → counted under (none).

Another edge case: file with multiple dots, like "a.b.c" → extension is "c".

Now, the script uses the basename of the file, which is correct.

Now, the code should handle that.

Now, the code uses the find command to list all regular files, then processes each.

Now, the code should handle filenames with spaces.

Now, the script is written.

Now, check for the case where the DIR is not provided. For example, if the user runs the script without arguments.

In the script, DIR is "$1", so if no argument, DIR is empty. Then, [ ! -d "$DIR" ] would check if empty is a directory, which it's not. So the script would print an error.

Now, the script is complete.

Now, write the code as a Bash script, with the shebang line.

So, the final code:

#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f | while read -r file; do
    filename=$(basename "$file")
    if [[ $filename == *.* ]]; then
        ext=${filename##*.}
    else
        ext=none
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t' ' -k2,2nr -k1,1

Now, test the code.

Another thing to consider: the 'find' command may output the file paths, but the basename is used, which is correct.

Yes.

Now, the code should work.
</think>

```bash
#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f | while read -r file; do
    filename=$(basename "$file")
    if [[ $filename == *.* ]]; then
        ext=${filename##*.}
    else
        ext=none
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t' ' -k2,2nr -k1,1
```