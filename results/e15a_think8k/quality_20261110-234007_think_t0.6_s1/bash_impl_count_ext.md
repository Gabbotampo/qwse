<think>
Okay, I need to write a Bash script that takes a directory as an argument and processes all regular files under it recursively. The goal is to count each file extension, convert them to lowercase, and then output the count for each extension. If a file has no extension, it goes under (none). Then, sort by count descending and extension ascending. Also, handle errors if DIR is missing or not a directory.

First, check if the argument is provided. If not, print error to stderr and exit 1. Then check if the given DIR is a directory. If not, error and exit.

Next, find all regular files recursively. Using find command with -type f. For each file, extract the extension. How to do that? The filename is after the last dot. So for a name like "file.tar.gz", the extension is "gz". For "file", it's (none).

So, process each file's name. Use parameter expansion in bash. For a filename variable, ${filename##*.} gives the part after the last dot. But if there's no dot, it will be the entire name. So, for files with no dot, we need to check if the extension is empty. Wait, if the filename is "file", then ${filename##*.} would be "file", which is not empty. So how to detect if there's no dot?

Maybe check if the filename contains a dot. So, for each file, we can do:

ext="${filename##*.}"
if [[ "$filename" == *.* ]]; then
    # has extension
    ext="${filename##*.}"
else
    ext="none"
fi

Wait, but for a filename like "a.b.c", the ext would be "c". For "a.b", it's "b". For "a", it's "a". So the check for whether the filename has a dot is needed. So, the code would be:

for file in $(find DIR -type f); do
    name=$(basename "$file")
    if [[ "$name" == *.* ]]; then
        ext="${name##*.}"
    else
        ext="none"
    fi
    # count this ext
done

But how to handle spaces in filenames? Using basename should handle that, as it takes the last component of the path.

Once we have the extension, we can count them. Using associative array in bash to count.

Initialize a declare -A counts.

Then, for each file, process the extension and increment the count in the array.

Once all files are processed, loop through the counts, sort them by count descending, then extension ascending.

For sorting, first sort by count in reverse order, then by extension in natural order.

So, for the output, we can generate a list of extensions and counts, then sort them.

In bash, we can do:

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1

But need to handle the 'none' extension properly. Also, the extensions should be in lowercase. Wait, the problem says the extension is converted to lowercase. So, in the code, after getting the ext, convert to lowercase.

So, ext=$(echo "$ext" | tr '[:upper:]' '[:lower:]')

Wait, for the filename, after getting the ext, we need to make it lowercase. So in the code:

if [[ "$name" == *.* ]]; then
    ext="${name##*.}"
else
    ext="none"
fi
ext="${ext,,}"  # convert to lowercase

Wait, in bash, ${var,,} is for lowercase. So yes.

So, the code steps:

Check DIR exists and is a directory.

Then, find all files recursively, process each file's name.

Now, the find command can be:

find "$DIR" -type f -print0 | while IFS= read -r -d '' file; do
    name=$(basename "$file")
    # process name
done

Using null terminators to handle spaces in filenames.

So, the script outline:

#!/bin/bash

DIR="$1"

if [ -z "$DIR" ]; then
    echo "Error: missing directory argument" >&2
    exit 1
fi

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f -print0 | while IFS= read -r -d '' file; do
    name=$(basename "$file")
    if [[ "$name" == *.* ]]; then
        ext="${name##*.}"
    else
        ext="none"
    fi
    ext="${ext,,}"
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1

Wait, but the 'none' extension should be treated as a normal extension. So in the output, it's 'none' as the extension.

Testing this script.

Now, the sort command: -k2,2nr means sort by the second field numerically in reverse (so highest counts first), then -k1,1 for the first field (extension) in normal order.

But for the first field, 'none' comes before others. For example, 'none' would be first in lex order. So the sort will first sort by count descending, then by extension ascending.

Yes.

Now, edge cases:

- Files with multiple dots: "file.tar.gz" → ext is 'gz'.

- Files with no dots: "file" → ext is 'none'.

- Files with dots in the middle: "file.name.tar" → ext is 'tar'.

- Files with uppercase extensions: "File.TXT" → ext is 'txt'.

Now, the script uses basename, which is correct.

But what about filenames with spaces? The find command with -print0 and read -d '' handles that correctly.

So the code should work.

Now, handle the error cases:

If DIR is missing (no argument), then DIR is empty. The first check [ -z "$DIR" ] will trigger.

If DIR is not a directory, like a file, then the second check [ ! -d "$DIR" ] triggers.

Now, the script is written.

Testing the code.

Another thing: in the for loop, when processing the extensions, the 'none' is part of the keys. So the for loop will process all extensions, including 'none'.

Now, the code should be correct.

So the final script is:

Check arguments, find files, process each, count, then output sorted.

Now, code:

#!/bin/bash

DIR="$1"

if [ -z "$DIR" ]; then
    echo "Error: missing directory argument" >&2
    exit 1
fi

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f -print0 | while IFS= read -r -d '' file; do
    name=$(basename "$file")
    if [[ "$name" == *.* ]]; then
        ext="${name##*.}"
    else
        ext="none"
    fi
    ext="${ext,,}"
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1

Yes.

Now, the code is written. Now, check for any possible issues.

What if a file has multiple dots and the extension is empty? Like "file." → name is "file.", which has a dot. Then ext is "${name##*.}" → the part after last dot is empty. So ext is empty, which would be converted to lowercase (still empty). Then, in counts, it would be counted as empty string. But according to the problem statement, files with no dot are counted under (none). But for a file name like "file.", it has a dot, so the extension is empty. So the code would count it as empty string. But according to the problem statement, the extension is the text after the last dot. So "file." has extension "" (empty), which should be counted as (none)? Or is it considered as having an extension of empty?

The problem says: "files whose name has no dot are counted under (none)". So if the name has a dot, but the extension is empty, like "file.", then it's considered as having an extension of empty. So in that case, the code would count it as empty string. But according to the problem statement, the extension is the text after the last dot. For "file.", it's empty. So the code is correct.

So the code handles that.

Thus, the script should be correct.
</think>

```bash
#!/bin/bash

DIR="$1"

if [ -z "$DIR" ]; then
    echo "Error: missing directory argument" >&2
    exit 1
fi

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f -print0 | while IFS= read -r -d '' file; do
    name=$(basename "$file")
    if [[ "$name" == *.* ]]; then
        ext="${name##*.}"
    else
        ext="none"
    fi
    ext="${ext,,}"
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1
```