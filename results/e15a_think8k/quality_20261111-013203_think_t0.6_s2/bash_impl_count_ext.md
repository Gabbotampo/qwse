<think>
Okay, I need to write a Bash script that takes a directory as an argument and counts the file extensions in that directory recursively. Let's break down the requirements.

First, the script should check if the provided DIR is a valid directory. If not, it should print an error to stderr and exit with code 1. So I'll start by checking if the argument exists and is a directory. Using -d test for that.

Next, for all regular files in DIR (recursively), I need to find their extensions. The extension is the part after the last dot, converted to lowercase. If there's no dot, it's counted under (none).

Handling file names with spaces: since filenames can have spaces, I need to make sure that when processing each file, I correctly handle the names. Using find with -print0 and then processing with while read -d '' would handle spaces properly.

So, the plan is:

1. Use find to list all regular files in DIR recursively, with null terminators.
2. For each file, extract the extension.
3. Count occurrences of each extension.
4. Sort by count descending, then extension ascending.
5. Print each line as <extension> <count>.

How to extract the extension:

For each filename, split on the last dot. For example, "file.tar.gz" becomes "gz", "file" becomes (none).

So, for a filename, we can use parameter expansion in bash. For example:

filename="file.tar.gz"
IFS='.' read -ra parts <<< "$filename"
extension="${parts[-1]}"
if [ "${#parts[@]}" -eq 1 ]; then
    extension="(none)"
else
    extension="${extension,,}"
fi

But need to handle cases where the filename has multiple dots. Also, the last part after the last dot is the extension.

Another approach is using basename and sed. For example, using basename to get the filename, then using sed to extract the extension.

But in bash, using parameter expansion is more efficient.

So, for each file:

basename=$(basename "$file")
if [[ "$basename" == *.* ]]; then
    ext="${basename##*.}"
    ext="${ext,,}"
else
    ext="(none)"
fi

But need to handle filenames like "file.tar.gz" correctly. The basename is the file name, so using ##*. will get the part after the last dot.

Yes, that should work.

Once we have the extension, we can use a associative array to count the occurrences.

So in bash, declare -A counts.

Then for each file, process the extension and increment counts[ext] by 1.

Once all files are processed, we need to sort the counts.

Sorting by count descending, then extension ascending.

For the sorting, we can use sort with -k1,1 -k2,2r. But first, we need to output the counts in a format that sort can process.

So, for each extension in counts, output the extension and count.

Then, sort the lines with:

sort -k2,2nr -k1,1

But the extensions for (none) should come after others? Wait, the problem says to sort by count descending, then by extension ascending. So (none) will be considered as the extension. So when sorted, (none) will be ordered after other extensions if they have the same count.

But the sort order for extensions: for example, (none) comes before a-z? Well, since the extensions are in lowercase, (none) is a string, and when sorted, it will come before others. Because 'a' comes after '(', which is ASCII 40, and lowercase letters are 97-122. So (none) will be first in the sorted list if it's the same count as others. But the problem says to sort by extension ascending. So (none) will be first in the list of extensions.

But the problem says to sort by count descending, then by extension ascending. So, the first key is count (descending), then extension (ascending). So when using sort, the command would be:

sort -k2,2nr -k1,1

But the first key is the count (second field), sorted in reverse numeric, then the extension (first field) in normal order.

So, for the output lines, we need to generate them as "extension count", then sort with that.

Now, putting it all together.

The script steps:

Check if DIR is provided and is a directory.

If not, print error to stderr and exit 1.

Else, process all regular files in DIR recursively.

Use find with -type f to get files, and process each.

Now, in Bash, using find with -print0 to handle filenames with spaces.

Then, using a while loop with read -d '' to read each file.

Then, for each file, process the extension.

Now, the code structure:

#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A counts

while IFS= read -r -d '' file; do
    # process file
    base=$(basename "$file")
    if [[ "$base" == *.* ]]; then
        ext="${base##*.}"
        ext="${ext,,}"
    else
        ext="(none)"
    fi
    counts["$ext"]=$((counts["$ext"] + 1))
done < <(find "$DIR" -type f -print0)

# Now output the counts
for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1

Wait, but the for loop for the extensions will iterate over all keys in the associative array. However, in bash, the order of keys in an associative array is insertion order (as of bash 4.0), but for sorting, we need to process them in the sorted order.

But the code above first outputs all the lines, then sorts them. That's correct.

Testing this code:

For example, if there are files with extensions .txt, .log, .txt, then counts would be txt:2, log:1. Then the output would be sorted by count descending, then extension ascending.

So for the example, the output would be:

txt 2
log 1

Another case: a file named "file" (no extension) would be counted under (none).

Now, handling the case where the file has multiple dots, like "data.backup.tar.gz" → extension is 'gz'.

Now, what about filenames with leading dots, like ".hiddenfile"? The basename is ".hiddenfile", which has a dot. So the extension would be "hiddenfile" (after last dot). Wait, no: the basename is ".hiddenfile", so splitting on last dot:

base is ".hiddenfile", so the last part is "hiddenfile".

Wait, the code is:

base=$(basename "$file")

if [[ "$base" == *.* ]]; then
    ext="${base##*.}"
    ext="${ext,,}"
else
    ext="(none)"
fi

So for base being ".hiddenfile", the check is *.* → yes. Then ext is "${base##*.}" → the part after the last dot. So ".hiddenfile" → the last dot is at position 1, so the part after is "hiddenfile".

Yes. So that's correct.

Another case: "file.tar" → extension is "tar".

What about "file.tar.gz" → "gz".

What about "file.tar.gz.1" → "1".

So that's correct.

Now, what about a file named "file.tar.gz.1" → the extension is 1.

Yes.

Now, the code uses find "$DIR" -type f -print0. So that's correct.

Now, the script should handle all regular files recursively.

Now, the code for the script:

Check if DIR is provided. The script takes one argument. So if $1 is not provided, then DIR is empty, and the check will fail.

But the problem says that if DIR is missing or not a directory, print error and exit 1.

So in the code, if [ ! -d "$DIR" ] → check if DIR is not a directory. So if DIR is missing (e.g., no argument), then DIR is empty, and -d checks if it's a directory. So for example, if the script is called without argument, DIR is empty, then [ ! -d "" ] is true, so error is printed.

Yes.

Now, testing for DIR is missing: if someone runs script.sh, then DIR is $1, which is empty. So the check fails, and error is printed.

Now, the code is:

#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A counts

while IFS= read -r -d '' file; do
    base=$(basename "$file")
    if [[ "$base" == *.* ]]; then
        ext="${base##*.}"
        ext="${ext,,}"
    else
        ext="(none)"
    fi
    counts["$ext"]=$((counts["$ext"] + 1))
done < <(find "$DIR" -type f -print0)

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1

But in the loop, the 'file' variable is the full path of the file. But when we do basename "$file", it gives the filename.

Yes.

Now, what about files with spaces in their names? For example, "my file.txt" → basename is "my file.txt", which is handled correctly.

Now, the while loop reads each file with null terminators, so spaces are handled.

Now, the code is correct.

Now, the final step is to sort the output. The sort command is:

sort -k2,2nr -k1,1

Which sorts first by the second field (count) in numeric reverse order (descending), then by the first field (extension) in normal order (ascending).

So, for two extensions with same count, the one with lower alphabetical order comes first.

For example, (none) comes before a, which comes before b, etc.

So the code is correct.

Now, test case:

Sample directory structure:

DIR/
  file1.txt
  file2.txt
  file3.log
  file4
  file5.tar.gz
  file6.tar.gz.1
  file7.tar.gz.1

Processing:

file1.txt → txt
file2.txt → txt
file3.log → log
file4 → (none)
file5.tar.gz → gz
file6.tar.gz.1 → 1
file7.tar.gz.1 → 1

counts would be:

txt: 2
log: 1
none:1
gz:1
1:2

Then, the output lines:

txt 2
1 2
log 1
gz 1
none 1

Then sorted by count descending, then extension ascending:

txt 2
1 2
log 1
gz 1
none 1

Wait, the count for 1 is 2, same as txt. So for same count, sort by extension ascending. So '1' comes before 'log' because '1' is lex smaller than 'log'.

Wait, the sort command is -k2,2nr -k1,1.

So first sort by count descending (so 2, 2, 1, 1, 1), then by extension ascending.

So the order would be:

txt 2
1 2
log 1
gz 1
none 1

Because '1' is lex order before 'log'.

Yes.

So the code is correct.

Now, code is written.

Now, the script should be written as a single fenced code block.
</think>

```bash
#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A counts

while IFS= read -r -d '' file; do
    base=$(basename "$file")
    if [[ "$base" == *.* ]]; then
        ext="${base##*.}"
        ext="${ext,,}"
    else
        ext="(none)"
    fi
    counts["$ext"]=$((counts["$ext"] + 1))
done < <(find "$DIR" -type f -print0)

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1
```