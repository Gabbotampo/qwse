<think>
Okay, I need to write a Bash script that takes a directory as an argument and counts the file extensions in all regular files under that directory recursively. Let me think about how to approach this.

First, the script should check if the provided DIR is a valid directory. If not, print an error to stderr and exit with code 1. So I'll start by checking if the argument exists and is a directory. Using something like if [ ! -d "$DIR" ]; then ... fi.

Next, I need to traverse all files in DIR recursively. Using find command makes sense here. The find command can list all regular files. So find "$DIR" -type f.

For each file, I need to extract the extension. The extension is the part after the last dot. If there's no dot, it's (none). How to do that in Bash? Well, maybe using parameter expansion. For example, for a filename, we can do ${filename##*.} to get the part after the last dot. But if the filename has no dot, then ${filename##*.} would be the whole filename. Wait, but we need to check if there's a dot. Hmm.

Alternatively, maybe split the filename into parts. Let's think: if the filename contains a dot, then the extension is the part after the last dot. Otherwise, it's (none). So perhaps using a regex substitution. Or maybe using basename to get the filename, then process it.

Wait, the files may have spaces in their names, so using basename might not be necessary if we process the full path. Wait, no. The find command can output the full path, so maybe I should process each file's name.

Let me think: for each file found by find, I can take its name, then split into parts. For example, if the filename is "file.txt", then extension is "txt". If it's "file.tar.gz", then it's "gz". If it's "file", then (none).

So, how to extract that in Bash. Let's take the filename, say, file. Then:

extension="${file##*.}"

If the extension is empty, then it's (none). Wait, no. If the filename is "file", then ${file##*.} would be "file", which is not empty. So how do I check if there's at least one dot?

Maybe first check if the filename contains a dot. So, if [[ "$file" == *.* ]]; then ... else (none).

But how to do that in a way that works with filenames that have spaces. Since the find command with -print0 can handle filenames with spaces, maybe I should use -print0 and read with read -d ''.

Alternatively, using find with -exec to process each file. Let me think.

So, the plan is:

1. Check if DIR is valid.

2. Use find to get all regular files under DIR recursively.

3. For each file, extract the extension.

4. Count occurrences of each extension.

5. Sort by count descending, then extension ascending.

So, how to process each file's name. Let's say I use find "$DIR" -type f -print0. Then loop over each file with while IFS= read -r -d '' file; do ... done.

Inside the loop, process the filename. For each filename, check if it contains a dot.

So:

filename="$file"

if [[ "$filename" == *.* ]]; then
    extension="${filename##*.}"
else
    extension="(none)"
fi

But wait, what if the filename is like "file.tar.gz"? Then the extension would be "gz", which is correct.

Once we have the extension, we can increment the count for that extension.

We can use an associative array in Bash to count the extensions. So declare -A counts.

Then, for each extension, counts["$extension"]=$(( counts["$extension"] + 1 )).

Once all files are processed, we need to output each extension and count, sorted by count descending, then extension ascending.

So, for the sorting part: we can generate a list of extensions and their counts, then sort them with sort -t ' ' -k2,2nr -k1,1.

Wait, the line format is <extension> <count>. So the first field is the extension, the second is the count.

So, to sort by count descending, then extension ascending, we can use:

sort -t ' ' -k2,2nr -k1,1

But note that (none) should be considered as a valid extension. So when sorting, (none) comes after other extensions? Well, the second key is the extension, sorted in ascending order. So (none) would come after all extensions that start with letters, since '(' has ASCII value less than letters. Wait, no. The ASCII value of '(' is 40, and lowercase letters start at 97. So (none) would come first in the sorted list. Wait, no. Because when sorted in ascending order, '(' comes before 'a', so (none) would be first. But if we have extensions like "a", "b", etc., then (none) would be first. But in the problem statement, the lines should be sorted by count descending, then extension ascending. So if two extensions have the same count, the one with lexicographically smaller extension comes first. So (none) would be first in that case.

So, after collecting all counts, we can loop through the associative array and print each extension and count, then sort them.

But how to loop through the associative array in sorted order. Alternatively, we can generate a list of lines, then sort them.

So, for each extension in the counts array, we can echo "$extension ${counts[$extension]}".

Then, pipe that to sort with the appropriate options.

So putting it all together:

Check DIR.

If invalid, error and exit.

Else, find all files, process each, count extensions.

Then output the counts, sorted.

So, code steps:

Check DIR:

if [ ! -d "$1" ]; then
    echo "Error: $1 is not a directory" >&2
    exit 1
fi

Then:

DIR="$1"

declare -A counts

find "$DIR" -type f -print0 | while IFS= read -r -d '' file; do
    filename="${file##*/}"  # Get the filename from the full path
    # Or maybe just use the full path? Wait, the extension is based on the filename, not the path. So yes, need to extract the filename part.

    # Wait, the full path may have a dot in the directory name, but the extension is determined by the filename. For example, /path/to/file.txt has extension txt. So the filename is the last part of the path.

    # So, to get the filename part, we can do:

    filename="${file##*/}"

    if [[ "$filename" == *.* ]]; then
        extension="${filename##*.}"
    else
        extension="(none)"
    fi

    counts["$extension"]=$(( counts["$extension"] + 1 ))
done

Then, generate the list:

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t ' ' -k2,2nr -k1,1

Wait, but the order of the keys in the associative array is not guaranteed. So looping through "${!counts[@]}" may not be in any particular order. So we need to sort the output.

But the sort command will handle that.

Wait, but when we loop through the keys, and echo each line, then sort, that's correct.

But wait, the problem says to sort lines by count descending, then extension ascending. So the sort command is correct.

But what about the extension "(none)"? For example, if there are multiple extensions with same counts, then (none) would be sorted according to its lex order.

Yes.

Now, test cases.

Test case 1: DIR with files with various extensions.

Another thing: what if a file has multiple dots, like "file.tar.gz"? Then the extension is "gz", which is correct.

What if a file is named "file."? Then the extension is empty string. Wait, because filename is "file.", then ${filename##*.} is "", so extension would be ""? But according to the problem statement, files with no dot are counted under (none). Wait, in this case, the filename has a dot, but after the last dot is empty. So according to the problem, the extension is the text after the last dot. So if the filename ends with a dot, like "file.", then the extension is empty string. But according to the problem statement, files whose name has no dot are counted under (none). So in this case, the filename has a dot, so the extension is empty string. But the problem says that the extension is the text after the last dot. So for "file.", the extension is empty string. So we need to treat that as an extension of empty string? But the problem says that files with no dot are counted under (none). So perhaps the check is: if the filename has at least one dot, then extract the extension. Otherwise, (none). But if the filename has a dot but the extension is empty, like "file.", then it's considered as extension "".

But the problem statement says that the extension is the text after the last dot. So for "file.", the extension is empty. But according to the problem's instruction, files whose name has no dot are counted under (none). So "file." has a dot, so it's not counted under (none). So in that case, the extension is empty string. But the problem says to convert to lowercase. So empty string is just empty string.

But the problem says "converted to lowercase", but empty string remains empty.

So in the code, the check is: if the filename contains at least one dot, then extract the extension. Otherwise, (none). So "file." has a dot, so extension is "".

But according to the problem, is that considered as having an extension? Well, the problem says that the extension is the text after the last dot. So yes.

So the code as written would handle that.

Now, what about filenames with multiple dots, like "file.tar.gz"? The code correctly takes "gz" as the extension.

Another edge case: a file named "a.b.c" would have extension "c".

Now, the code uses filename="${file##*/}" to get the filename part. That's correct, because find gives the full path.

So, the code seems correct.

Now, putting it all together.

The script:

#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f -print0 | while IFS= read -r -d '' file; do
    filename="${file##*/}"
    if [[ "$filename" == *.* ]]; then
        extension="${filename##*.}"
    else
        extension="(none)"
    fi
    counts["$extension"]=$(( counts["$extension"] + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t ' ' -k2,2nr -k1,1

Wait, but when we loop through the keys, we might have keys like "(none)", which would be sorted correctly.

Testing this script.

But what if there are no files? Then counts is empty, and the script outputs nothing.

Another thing: what if the directory is empty? Then no files, so no output.

Another test case: DIR has one file named "test.txt". Then output is "txt 1".

If DIR has two files: "a.txt" and "b.txt", output is "txt 2".

If DIR has a file named "noext", then extension is (none), count 1.

If DIR has a file named "dot.", then extension is "", count 1.

But the problem says that the extension is the text after the last dot. So in that case, "" is the extension.

But according to the problem statement, files with no dot are counted under (none). So in this case, the filename has a dot, so it's not counted under (none). So the code is correct.

Another case: filename is "file.tar.gz", extension is "gz".

Now, the sorting part: sort -t ' ' -k2,2nr -k1,1.

The -k2,2nr means sort by the second field numerically in reverse order. Then, -k1,1 means sort by the first field in ascending order.

So for example, if two extensions have the same count, the one with lex smaller comes first.

But what about (none)? For example, if (none) has count 5, and "txt" has count 5, then (none) comes first because '(' is less than 't'.

Yes.

So the code seems correct.

Now, handle the case where DIR is missing. For example, if the script is called with no arguments, or with a non-directory.

Like:

If someone runs ./script.sh /nonexistent, then the code checks [ ! -d "$DIR" ] and exits.

Now, the code uses "$1" as DIR. So the script expects exactly one argument.

So the code is correct.

Now, write the code as a Bash script.

Make sure to use proper quoting and handle spaces in filenames correctly.

Yes, the find command with -print0 and read -d '' handles filenames with spaces.

So the code should be correct.
</think>

```bash
#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f -print0 | while IFS= read -r -d '' file; do
    filename="${file##*/}"
    if [[ "$filename" == *.* ]]; then
        extension="${filename##*.}"
    else
        extension="(none)"
    fi
    counts["$extension"]=$(( counts["$extension"] + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t ' ' -k2,2nr -k1,1
```