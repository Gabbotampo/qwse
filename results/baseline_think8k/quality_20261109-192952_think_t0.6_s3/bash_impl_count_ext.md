<think>
Okay, I need to write a Bash script that takes a directory as an argument. Let me think about the requirements step by step.

First, the script should check if the provided DIR is a valid directory. If not, it should print an error to stderr and exit with code 1. So I'll start by checking if the argument is given. Then, check if it's a directory using -d test.

Next, the main task is to process all regular files under DIR recursively. For each file, I need to determine its extension. The extension is the part after the last dot, converted to lowercase. If there's no dot, it goes under (none).

So how to extract the extension? For each file name, I can use basename to get the file name, then use parameter expansion to get the part after the last dot. For example, using ${filename##*.} to get the extension. But if there's no dot, this would give the whole name. Wait, but in that case, we need to count it under (none). So maybe check if the extension is empty or not. Wait, no. For example, a file named "file" would have no dot, so the extension is (none). But a file named "file.tar.gz" would have extension 'gz'.

So for each file, I need to process its name. Let's think about using a loop with find. Find all regular files in DIR recursively. So find $DIR -type f.

For each file found, get its name. Then process the name to get the extension. Let me think about how to do that in Bash.

Using basename might not be necessary if I use the full path. Wait, but the file name could have spaces. So using the full path might be better. Wait, but when using find, the -printf option can output the full path. Or maybe use the -name option with a pattern. Wait, perhaps using find with -print0 and then processing each file.

Alternatively, for each file found by find, we can process the name. For example:

find $DIR -type f -exec bash -c 'process_file "$1"' {} \;

But maybe better to use a loop with find. Let me think.

So, the plan is:

1. Check if DIR is a valid directory. If not, error and exit.

2. Use find to get all regular files under DIR recursively.

3. For each file, extract the extension.

4. Count occurrences of each extension.

5. Sort by count descending, then extension ascending.

Now, how to handle the extension extraction. For a file name, say "test.txt", the extension is 'txt'. For "test.tar.gz", it's 'gz'. For "test", it's (none).

So, for each file name, I can split on the last dot. Let's think in Bash. For a given file name, we can do:

filename=$(basename "$file")  # Wait, but maybe the full path is better. Wait, if the file is in a subdirectory, the basename would be the file name. But maybe we can use the full path. Wait, but when using find, the file name passed to the script is the full path. So maybe using the full path is better. Wait, but the extension is based on the file name, not the path. So for example, "dir/file.txt" would have the same extension as "file.txt".

So, for each file, we can take the base name (without directory) to get the file name. Wait, but maybe the full path is better. Let me think. For example, if the file is in a directory with spaces, like "my dir/file.txt", then the base name is "file.txt". So, using basename is okay.

But perhaps using the full path and then processing the name. Let me think. Let's take the full path, then extract the base name. For example, using basename "$file" to get the file name.

So, for each file found by find, we can do:

file_name=$(basename "$file")

Then, process file_name to get the extension.

So, for the extension:

if [[ "$file_name" == *.* ]]; then
    extension="${file_name##*.}"
else
    extension="(none)"
fi

Wait, but what if the file name is something like "file.tar.gz"? The last dot is before 'gz', so that's correct. But what if the file name is "file.tar.gz.1"? Then the extension would be '1'.

Yes, that's correct. So the code for extracting the extension is as above.

Once we have the extension, we can count how many times each extension occurs.

So, we can use a associative array in Bash to count the extensions.

But since Bash versions may vary, perhaps using a regular array and a loop.

Alternatively, using sort and uniq.

But for a script, using a associative array might be easier.

So, steps:

Initialize a declare -A counts.

Then, for each file, process the extension, and increment counts[extension] by 1.

Once all files are processed, we need to output each extension and count, sorted by count descending, then extension ascending.

So, for the output, we can loop through the counts, and for each, print <extension> <count>.

But how to sort them.

The sort command can be used. For example:

We can generate a list of lines like "extension count", then sort with:

sort -t' ' -k2,2nr -k1,1

Wait, the -k2,2nr means sort by the second field numerically in reverse order (so highest first), then by the first field (extension) in normal order (ascending).

So, after generating all the lines, we can sort them with that command.

But how to generate the lines.

So, in the script:

After processing all files, we can loop through the keys of the associative array, and for each, echo "$extension $count".

But how to get the keys. In Bash, we can use:

for ext in "${!counts[@]}"; do ... done

But then, the order is not guaranteed. So we need to sort them.

So, the steps would be:

- For each file, process the extension and count.

- Then, generate a list of extension and count.

- Sort that list by count descending, then extension ascending.

So, putting it all together.

Now, let's think about the code structure.

First, check if DIR is provided and is a directory.

if [ -z "$1" ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

if [ ! -d "$1" ]; then
    echo "Error: '$1' is not a directory" >&2
    exit 1
fi

Then, process the files.

We can use find to get all regular files.

find "$1" -type f | while read -r file; do
    # process each file
done

Wait, but using read with find can have issues if filenames have newlines. So perhaps better to use -print0 and then read with -d '\0'.

But for simplicity, maybe assuming that filenames don't have newlines. But to be safe, perhaps use null terminators.

So:

find "$1" -type f -print0 | while IFS= read -r -d '' file; do
    # process each file
done

But then, inside the loop, we need to get the base name.

file_name=$(basename "$file")

Then, process the extension.

So:

if [[ "$file_name" == *.* ]]; then
    ext="${file_name##*.}"
else
    ext="(none)"
fi

Then, increment counts[ext] by 1.

But how to handle the associative array.

declare -A counts

Then, for each ext, counts[$ext]=$(( ${counts[$ext]:-0} + 1 )).

Wait, in Bash, we can do:

counts[$ext]=$(( ${counts[$ext]:-0} + 1 ))

But in the loop, we need to initialize counts.

So, in the script:

declare -A counts

Then, in the loop:

ext=... as above

counts[$ext]=$(( ${counts[$ext]:-0} + 1 ))

Once all files are processed, we need to output each extension and count.

Then, sort them.

So, for each key in counts, output the key and the value.

But how to loop through the keys.

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done

Then, sort this output.

But how to sort. So, the output of the loop is a list of lines, each with extension and count. Then, sort them with:

sort -t' ' -k2,2nr -k1,1

But the sort command needs to process the output of the loop.

So, combining all together:

After processing all files, we can do:

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t' ' -k2,2nr -k1,1

But wait, the sort command may have issues if the count is zero? No, because counts are from files, so counts are at least 1.

Wait, no. The counts are for extensions found in files. So each count is at least 1.

So, the sort command should work.

Putting it all together.

Now, let's test for some cases.

Case 1: a file named "test.txt" → extension is 'txt'.

Case 2: a file named "test.tar.gz" → extension 'gz'.

Case 3: a file named "test" → extension '(none)'.

Another case: a file named "file.tar.gz.1" → extension is '1'.

Now, the code.

Now, putting all together.

But what about files with spaces in their names? The find command with -print0 and read -d '' should handle that.

So, the full script:

#!/bin/bash

if [ -z "$1" ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

if [ ! -d "$1" ]; then
    echo "Error: '$1' is not a directory" >&2

    exit 1
fi

declare -A counts

find "$1" -type f -print0 | while IFS= read -r -d '' file; do
    file_name=$(basename "$file")
    if [[ "$file_name" == *.* ]]; then
        ext="${file_name##*.}"
    else
        ext="(none)"
    fi
    counts[$ext]=$(( ${counts[$ext]:-0} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t' ' -k2,2nr -k1,1

Wait, but the 'sort' command may have issues with the key. Let me check the sort options.

The -k2,2nr means sort by the second field numerically, reverse order (so highest first). Then, -k1,1 means sort by first field in normal order (ascending).

Yes. So, for two entries with same count, the one with lexicographical smaller extension comes first.

But what about the (none) extension? For example, if there are multiple extensions, (none) would be sorted first if the counts are same. But since the sort is by count descending, then extension ascending, that's correct.

Testing this script.

Now, possible edge cases.

What if the directory is empty? Then, no files, so no output.

Another case: a directory with multiple files with same extension.

But the script should count them correctly.

Another case: a file with multiple dots, like "a.b.c" → extension is 'c'.

Another case: a file with no dot → (none).

Now, the script should handle that.

Now, the code is written. Let me check for syntax.

The 'find' command uses -print0, which is correct. The while loop reads with -d ''.

Yes.

But in the loop, the variable 'file' is the full path of the file. Then, basename is used to get the file name.

Yes.

So, the code should work.

Now, testing for the case where the directory is not a directory. For example, if the argument is a file, the script exits with error.

Yes.

Now, the code is written. Let me write the code in the required format.
</think>

```bash
#!/bin/bash

if [ -z "$1" ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

if [ ! -d "$1" ]; then
    echo "Error: '$1' is not a directory" >&2
    exit 1
fi

declare -A counts

find "$1" -type f -print0 | while IFS= read -r -d '' file; do
    file_name=$(basename "$file")
    if [[ "$file_name" == *.* ]]; then
        ext="${file_name##*.}"
    else
        ext="(none)"
    fi
    counts[$ext]=$(( ${counts[$ext]:-0} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t' ' -k2,2nr -k1,1
```