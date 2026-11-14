<think>
Okay, I need to write a Bash script that takes a directory as an argument and counts the file extensions in that directory recursively. Let's break down the requirements.

First, the script should check if the provided DIR is a valid directory. If not, it should print an error to stderr and exit with code 1. So I'll start by checking if the argument exists and is a directory using `-d` test.

Next, for all regular files under DIR (recursively), I need to process each file's name to find the extension. The extension is the part after the last dot. If there's no dot, it goes under (none). Also, file names may have spaces, so I need to handle that correctly.

How to extract the extension? For each file name, I can use parameter expansion. For example, using ${filename##*.} to get the part after the last dot. But if there's no dot, this would return the entire filename. So I need to check if there's a dot in the filename.

So, for each file, I'll do something like:

filename=$(basename "$file")
if [[ "$filename" == *.* ]]; then
    ext="${filename##*.}"
else
    ext="(none)"
fi

But I need to make sure that the filename is processed correctly, even with spaces. Using basename might help, but when using find, the filenames are passed as arguments, so maybe using find with -print0 and then processing with while read -d '' would handle spaces.

So the plan is:

1. Check DIR is a directory.
2. Use find to list all regular files in DIR recursively.
3. For each file, get the base name.
4. Determine the extension.
5. Count occurrences of each extension.
6. Sort by count descending, then extension ascending.
7. Print each line as <extension> <count>.

Now, how to count. I can use a associative array in bash to count the extensions.

Initialize an empty associative array. For each file, process the extension and increment the count.

Then, after processing all files, iterate through the array sorted by count descending and then extension ascending.

For sorting, first sort by count in reverse order, then by extension in ascending order.

In bash, to sort, we can use:

for ext in "${!count[@]}"; do
    echo "${count[$ext]} $ext"
done | sort -k1,1nr -k2

Wait, the first key is the count (numeric), then the extension (string). So the sort command would be -k1,1nr (reverse numeric) and -k2 (ascending string).

Now, putting it all together.

First, check the argument:

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

Then, use find to process all regular files:

find "$1" -type f -print0 | while read -d '' file; do
    # process each file
done

Inside the loop, get the base name:

filename=$(basename "$file")

Then determine extension:

if [[ "$filename" == *.* ]]; then
    ext="${filename##*.}"
else
    ext="(none)"
fi

Then increment the count in the associative array.

Now, in bash, declare -A counts.

So:

declare -A counts

Then, for each ext, counts[$ext]=$((counts[$ext]+1))

Once all files are processed, loop through the counts array.

Now, the output:

for ext in "${!counts[@]}"; do
    echo "${counts[$ext]} $ext"
done | sort -k1,1nr -k2

But wait, the sort command needs to sort by count descending, then extension ascending. The first key is count (numeric), so -k1,1nr (reverse numeric), then -k2 (string ascending).

But the output lines are "count extension", so the first field is count, second is extension.

So the sort command is correct.

Now, putting all together.

Potential issues:

- Handling filenames with spaces in find. Using -print0 and read -d '' is correct.

- The base name is correctly obtained with basename.

- The extension is correctly determined.

Now, testing edge cases.

Test case 1: a file with no extension, like "test" → (none).

Test case 2: a file with multiple dots, like "data.file.txt" → ext is "txt".

Test case 3: files with spaces in name, like "file name.txt" → ext is txt.

Another edge case: DIR is a valid directory, but has no files. Then output is (none) 0?

Yes. Because if there are no files, the counts array is empty. So the loop would not run, and nothing is printed. But according to the problem statement, it should print for every extension found. If no files, then no extensions, so nothing is printed.

Another case: multiple files with same extension.

Now, code:

#!/bin/bash

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

declare -A counts

find "$1" -type f -print0 | while read -d '' file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; then
        ext="${filename##*.}"
    else
        ext="(none)"
    fi
    counts["$ext"]=$((counts["$ext"]+1))
done

for ext in "${!counts[@]}"; do
    echo "${counts[$ext]} $ext"
done | sort -k1,1nr -k2

Wait, but the sort command may have issues with the order. For example, if two extensions have same count, they are sorted by extension ascending.

Yes. The sort command will sort first by the first key (count) in reverse numeric, then by the second key (extension) in ascending order.

Testing this code.

Now, the code should handle all cases.

Another thing: the 'find' command may have issues with filenames containing newlines, but since we're using -print0 and read -d '', it's safe.

Yes.

So this should be the correct script.
</think>

```bash
#!/bin/bash

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

declare -A counts

find "$1" -type f -print0 | while read -d '' file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; then
        ext="${filename##*.}"
    else
        ext="(none)"
    fi
    counts["$ext"]=$((counts["$ext"]+1))
done

for ext in "${!counts[@]}"; do
    echo "${counts[$ext]} $ext"
done | sort -k1,1nr -k2
```