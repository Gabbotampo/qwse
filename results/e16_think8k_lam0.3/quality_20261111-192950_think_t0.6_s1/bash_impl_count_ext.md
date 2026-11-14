<think>
Okay, I need to write a Bash script that takes a directory as an argument and processes all regular files under it recursively. The goal is to count the occurrences of each file extension, then output them in a specific format sorted by count descending and extension ascending. Let me break down the steps.

First, check if the argument DIR is provided and is a valid directory. If not, print an error to stderr and exit with code 1. So I'll start with something like:

if [ ! -d "$1" ]; then
    echo "Error: $1 is not a directory" >&2
    exit 1
fi

Next, I need to traverse all regular files in DIR recursively. Using find command seems appropriate. For each file, extract the extension. The extension is the part after the last dot. Files without a dot go under (none).

So, for each file found by find, I can process it. Maybe use find with -type f to get only regular files. Then, for each file, extract the extension. How to do that in Bash?

Using basename to get the filename, then rev to reverse it and cut off until the first dot. Wait, maybe:

filename=$(basename "$file")
extension="${filename##*.}"
if [ -z "$extension" ]; then
    extension="(none)"
fi

But wait, what if there are multiple dots? Like "file.tar.gz" would have extension "gz", which is correct. So using ##*. removes everything up to the last dot.

But need to handle case where there's no dot. So if extension is empty, set to (none).

Once I have the extension, increment the count for that extension.

So I'll need an associative array to keep track of counts. In Bash, declare -A counts.

Then, loop through all files, process each to get extension, and update counts.

Once all files are processed, iterate over the counts array, and print each extension and count.

Then sort the lines: first by count descending, then by extension ascending.

How to sort? Using sort with -k2nr and -k1. But the extension for (none) is in parentheses, which might affect sorting. Wait, the problem says to sort by count descending, then extension ascending. So the key for sorting is first the count (numeric, reverse), then the extension (lexicographical order).

So, for each entry in the counts array, output "<extension> <count>", then sort with:

sort -k2nr -k1

Wait, the second key is the count, which is numeric, reverse. Then the first key is the extension, which is lex order ascending.

But when using sort, the keys are separated by commas. Wait, sort options: -k2nr means sort by the second field numerically, reverse. Then -k1 would sort by the first field. But if we have -k2nr -k1, it's equivalent to sort by second field descending, then first field ascending.

Yes, that's correct.

But how to generate the list of extensions and counts. For each key in the counts array, we can do:

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2nr -k1

Wait, but the extension for (none) is "(none)", which when sorted lex order would come after most other extensions. But the problem says to sort by extension ascending, so that's correct.

Now, putting it all together.

First, check the argument. Then, initialize the counts array.

Then, use find to process each file:

find "$1" -type f -exec bash -c '...' \;

Wait, maybe better to loop over each file. So:

find "$DIR" -type f | while read -r file; do
    # process file
done

But filenames with spaces should be handled correctly by read -r.

Inside the loop:

filename=$(basename "$file")
extension="${filename##*.}"
if [ -z "$extension" ]; then
    extension="(none)"
fi
counts["$extension"]=$((counts["$extension"] + 1))

Wait, but initializing counts["$extension"] to 0 if not set. So perhaps:

counts["$extension"]=$(( ${counts["$extension"]} + 1 ))

Which works because if the key doesn't exist, it's treated as 0.

Then after processing all files, loop through the counts array and output each line.

Then sort.

Putting all together:

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f | while read -r file; do
    filename=$(basename "$file")
    extension="${filename##*.}"
    if [ -z "$extension" ]; then
        extension="(none)"
    fi
    counts["$extension"]=$(( ${counts["$extension"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2nr -k1

Wait, but the output should be lines like <extension> <count>, which this does.

Testing edge cases: files with no extension, multiple dots, spaces in filenames.

What about a file named "test.tar.gz"? Extension would be gz. Correct.

File named "file" has no extension, so (none). Correct.

But what if a file has a dot in the name but no extension? Like "file."? Then extension would be empty, so set to (none). Correct.

Another case: "file.tar." would have extension "" → (none). Correct.

So this logic should handle that.

Now, check if the script is correct. Also, make sure that the sort works as intended.

Sorting by count descending, then extension ascending. For example, if two extensions have same count, the one with lex smaller comes first.

Yes.

Now, write the entire script in a code block.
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
    extension="${filename##*.}"
    if [ -z "$extension" ]; then
        extension="(none)"
    fi
    counts["$extension"]=$(( ${counts["$extension"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2nr -k1
```