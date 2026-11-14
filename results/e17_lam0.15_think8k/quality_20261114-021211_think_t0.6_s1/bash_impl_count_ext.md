<think>
Okay, I need to write a Bash script that takes a directory as an argument. Let me think about the steps.

First, check if the argument is provided and is a directory. If not, print an error to stderr and exit with code 1. So I'll start with checking $1. Use -d test for directory.

Then, I need to process all regular files under DIR recursively. So find command with -type f. But wait, find can traverse directories. So maybe use find DIR -type f.

For each file, extract the extension. The extension is the part after the last dot. If there's no dot, it's (none). Also, the extension should be lowercase.

How to extract that? For a filename, I can use basename to get the filename, then use parameter expansion. Like, for a file name, say "file.tar.gz", the extension is "gz". For "file", it's (none).

So for each file, do something like:

filename=$(basename "$file")
ext="${filename##*.}" 

But if there's no dot, then ext would be the whole filename. So we need to check if ext is empty. Wait, if the filename is "file", then ${filename##*.} would be "file", because there's no dot. So in that case, we need to treat it as (none).

So maybe:

if [[ "$filename" == *.* ]]; then
    ext="${filename##*.}"
else
    ext="(none)"
fi

But wait, what if the filename ends with a dot, like "file."? Then the extension would be empty. So in that case, it's also considered as (none). But according to the problem statement, files with no dot are counted under (none). So if the filename has a dot but the extension is empty, like "file.", then it's considered as (none) as well?

Wait, the problem says: "the text after the last dot of the file name, converted to lowercase; files whose name has no dot are counted under (none)". So if the file name has a dot but the part after the last dot is empty, like "file.", then that's considered as (none) as well. Because the text after the last dot is empty, so it's not a valid extension. So in that case, we should treat it as (none).

So how to handle that. Let's think: for the filename, split on the last dot. So for "file.tar.gz", the extension is "gz". For "file.", the extension is empty. For "file", it's (none). So the condition is: if the filename contains at least one dot, then take the part after the last dot. Otherwise, (none). But if the part after the last dot is empty, like in "file.", then it's considered as (none).

So maybe:

filename=$(basename "$file")
if [[ "$filename" == *.* ]]; then
    ext="${filename##*.}"
    if [[ -z "$ext" ]]; then
        ext="(none)"
    else
        ext="${ext,,}"
    fi
else
    ext="(none)"
fi

Wait, but if the filename is "file.tar.", then the extension is empty. So in that case, we set ext to (none). But if the filename is "file.tar.gz", then ext is "gz", which is lowercase.

But the problem says to convert the extension to lowercase. So even if the original extension is uppercase, we make it lowercase.

So in the code, after extracting the extension, we need to convert it to lowercase. But if the extension is (none), then it's already in lowercase.

So the steps for each file:

1. Get the base name of the file (without directory path).
2. Check if there's at least one dot in the base name.
3. If yes, take the part after the last dot. If that part is empty, set to (none). Else, convert to lowercase.
4. If no dot, set to (none).

Once we have the extension, we need to count how many times each extension occurs.

So we can use a associative array in bash to count. Or use sort and uniq.

But since we need to sort by count descending, then by extension ascending, maybe we can collect all the extensions, sort them with the count, and then output.

So the plan:

- Use find to get all regular files in DIR recursively.
- For each file, process as above to get the extension.
- Count the occurrences of each extension.
- Sort the counts in descending order, and for same counts, sort extensions in ascending order.
- Print each line as <extension> <count>.

Now, how to implement this in bash.

First, check the argument:

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

Then, process the files.

We can loop over all files with find:

find "$1" -type f | while read -r file; do
    # process each file
done

But since filenames may contain spaces, using read -r is okay as long as we read the entire line.

Inside the loop:

filename=$(basename "$file")
# process filename to get extension

Then, increment the count for that extension.

We can use an associative array for counts. In bash, declare -A counts.

So:

declare -A counts

Then, for each extension, do counts[$ext]=$((${counts[$ext]}+1))

Once all files are processed, we need to output the counts.

So, for each key in counts, we have the count.

Then, sort them by count descending, then extension ascending.

How to do that in bash.

We can generate a list of lines like "extension count", then sort.

For example:

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1

Wait, the sort command: -k2,2nr means sort by the second field numerically in reverse order (descending). Then -k1,1 for the first field in ascending order.

But in the problem statement, the lines should be sorted by count descending, then by extension ascending.

Yes, that's correct.

So putting it all together.

But wait, the extension in the output should be in lowercase, and (none) is a valid extension.

Now, let's code this.

But in the loop, for each file, we process the filename.

Let me write the code step by step.

First, check the argument:

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

Then, initialize the associative array:

declare -A counts

Then, process each file:

find "$1" -type f | while read -r file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; then
        ext="${filename##*.}"
        if [[ -z "$ext" ]]; then
            ext="(none)"
        else
            ext="${ext,,}"
        fi
    else
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

Then, output the counts:

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1

Wait, but when we have the same count, the extensions are sorted in ascending order. For example, if two extensions have the same count, the one with the lex smaller comes first.

Yes, the sort command with -k1,1 will sort the first field (extension) in ascending order.

But what about the (none) extension? It will be treated as a normal string, so it will be sorted correctly.

Now, test cases.

Test case 1: DIR is a directory with files.

For example, a file named "test.txt", another "test.TXT", and "test.tar.gz", and "file".

Then, the extensions are:

test.txt -> txt

test.TXT -> txt (lowercase)

test.tar.gz -> gz

file -> (none)

So counts would be:

txt: 2

gz: 1

none: 1

Then, sorted by count descending: txt (2), gz (1), none (1). Then, for same counts, extensions are sorted. So gz comes before none? Because 'gz' is lex smaller than 'none'? Let's see: 'gz' vs 'none' — 'g' comes before 'n', so yes. So the output would be:

txt 2

gz 1

none 1

Another case: two files with same extension, but different case. Like "File.TXT" and "file.txt" — both become "txt".

Another case: a file named "data.tar." — the extension is empty, so treated as (none).

What about a file named "data.tar.gz.bak"? The extension is "bak".

So the code seems to handle that.

Now, what about if the directory is not provided? Like, if the script is called without arguments, then $1 is empty, and the check will trigger the error.

Another case: DIR is a file, not a directory. For example, if the argument is a file, then [ ! -d "$1" ] is true, so error.

Now, the code should handle all that.

But wait, in the find command, when we use find "$1" -type f, it will list all regular files under DIR, recursively. That's correct.

Now, what about filenames with spaces? The read -r file will handle that, because find outputs the full path, and read will read the entire line. So for example, if a file is named "hello world.txt", the basename is "hello world.txt", and the code processes it correctly.

Yes, because the basename is the last component of the path. So even if the file has spaces in the name, basename will get the correct name.

So the code should work.

Now, putting it all together into the script.

The script should be:

#!/bin/bash

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

declare -A counts

find "$1" -type f | while read -r file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; then
        ext="${filename##*.}"
        if [[ -z "$ext" ]]; then
            ext="(none)"
        else
            ext="${ext,,}"
        fi
    else
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1

But wait, the loop for the counts: when we do for ext in "${!counts[@]}"; do ... done, it iterates over all keys in the associative array. But the order is not guaranteed. However, the sort command will handle the ordering.

Now, test the code.

Another thing: the output should have the extension in lowercase, and (none) is lowercase.

Yes, because in the case where the extension is (none), it's set to that string, which is lowercase.

Now, what about if the extension is empty? Like "file." — then the code sets ext to (none).

Yes.

So this should handle all cases.

Now, write the code as a script. The script needs to be a single fenced code block.

So the final code is:

```bash
#!/bin/bash

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

declare -A counts

find "$1" -type f | while read -r file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; then
        ext="${filename##*.}"
        if [[ -z "$ext" ]]; then
            ext="(none)"
        else
            ext="${ext,,}"
        fi
    else
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1
```

I think that's correct. Let me check for possible errors.

- The find command: if DIR is a directory, find will process it.

- The read -r file: handles filenames with spaces.

- The basename command: correct.

- The extension processing: correct.

- The associative array: yes.

- The sorting: yes.

Yes, this should work.
</think>

```bash
#!/bin/bash

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

declare -A counts

find "$1" -type f | while read -r file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; then
        ext="${filename##*.}"
        if [[ -z "$ext" ]]; then
            ext="(none)"
        else
            ext="${ext,,}"
        fi
    else
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1
```