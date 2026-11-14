<think>
Okay, I need to write a Bash script that takes a directory as an argument and counts the file extensions in that directory recursively. Let's break down the requirements.

First, the script should check if the provided DIR is a valid directory. If not, it should print an error to stderr and exit with code 1. So I'll start by checking if the argument is a directory using `-d` test.

Next, for every regular file in DIR (recursively), I need to determine its extension. The extension is the part after the last dot. If there's no dot, it goes under (none). Also, file names can have spaces, so I need to handle that properly.

How to process the files? Using `find` with `-type f` to get all regular files. Then, for each file, extract the extension. Let's think about the command to get the extension.

For a filename like "file.txt", the extension is "txt". For "file", it's (none). For "file.tar.gz", the last dot is before gz, so extension is "gz".

So, for each file, I can use parameter expansion in bash. For example, ${filename##*.} gives the part after the last dot. But if there's no dot, ${filename##*.} would be the entire filename. So to check if there's a dot, maybe use a conditional.

So, for each file, process as:

filename=$(basename "$file")
ext="${filename##*.}"
if [[ "$filename" == "$ext" ]]; then
    ext="(none)"
fi

Wait, but if the filename is "file.tar.gz", then ext would be "gz". So that's correct. But if the filename is "file.tar", then ext is "tar".

So the logic is: split on the last dot. If the original filename and the ext are the same, then no dot, so (none).

Once we have the extension, we count how many times each extension occurs.

Then, we need to sort by count descending, and then extension ascending. For the extensions, (none) should come first, then others in alphabetical order.

So, steps:

1. Check DIR is valid directory. If not, error and exit.

2. Use find to list all regular files in DIR recursively.

3. For each file, get the base name (basename), then extract extension.

4. Count each extension.

5. Output <extension> <count> for each, sorted as required.

Now, how to count. Using a associative array in bash.

Initialize an associative array counts.

For each file:

basename=$(basename "$file")

ext="${basename##*.}"

if [[ "$basename" == "$ext" ]]; then
    ext="(none)"
fi

then increment counts["$ext"] by 1.

Once all files are processed, loop through the counts, sort them.

Sorting: first by count descending, then by extension ascending.

So, for the sort, we can use sort with -k1, -k2, but need to handle the (none) as a special case.

But in the array, the keys are the extensions. So, when outputting, we can generate a list of lines with extension and count, then sort them.

For example, for each key in counts:

echo "${key} ${counts[$key]}"

Then sort with:

sort -t ' ' -k2nr -k1

Wait, the -k2nr means sort by second field numerically in reverse, then -k1 for the first field (extension) in ascending order.

But (none) would be considered as the first key in alphabetical order, since 'none' comes before other extensions.

Wait, the extensions are in lowercase. So, the (none) would be treated as a string, and sorted accordingly.

So, the sort command would be:

sort -k2nr -k1

But the first key is the count (second field), sorted in reverse numeric, then the first field (extension) in normal order.

Yes.

So, putting it all together:

First, check the DIR.

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

Then, process files:

find "$1" -type f | while read -r file; do
    basename=$(basename "$file")
    ext="${basename##*.}"
    if [[ "$basename" == "$ext" ]]; then
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

Then, loop through the counts:

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2nr -k1

Wait, but in the loop, the order is arbitrary. So we need to sort after generating all the lines.

But in bash, the for loop over the keys of an associative array is in arbitrary order, so the sort is necessary.

Now, handling the case where the file has multiple dots, like "a.b.c" → ext is "c".

Now, test cases:

- A file named "file.txt" → ext txt.

- A file named "file.tar.gz" → ext gz.

- A file named "file" → ext (none).

- A file named "file.tar" → ext tar.

Now, the code:

But in the while loop, using read -r file. However, if filenames have spaces, the read command will split them into multiple lines. Wait, no: the find command outputs each file as a separate line. So, when using read -r file in the while loop, each line is a single file name, even if it contains spaces. Because find outputs each file as a separate line, so the read will correctly capture the full filename.

Yes, because find's -print action outputs the full path of each file, including spaces, as a single line.

So that's correct.

Now, the code:

#!/bin/bash

DIR="$1"

if [ -z "$DIR" ] || [ ! -d "$DIR" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f | while read -r file; do
    basename=$(basename "$file")
    ext="${basename##*.}"
    if [[ "$basename" == "$ext" ]]; then
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2nr -k1

Wait, but in the for loop, the keys are in the order of the associative array. So the for loop is not sorted, but after the echo, we sort.

Yes.

Now, testing:

If there are two files with (none) and one with txt, the output would be:

txt 2
none 1

But after sorting, since the first key is count (descending), then extension (ascending). So:

txt 2
none 1

But if the count is same, then the extensions are sorted in ascending order.

So the sort command is correct.

Now, what about (none) in the extensions? For example, if the extension is (none), it will be sorted before others.

Yes, because in the sort, the first key is the count, then the extension. So, for same counts, the extension is sorted in ascending order. So (none) comes first.

Now, the code should handle all cases.

Potential issues:

- The find command may have issues with filenames containing newlines. But assuming that filenames do not contain newlines, which is standard.

- The use of basename is correct, as it strips the directory part.

Another thing: the counts array is declared as associative array with declare -A counts.

Now, the script is ready.

Now, write the code in a single fenced code block.
</think>

```bash
#!/bin/bash

DIR="$1"

if [ -z "$DIR" ] || [ ! -d "$DIR" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f | while read -r file; do
    basename=$(basename "$file")
    ext="${basename##*.}"
    if [[ "$basename" == "$ext" ]]; then
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2nr -k1
```