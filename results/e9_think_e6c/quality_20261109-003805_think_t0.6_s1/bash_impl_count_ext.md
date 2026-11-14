<think>
Okay, I need to write a Bash script that takes a directory as an argument and counts the file extensions in that directory recursively. Let me think about how to approach this.

First, the script needs to check if the provided DIR is a valid directory. If not, it should print an error to stderr and exit with code 1. So I'll start by checking if the argument is given and if it's a directory.

Next, I need to process all regular files under DIR recursively. Using find with -type f would be good. Then, for each file, extract the extension. The extension is the part after the last dot. If there's no dot, it's (none). Also, the extension should be lowercase.

So for each file name, I can use basename to get the file name, then use parameter expansion to get the extension. For example, using ${filename##*.} would get everything after the last dot. But if there's no dot, then it would be the entire name. So we need to check if there's a dot in the name. Wait, maybe using a regex substitution would help. Like, using ${filename#*.} would take the part after the first dot, but we want the last dot. Hmm, maybe using a combination of parameter expansion and checking if the filename has a dot.

Wait, perhaps using basename with a dot. For example, if the filename is 'file.tar.gz', the extension is 'gz'. So, the last part after the last dot. So, for a filename, we can do something like:

filename=$(basename "$file")
ext="${filename##*.}"

But if the filename is 'file', then ext would be 'file', which should be counted under (none). So, we need to check if ext is empty or if the original filename has a dot. Wait, no. For example, if the filename is 'file.tar.gz', then ext is 'gz'. If the filename is 'file', then ext is 'file', but since there's no dot, we need to count it under (none). So, perhaps the logic is: if the original filename has a dot, then take the last part after the last dot. Otherwise, (none).

So, for each file, we can check if the filename contains a dot. How to do that? Well, in bash, we can use a regex. Like:

if [[ "$filename" == *.* ]]; then
    ext="${filename##*.}"
else
    ext=none
fi

Wait, but the filename could have multiple dots. So, the code above would take the part after the last dot. So that's correct.

But how to handle cases where the filename is like 'file.tar.gz', which should have ext 'gz'.

So, the steps are:

1. For each regular file in DIR recursively, get the filename.
2. Extract the extension as described.
3. Count occurrences of each extension.

Once we have the counts, we need to sort them by count descending, then by extension ascending. Also, the extension 'none' should be considered as a normal extension, but sorted after others? Wait, no. The problem says that files with no dot are counted under (none). So, for example, if a file is named 'file', then its extension is (none). So, in the output, (none) is a valid extension, and we need to sort the lines by count descending, then by extension ascending. So, (none) would be sorted before any other extension that starts with a letter, since 'none' is alphabetically before others.

Wait, the extensions are sorted in ascending order. So, for example, if there are extensions like 'a', 'b', 'none', then 'none' would come after 'a' and 'b' in alphabetical order. Wait, no. Because 'none' starts with 'n', so it would come after 'a' and 'b'. But in the output, the lines are sorted by count descending, then by extension ascending. So, for the same count, the extensions are ordered alphabetically. So, (none) would be in the list as an extension, and sorted according to its name.

So, the steps for the script:

- Check if DIR is provided and is a directory. If not, error and exit.
- Use find to process all regular files in DIR recursively.
- For each file, get the filename (basename), then extract the extension.
- Count each extension.
- Then, output lines with <extension> <count>, sorted by count descending, then extension ascending.

Now, how to count the extensions. We can use a associative array (since Bash 4) to count the occurrences. For each file, process the extension, then increment the count in the array.

Once all files are processed, loop through the array and print each entry in the required format.

Now, the sorting part. How to sort the entries. We can use sort with options. For example, first sort by count descending, then by extension ascending.

But how to do that with the data. Let's think: the array can be converted into a list of lines, each with the extension and count. Then, we can sort them with sort -k2, -nr and then -k1, +1.

Wait, the first key is the count (second field), sorted in reverse numeric order. Then, the second key is the extension (first field), sorted in ascending order.

So, the command would be:

sort -k2,2nr -k1,1

Wait, the -k2,2nr means sort by the second field numerically, reverse. Then, for ties, sort by the first field in ascending order.

So, for example, if two entries have the same count, the one with the extension 'a' comes before 'b'.

So, in the script, after collecting all the extension counts, we can output them as lines with the extension and count, then sort them with that command.

But how to generate that list. So, for each entry in the associative array, we can print the extension and the count.

Now, the steps in code:

Initialize an associative array (declare -A counts). Then, loop through each file found by find.

For each file:

filename=$(basename "$file")

Then, extract the extension:

if [[ "$filename" == *.* ]]; then
    ext="${filename##*.}"
else
    ext=none
fi

Then, increment counts["$ext"] by 1.

Once all files are processed, loop through the keys of the array, and for each key, print the key and the count.

Then, sort the lines with the above sort command.

Now, the code:

Check if the argument is given and is a directory:

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is not a valid directory" >&2
    exit 1
fi

Then, process the files:

find "$1" -type f -exec bash -c '...' \;

Wait, but to get the filename, perhaps using find with -print0 and then processing each file.

Alternatively, using find with -exec to process each file.

But maybe using a loop with find.

For example:

find "$DIR" -type f | while read -r file; do
    # process file
done

But in the loop, for each file, we can get the basename.

But need to handle filenames with spaces. Using read -r with a loop that reads each line as a file name. But if the filenames have newlines, this could be a problem. However, assuming that the filenames don't have newlines, which is the case for most files.

So, the code:

DIR="$1"

find "$DIR" -type f | while read -r file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; then
        ext="${filename##*.}"
    else
        ext=none
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

Then, after processing all files, loop through the counts.

But how to loop through the keys of the associative array. Using for ext in "${!counts[@]}".

Then, for each ext, print the ext and count.

Then, sort the output.

So, the code:

declare -A counts

...

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1

Wait, but the sort command would sort the lines. The first key is the count (second field), sorted in reverse numeric order. Then, the first field (extension) in ascending order.

But the output of the loop is lines like "none 5", "txt 10", etc. So, the sort command would sort them correctly.

Putting it all together.

Now, the full script:

#!/bin/bash

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is not a valid directory" >&2
    exit 1
fi

declare -A counts

find "$1" -type f | while read -r file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; then
        ext="${filename##*.}"
    else
        ext=none
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1

Wait, but what about the 'none' extension? For example, if a file has no dot, then the ext is 'none', and it will be counted under that. The sort command will sort 'none' as a normal extension, which is correct.

Testing this script.

But wait, the 'none' is a valid key. So, in the loop, when we loop through the keys, the 'none' is included.

Now, the code should handle all the cases.

What about files like 'file.tar.gz' which have multiple dots? The code would take the last part, which is correct.

What about files with no extension, like 'file'? Then, the code sets ext to 'none'.

Now, the script needs to output the lines as <extension> <count>, sorted by count descending, then extension ascending.

Now, let's test the sort command. For example, if two entries have same count, the one with the extension 'a' comes before 'b', which is correct.

But the 'none' would be sorted after other extensions that start with letters. For example, if there's an extension 'a' and 'none', then 'a' comes before 'none'.

Yes, because the sort command sorts by the first field (extension) in ascending order. So, 'none' is alphabetically after 'a', 'b', etc. So, the code is correct.

Now, the code.

But the 'sort' command might have to handle the lines correctly. For example, the output is lines with two fields: extension and count. So, the sort command uses the second field (count) as the primary key, and the first as secondary.

Yes.

Now, the code.

But the script may have to handle filenames with spaces. The 'read -r file' would handle that, as long as the filenames don't have newlines.

So, the code should be correct.

Now, the code:

The script must be written as a Bash script, taking one argument DIR.

Now, the code:

So, putting all together:

The code:

#!/bin/bash

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is not a valid directory" >&2
    exit 1
fi

declare -A counts

find "$1" -type f | while read -r file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; to do
        ext="${filename##*.}"
    else
        ext=none
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1

Wait, but in the if statement, the code is:

if [[ "$filename" == *.* ]]; then
    ext="${filename##*.}"
else
    ext=none
fi

Yes.

Now, the code should be correct.

Testing edge cases.

Case 1: DIR is not a directory. The script exits with error.

Case 2: DIR is a valid directory with no files. Then, the output is nothing.

Case 3: Files with different extensions.

Another case: a file named 'file' (no extension) and a file named 'file.tar.gz' (extension 'gz').

The script should count 'none' as 1, 'gz' as 1. Then, the output would be two lines, sorted by count (same), then by extension. 'gz' comes after 'none'? Wait, no. Because 'none' is 'none' and 'gz' is 'gz'. So, when sorted in ascending order, 'gz' comes before 'none'?

Wait, no. The 'none' is a string. So, comparing 'gz' and 'none' in alphabetical order, 'gz' comes before 'none', because 'g' comes before 'n'. So, in the output, the line with 'gz' would appear before 'none' if they have the same count. But according to the problem statement, the lines should be sorted by count descending, then extension ascending. So, if two entries have the same count, the one with the extension that comes first alphabetically comes first.

So, for example, in the case where there are two entries, 'none' and 'gz', with same count, the line for 'gz' would appear first, then 'none'.

But in the code, the 'sort -k2,2nr -k1,1' would sort by count (second field) descending, then by first field ascending. So, for two entries with same count, the one with the first field (extension) that comes first in alphabetical order comes first.

So, 'gz' comes before 'none'.

But in the case of 'none' and 'a', 'a' comes first.

Yes.

So, the code is correct.

Another test case: a file named 'file.tar.gz' and another named 'file.tar.bz2' and a file named 'file' (no extension). The counts would be 'gz' 1, 'bz2' 1, 'none' 1. The output would be sorted by count (all 1), then by extension. So the order would be 'a' (if any), then 'bz2', then 'gz', then 'none'.

But in the example, the extensions are 'gz', 'bz2', and 'none'. So the order would be 'bz2', 'gz', 'none' if they are sorted alphabetically. Wait, no. 'bz2' comes before 'gz' because 'b' comes before 'g'. So the output would be sorted as 'bz2', 'gz', 'none'.

Yes.

So the code seems correct.

Now, the code.

Now, the code must be written as a complete Bash script, in a single fenced code block.

Now, the code:

The script must be written with the shebang, and the code.

Now, the code:

So:

#!/bin/bash

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is not a valid directory" >&2
    exit 1
fi

declare -A counts

find "$1" -type f | while read -r file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; then
        ext="${filename##*.}"
    else
        ext=none
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1

Wait, but the 'sort' command may have to sort the lines correctly. Let me check the syntax for the sort command.

The command 'sort -k2,2nr -k1,1' would sort by the second field numerically, reverse, and then by the first field in ascending order.

Yes.

Now, the code should work.

But what about the case where the count is zero? Well, that's not possible, since we are counting the files.

Now, the code should be correct.
</think>

```bash
#!/bin/bash

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is not a valid directory" >&2
    exit 1
fi

declare -A counts

find "$1" -type f | while read -r file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; then
        ext="${filename##*.}"
    else
        ext=none
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1
```