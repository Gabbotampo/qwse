<think>
Okay, I need to write a Bash script that takes a directory as an argument. The script should process all regular files under that directory recursively. For each file, it should determine the extension based on the last dot in the filename. If there's no dot, the extension is '(none)'. Then, count how many files have each extension. Finally, output each extension and count, sorted by count descending, then extension ascending. Also, handle errors if the DIR isn't provided or isn't a directory.

First, check if the DIR argument is provided. If not, print error to stderr and exit 1. Then check if it's a directory. If not, same error.

Next, find all regular files in DIR recursively. Using find command with -type f. For each file, extract the extension.

How to extract the extension? The filename is the last part. So for a file name like "data.txt", the extension is "txt". For "image.jpg.tar.gz", the last dot is in "tar.gz", so extension is "gz". For "file", extension is (none).

So, using basename to get the filename, then using parameter expansion to get the extension. For example, using ${filename##*.} to get the part after the last dot. But if there's no dot, then it's the whole name. So, in that case, we need to check if the filename contains a dot. Wait, but if the filename is "file.tar", then the extension is "tar". If the filename is "file", then the extension is (none).

So, for each file, we can do:

filename=$(basename "$file")
ext="${filename##*.}"
if [[ "$filename" == "$ext" ]]; then
    ext="(none)"
fi

Wait, but that's not quite right. Because if the filename is "file.tar.gz", then the ext would be "gz". But if the filename is "file.tar", then ext is "tar". If the filename is "file", then ext is "file", so we need to check if the original filename has at least one dot. So maybe:

if [[ "$filename" == *.* ]]; then
    ext="${filename##*.}"
else
    ext="(none)"
fi

Yes, that's better. So for each file, we process the filename to get the extension.

Once we have all extensions, count them. Then sort by count descending, then extension ascending.

So, how to count? We can use a associative array (in bash, declare -A counts). Then for each file, get the extension, increment the count in the array.

Once all files are processed, loop through the counts, and output each line as <extension> <count>.

Then sort the lines. The sort command can be used with -k1,1 (sort by first field, which is the count, descending), and then -k2,2 (sort by extension ascending). Wait, but the count is the first field. Wait, the output lines are like "txt 5", "gz 3", etc. So to sort by count descending, then extension ascending, we can use:

sort -nrk1,1 -k2,2

Wait, the -n flag is for numeric sort. So, for the first key, sort numerically, then the second key, which is the extension, sorted alphabetically.

Wait, but the first key is the count, which is numeric. So -nrk1,1 would sort by count in descending order. Then, for the same count, sort by the extension in ascending order. So yes.

So, the steps are:

1. Check DIR argument.

2. Use find to get all regular files in DIR recursively.

3. For each file, get the filename, process to get the extension.

4. Count each extension.

5. Output each line with extension and count.

6. Sort the lines as required.

Now, code structure:

Check if DIR is provided. If not, error and exit.

Check if DIR is a directory. If not, error and exit.

Then, process all files.

In Bash, using find with -type f.

But how to process each file? Using a loop:

find "$DIR" -type f | while read -r file; do ... done

But when using find with -print, the filenames are passed as arguments. But if filenames have spaces, that's okay because read -r will handle them.

Wait, but using read in a loop with find can have issues with newlines. So maybe better to use a while loop with find and process each line.

Alternatively, use find with -exec to process each file.

But for the purpose of getting the filename, perhaps using a while loop with read.

So:

find "$DIR" -type f | while read -r file; do
    # process each file
done

But need to make sure that the filenames are properly read. For example, if a filename has spaces, read -r will handle it.

Now, inside the loop, for each file, get the basename.

filename=$(basename "$file")

Then, check if the filename has a dot.

if [[ "$filename" == *.* ]]; then
    ext="${filename##*.}"
else
    ext="(none)"
fi

Then, increment the count for that extension.

But in Bash, we can use an associative array for counts. So:

declare -A counts

Then, for each ext, counts[$ext]=$(( counts[$ext] + 1 )).

Once all files are processed, we need to output each line.

So, for each key in counts, print the key and the value.

Then, sort the lines.

But how to loop through the keys of the associative array.

In Bash, we can do:

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done

But then, we need to sort those lines.

So the code would be:

find "$DIR" -type f | while read -r file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; then
        ext="${filename##*.}"
    else
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

Then, after processing all files:

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -nrk1,1 -k2,2

Wait, but the first field is the extension, but the count is the second field. Wait, no. The line is "ext count", so the first field is the extension, the second is the count. So the sort command should sort by the count (second field) descending, then by the extension (first field) ascending.

Wait, the sort command:

sort -nrk2,2 -k1,1

Wait, the -k2,2 is for the count, which is numeric. So -n for numeric sort. Then, for the same count, sort by the extension (first field) in ascending order.

So the correct sort command is:

sort -nrk2,2 -k1,1

Wait, but the first key is the count, then the extension. Let me think.

The lines are like:

txt 5

gz 3

none 2

So, the first field is the extension, the second is count.

We want to sort by count descending, then extension ascending.

So, the first key is the count (second field), then the extension (first field).

So the sort command should be:

sort -nrk2,2 -k1,1

But the -k1,1 is for the first field (extension), which is to be sorted in ascending order when counts are equal.

Yes.

So the code would be:

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -nrk2,2 -k1,1

Wait, but the first key is the count (second field), so -k2,2. Then, for the same count, sort by the first field (extension) in ascending order.

Yes.

But the sort command can be written as:

sort -nr -k2,2 -k1,1

But perhaps the -k2,2 is the primary key (count), and -k1,1 is the secondary key (extension).

So, the code would be:

Now, putting it all together.

First, check for the DIR argument.

if [ -z "$1" ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: Not a directory" >&2
    exit 1
fi

Then, process the files.

But in the loop, the find command may have issues with filenames containing spaces or newlines. But assuming that filenames do not contain newlines, which is standard.

Now, the code:

declare -A counts

find "$DIR" -type f | while read -r file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; then
        ext="${filename##*.}"
    else
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

Then, output the counts.

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -nrk2,2 -k1,1

Wait, but the 'sort' command's keys are 1-based. So, the first field is the extension, the second is the count. So:

sort -k2,2nr -k1,1

Wait, the -k2,2nr means sort the second field numerically, and then the first field in default order (ascending). But the -k2,2nr is the same as -nrk2,2.

So the command can be written as:

sort -k2,2nr -k1,1

But perhaps the correct way is to use:

sort -nr -k2,2 -k1,1

But I think the correct way is to use:

sort -nr -k2,2 -k1,1

But let me test. For example, if two lines have same count, then the first field (extension) is sorted in ascending order.

Yes.

So the code for the sort is:

sort -nr -k2,2 -k1,1

But in the code, the lines are generated as "extension count".

Now, putting all together.

Now, testing edge cases.

What if the directory is not a directory? The script checks for that.

What if the directory is empty? Then no files, so no output.

What about files with multiple dots, like "file.tar.gz"?

The last dot is the one before the extension, so ext is "gz".

What about a file named "file.tar.gz" in the directory?

Yes.

What about a file named "file" (no dot)? Then extension is (none).

Now, code.

But in the code, the 'find' command may have issues with filenames containing spaces. But using read -r should handle that, as each line is read as a single argument.

Now, the code:

Putting it all together.

So the script:

#!/bin/bash

if [ -z "$1" ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: Not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f | while read -r file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; then
        ext="${filename##*.}"
    else
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -nr -k2,2 -k1,1

Wait, but the 'sort' command's keys are:

-k2,2: sort by the second field (count) numerically, in reverse order (descending).

Then, -k1,1: sort by the first field (extension) in ascending order.

Yes.

But the 'sort' command may need to have the -k2,2 as the primary key, and -k1,1 as the secondary.

But the way the options are given, the order is important. So the command is:

sort -nr -k2,2 -k1,1

Wait, the -nr is for the first key? Or is it that the -k2,2 is the first key?

Wait, the options for sort are processed in the order given. So, the -k2,2 is the first key, and -k1,1 is the second key.

But the -nr is for the first key? Or is it that the -k2,2 is the first key, and the -nr applies to it?

Actually, the -k2,2 is the first key. The -nr is for the first key. Wait, no. The -k options are for the keys. The -n is for numeric sort, and -r is for reverse. So if you have:

sort -k2,2nr -k1,1

It would sort by the second field numerically in reverse order, then by the first field in default order.

But in our code, the command is:

sort -nr -k2,2 -k1,1

Which is equivalent to:

sort -k2,2nr -k1,1

So, the first key is the second field (count), sorted numerically in reverse order (descending), then the first key (extension) sorted in ascending order.

Yes.

So that's correct.

Testing this code.

Another thing: the 'find' command may have issues with filenames that have spaces. For example, if a file is named "hello world.txt", then basename would be "hello world.txt", and the extension would be "txt".

Yes. So that's handled.

What about a file named "file.tar.gz"?

basename is "file.tar.gz", the last dot is before "gz", so ext is "gz".

Yes.

Another edge case: a file named "file.tar.gz.tar" would have extension "tar".

Yes.

Now, the code seems to handle that.

Now, the code should be written as a Bash script. The first line is #!/bin/bash.

Now, putting it all together.

So the code is:

The code block is:

```bash
#!/bin/bash

if [ -z "$1" ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: Not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f | while read -r file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; then
        ext="${filename##*.}"
    else
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -nr -k2,2 -k1,1
```

Wait, but the 'sort' command's keys are -k2,2 and -k1,1. So, the command is:

sort -nr -k2,2 -k1,1

But the -nr applies to the first key? Or is it that the -k2,2 is the first key, and the -nr applies to it?

Yes. The -nr is a flag that applies to the first key. So the first key is the second field (count), sorted numerically in reverse order. Then the second key is the first field (extension), sorted in default order (ascending).

Yes.

So this code should work.

Now, test case: suppose there are files with extensions .txt, .txt, .jpg, .png, and (none).

The counts would be:

txt 2

jpg 1

png 1

none 1

The output should be sorted by count descending, then extension ascending.

So the order would be:

txt 2

jpg 1

none 1

png 1

Wait, no. Because for count 1, the extensions are jpg, none, png. So sorted by extension ascending: jpg, none, png.

So the output would be:

txt 2

jpg 1

none 1

png 1

But the code would output:

for each line:

txt 2

jpg 1

png 1

none 1 ?

Wait, depends on the order in which the keys are processed. The for loop over the keys of the associative array. The order of keys in an associative array is not guaranteed. So the code may output the keys in any order, but then the sort command will arrange them correctly.

Yes. So the code is correct.

Another possible issue: when a file has multiple dots, like "file.tar.gz", the last dot is the one before "gz", so the extension is "gz".

Yes.

Another possible mistake: the code uses 'basename' but the file path may have directories. For example, if the file is in a subdirectory, the 'basename' gives the filename. So that's correct.

Yes.

Thus, the code should work.
</think>

```bash
#!/bin/bash

if [ -z "$1" ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: Not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f | while read -r file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; then
        ext="${filename##*.}"
    else
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -nr -k2,2 -k1,1
```