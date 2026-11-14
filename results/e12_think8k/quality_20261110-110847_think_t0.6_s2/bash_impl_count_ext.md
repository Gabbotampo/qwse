<think>
Okay, I need to write a Bash script that takes a directory as an argument and processes all the regular files under it recursively. The goal is to count the occurrences of each file extension, then output each extension along with its count, sorted by count descending and then extension ascending. Also, handle errors if the DIR is missing or not a directory.

First, the script should check if the argument is provided and is a valid directory. So, in Bash, I can use the -d test for that. If not, print an error to stderr and exit with code 1.

Next, processing the files. I need to find all regular files in DIR recursively. Using find command with -type f. Then, for each file, extract the extension.

The extension is the part after the last dot. If there's no dot, it's (none). So for each filename, I can use parameter expansion in Bash. For example, ${filename##*.} gives the part after the last dot. But if the filename has no dot, this would be the whole filename. So, to check if there's a dot, maybe we can use a regex or check if the filename contains a dot.

Wait, for filenames with no dots, the extension is (none). So for each file, process its name:

filename=$(basename "$file")

Then, check if there's a dot. If there is, take the part after last dot. Else, (none).

So, for each file, extract the extension.

Once we have all extensions, count them.

Then, sort by count descending, then extension ascending.

How to do that in Bash?

First, using find to get all files, then process each one.

So, the plan:

1. Check if DIR is provided and is a directory. If not, error and exit.

2. Use find to list all regular files in DIR recursively.

3. For each file, extract the extension.

4. Count occurrences of each extension.

5. Output lines with <extension> <count>, sorted as required.

Now, how to process the extensions.

We can use a associative array (declare -A) to count the extensions.

Loop through each file:

for file in $(find "$DIR" -type f); do
    name=$(basename "$file")
    ext=""
    if [[ "$name" == *.* ]]; then
        ext="${name##*.}"
    else
        ext="(none)"
    fi
    # increment count for ext
done

But wait, the basename is the file name, which may have spaces. But since we're using find, the file names are passed as arguments, so using basename is safe.

Wait, the find command will list each file, and the for loop will iterate over each file. So, in the loop, $file is the full path. So, basename "$file" gives the filename.

Once we have the filename, process the extension.

Once all counts are done, we need to output each extension and count, sorted by count descending, then extension ascending.

So, for the sorting part:

We can use sort with -k1,1 -k2,2nr, but need to make sure that the first key is the count, then the extension.

But first, we need to generate a list of extension and count.

So, after counting, we can loop through the keys of the associative array and output each line.

But in Bash, to loop through the keys of an associative array, we can use:

for ext in "${!count_ext[@]}"; do
    echo "${ext} ${count_ext[$ext]}"
done

But then we need to sort this output.

So, the steps:

- collect all extensions and counts.

- sort them first by count descending, then extension ascending.

How to do that in Bash?

The sort command can be used. For the output, we can generate a list of lines with extension and count, then sort them.

So, after processing all files, we can generate a list of lines, then sort them.

The sort command can be:

sort -k2,2nr -k1,1

Because -k2,2nr sorts by the second field numerically in reverse order (so higher counts first), then -k1,1 sorts by the first field (extension) in ascending order.

But the first field is the extension, which is a string. So, the sort order is first by count descending, then by extension ascending.

So, the script can generate the list of extension and count, then sort it with that command.

Putting it all together:

First, check the DIR:

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

Then, process the files:

declare -A ext_counts

find "$DIR" -type f | while read -r file; do
    name=$(basename "$file")
    if [[ "$name" == *.* ]]; then
        ext="${name##*.}"
    else
        ext="(none)"
    fi
    ext_counts["$ext"]=$((ext_counts["$ext"] + 1))
done

Then, output the counts sorted:

for ext in "${!ext_counts[@]}"; do
    echo "${ext} ${ext_counts[$ext]}"
done | sort -k2,2nr -k1,1

Wait, but the for loop for the ext in keys would generate each line, then the sort is applied.

But the sort command will sort all lines, which is correct.

But in the case where the same extension has multiple counts, the sort will handle it.

Testing this logic.

Now, handling the case where the DIR is not provided. For example, if the script is called without arguments.

So, in the script, the first argument is $1. So, check if $# -eq 0, then error.

So, in the script:

DIR="$1"

if [ $# -ne 1 ]; then
    echo "Usage: $0 DIR" >&2
    exit 1
fi

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

Now, the rest of the code.

But what about spaces in filenames? For example, if a file is named "file with space.txt", the basename is "file with space.txt", and the extension is "txt".

Yes, the code handles that.

Now, testing for the case where the file has no extension. For example, "file" would be counted under (none).

Now, the code.

Putting it all together:

#!/bin/bash

DIR="$1"

if [ $# -ne 1 ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A ext_counts

find "$DIR" -type f | while read -r file; do
    name=$(basename "$file")
    if [[ "$name" == *.* ]]; then
        ext="${name##*.}"
    else
        ext="(none)"
    fi
    ext_counts["$ext"]=$((ext_counts["$ext"] + 1))
done

for ext in "${!ext_counts[@]}"; do
    echo "$ext ${ext_counts[$ext]}"
done | sort -k2,2nr -k1,1

Wait, but the 'sort' command's -k2,2nr means sort by the second field numerically, reverse. Then -k1,1 sorts by first field.

But the first field is the extension, which is a string. So, the sort is first by count descending, then by extension ascending.

Yes.

Testing this script.

Now, what about the case where a file has multiple dots, like "file.tar.gz"? The extension would be "gz".

Yes, because ${name##*.} removes everything up to the last dot.

Now, the script should handle that.

Now, the code.

But in the 'find' command, when using 'read -r file', the file names with spaces are handled correctly, because 'read' reads the entire line as a single argument.

Yes, because 'find' outputs each file path as a separate line, and 'read -r file' will read each line into the variable 'file'.

So, the code should handle filenames with spaces.

Now, the script is written.

Now, check for errors:

- If DIR is not provided, script exits with 1.

- If DIR is not a directory, same.

Now, the code.

Now, the code should be enclosed in a single fenced code block.

So, the final code:

```bash
#!/bin/bash

DIR="$1"

if [ $# -ne 1 ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A ext_counts

find "$DIR" -type f | while read -r file; do
    name=$(basename "$file")
    if [[ "$name" == *.* ]]; then
        ext="${name##*.}"
    else
        ext="(none)"
    fi
    ext_counts["$ext"]=$((ext_counts["$ext"] + 1))
done

for ext in "${!ext_counts[@]}"; do
    echo "$ext ${ext_counts[$ext]}"
done | sort -k2,2nr -k1,1
```

Testing this script.

For example, if there are files:

file1.txt
file2.txt
file3.jpg
file4
file5.tar.gz
file6.tar.gz

The extensions would be:

txt (count 2)
jpg (1)
none (1)
tar.gz (2)

Wait, no:

file5.tar.gz: name is "file5.tar.gz", last dot is .gz, so ext is "gz".

file5.tar.gz would have ext "gz".

So, for the above example, counts would be:

txt: 2
jpg: 1
none: 1
gz: 2

So, sorted by count descending, then extension ascending:

gz (2)
txt (2)
jpg (1)
none (1)

But the sort command will sort by count (second field) descending, then extension (first field) ascending.

So, for same counts, the extensions are sorted in alphabetical order.

So, "gz" comes before "txt", because 'gz' is lex smaller than 'txt'.

Thus, the output would be:

gz 2
txt 2
jpg 1
none 1

Which is correct.

So the script should handle that.

Now, the code should be correct.
</think>

```bash
#!/bin/bash

DIR="$1"

if [ $# -ne 1 ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A ext_counts

find "$DIR" -type f | while read -r file; do
    name=$(basename "$file")
    if [[ "$name" == *.* ]]; then
        ext="${name##*.}"
    else
        ext="(none)"
    fi
    ext_counts["$ext"]=$((ext_counts["$ext"] + 1))
done

for ext in "${!ext_counts[@]}"; do
    echo "$ext ${ext_counts[$ext]}"
done | sort -k2,2nr -k1,1
```