<think>
Okay, I need to write a Bash script that takes a directory as an argument and counts the file extensions in that directory recursively. Let me think about how to approach this.

First, the script should check if the provided DIR is a valid directory. If not, output an error to stderr and exit with code 1. So I'll start by checking if the argument exists and is a directory. Using -d test in Bash for that.

Next, I need to process all regular files under DIR recursively. So I can use find command with -type f to get all files. Then, for each file, extract the extension. The extension is the part after the last dot. If there's no dot, it's (none). Also, the extension should be lowercase.

How to extract the extension? Using basename to get the filename, then using parameter expansion. For example, for a filename like "file.tar.gz", the extension is "gz". So using ${filename##*.} gives the part after the last dot. But if there's no dot, ${filename##*.} would be the whole filename. So I need to check if the filename contains a dot. Wait, but maybe even if there's a dot, if it's the only part, like "file.", then the extension would be empty. Hmm, but according to the problem statement, files with no dot are counted under (none). So for a filename like "file", the extension is (none). For "file.tar", it's "tar". For "file.tar.gz", it's "gz".

So the process is: take the filename, split on the last dot. If there's at least one dot, take the part after. Otherwise, (none). Also, convert that part to lowercase.

So for each file, process the filename:

filename=$(basename "$file")

Then, extension_part=${filename##*.}

If the extension_part is empty, then it's (none). Wait, no. Let me think. Suppose the filename is "file.tar.gz", then ${filename##*.} is "gz". If the filename is "file.tar", then it's "tar". If the filename is "file", then ${filename##*.} is "file". So in that case, we need to check if the original filename has a dot. How?

Alternative approach: split the filename into name and extension. For example:

if [[ "$filename" == *.* ]]; then
    extension=${filename##*.}
else
    extension="(none)"
fi

But then, we need to make sure that the extension is lowercase. So after getting the extension, convert to lowercase.

Wait, but in the case where the filename has multiple dots, like "file.tar.gz", the extension is "gz", which is already lowercase. But if the filename is "File.Txt", then the extension is "Txt", which we need to convert to lowercase. So after getting the extension_part, we can do:

extension="${extension_part,,}"

But wait, if the extension_part is "(none)", then we need to make sure that's lowercase. But "(none)" is already lowercase. So maybe that's okay.

Wait, no. Because in the case where the filename has no dot, the extension_part is the entire filename, which could have uppercase letters. For example, "File" would have extension_part "File", which we need to convert to lowercase. So the logic would be:

for each file:
    filename = basename(file)
    if filename contains a dot:
        extension_part = filename after last dot
    else:
        extension_part = "(none)"
    extension = lowercase(extension_part)

Wait, but in the case where the filename is "file.tar.gz", the extension_part is "gz", which is lowercase. But if the filename is "file.TXT", the extension_part is "TXT", which we need to convert to lowercase. So yes, we need to lowercase the extension_part regardless.

So the steps are:

1. For each file in DIR recursively:
   a. Get the basename of the file.
   b. Check if there is at least one dot in the basename.
   c. If yes, split into name and extension_part (after last dot).
   d. Else, extension_part is "(none)".
   e. Convert extension_part to lowercase.
   f. Increment count for that extension.

Once all files are processed, we need to output each extension with its count, sorted by count descending, then extension ascending.

So how to collect the counts? Using associative array in Bash.

Initialize an associative array counts.

Then, for each file, process the extension as above, and do counts["$extension"]=$((counts["$extension"] + 1)).

Once all files are processed, loop through the counts array, and print each line as <extension> <count>.

Then sort the lines by count descending, then extension ascending.

How to sort? Using sort with -nr for numeric reverse and then -k2,2 for the count, then -k1,1 for the extension.

Wait, but the sort command can take multiple keys. So:

sort -t ' ' -k2,2nr -k1,1

But the lines are in the format <extension> <count>, so the first field is the extension, second is count.

So the command would be:

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t ' ' -k2,2nr -k1,1

But wait, the key for count is the second field, and the key for extension is the first. So the sort command would sort first by count descending (because -nr), then by extension ascending (since -k1,1 is default ascending).

Yes.

Putting it all together:

Check if DIR is provided and is a directory.

Then find all regular files under DIR recursively.

For each file, process as above.

Now, handling filenames with spaces. Since we are using basename, which should handle that correctly. For example, if the file is "/path/to/file with space.txt", basename would be "file with space.txt".

But when using find, we need to pass the full path, and then basename. So in the find command, we can use -print0 to handle filenames with newlines, but since the problem says file names may contain spaces, but not newlines (assuming), maybe it's okay. But to be safe, using -print0 and then processing with read -d '' would be better.

Wait, but in the script, when using find, if we do something like:

find "$DIR" -type f -exec basename {} \; | process

But that would pass the basename of each file. However, if the filename has spaces, the basename is correct. For example, if the file is "my file.txt", then basename would be "my file.txt".

But when using find with -exec, if we do:

find "$DIR" -type f -exec basename {} \;

Then each filename is processed correctly. So that's okay.

But perhaps better to use -print0 and then read with -d '' to handle filenames with spaces and newlines. But maybe for this problem, it's sufficient.

So the find command would be:

find "$DIR" -type f -exec basename {} \;

But wait, that would process each file's basename. So for each file, we get the basename, then process it.

So the code steps:

Check DIR is valid.

Then:

find "$DIR" -type f | while read -r filename; do
    # process filename
done

Wait, but using read with a while loop may not handle filenames with newlines. So better to use find with -print0 and read -d ''.

So:

find "$DIR" -type f -print0 | while IFS= read -r -d '' filename; do
    # process filename
done

That way, filenames with spaces or newlines are handled correctly.

So inside the loop:

filename=$(basename "$filename") ?

Wait, no. Because the filename variable already is the basename. Wait, no. Wait, when we do find "$DIR" -type f, the filename variable is the full path. For example, if the file is /path/to/file.txt, then the filename variable is "/path/to/file.txt". Then, we can take the basename of that, which is "file.txt".

So inside the loop:

basename_filename=$(basename "$filename")

Then process that.

So:

basename_filename=$(basename "$filename")

Then check if basename_filename contains a dot.

So:

if [[ "$basename_filename" == *.* ]]; then
    extension_part="${basename_filename##*.}"
else
    extension_part="(none)"
fi

Then, convert to lowercase:

extension="${extension_part,,}"

Then, increment counts["$extension"].

So the code would be:

declare -A counts

while IFS= read -r -d '' filename; do
    basename_filename=$(basename "$filename")
    if [[ "$basename_filename" == *.* ]]; then
        extension_part="${basename_filename##*.}"
    else
        extension_part="(none)"
    fi
    extension="${extension_part,,}"
    counts["$extension"]=$((counts["$extension"] + 1))
done < <(find "$DIR" -type f -print0)

Then, after processing all files, output the counts sorted.

So:

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t ' ' -k2,2nr -k1,1

Putting it all together.

Now, handling the error case: if DIR is missing or not a directory.

So:

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

So the full script:

#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f -print0 | while IFS= read -r -d '' filename; do
    basename_filename=$(basename "$filename")
    if [[ "$basename_filename" == *.* ]]; then
        extension_part="${basename_filename##*.}"
    else
        extension_part="(none)"
    fi
    extension="${extension_part,,}"
    counts["$extension"]=$((counts["$extension"] + 1))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t ' ' -k2,2nr -k1,1

Wait, but what about files with multiple dots? Like "file.tar.gz" becomes "gz", which is correct.

Testing this script:

Suppose DIR has:

file1.txt
file2.txt
file3.jpg
file4
file5.tar.gz
file6.tar.gz

Then counts would be:

txt: 2
jpg:1
none:1
gz:2

Then sorted by count descending, then extension ascending:

gz 2
txt 2
jpg 1
none 1

Wait, but when sorted by count descending, then extension ascending. So for same counts, extension is sorted in ascending order. So txt comes before gz? No, because "gz" is lex order after "txt". Wait, "gz" starts with 'g', "txt" starts with 't', so "gz" comes before "txt" in lex order. So in the example, gz has count 2, txt has count 2. So sorted by count descending, then extension ascending, the order would be gz, txt, jpg, none.

Yes.

So the code should work.

Another test case: a file named "File.TXT" would have extension_part "TXT", converted to lowercase "txt".

Yes.

Edge cases: files with no extension, like "file", counted under (none). Files with multiple dots, like "a.b.c" becomes "c".

Another edge case: filename is ".hiddenfile" (starts with dot). basename is ".hiddenfile", which has a dot, so extension_part is "hiddenfile", converted to lowercase.

Yes.

So the code should handle all cases.

Now, putting it all together into a Bash script.

Make sure to use the correct syntax for the associative array.

Also, note that the script must take exactly one argument, DIR.

So the code is as written above.

Now, check for the case where DIR is not provided. For example, if the user runs the script without any arguments. But the problem says the script takes one argument DIR. So the script should check if $1 is provided. Wait, in the current code, if DIR is not provided, then DIR is empty, and [ ! -d "$DIR" ] would be true, and print error. But what if the user runs the script with no arguments? Then DIR is empty, and the error message says "Error: is not a directory".

But according to the problem statement, the script takes one argument DIR. So perhaps we should check that $# is 1.

So adding:

if [ $# -ne 1 ]; then
    echo "Usage: $0 DIR" >&2
    exit 1
fi

But the problem says "If DIR is missing or not a directory print an error to stderr and exit 1."

So if DIR is missing (i.e., no argument), then it's an error. So the code should check if $1 exists and is a directory.

So the code should first check if the argument is provided. Otherwise, if DIR is not provided, then [ ! -d "$DIR" ] will be true, and error.

But in the code, DIR is assigned to $1. So if the user runs the script with no arguments, DIR is empty. Then [ ! -d "$DIR" ] is true, and error.

So that's okay. So the code handles that case.

So the complete code is:

#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f -print0 | while IFS= read -r -d '' filename; do
    basename_filename=$(basename "$filename")
    if [[ "$basename_filename" == *.* ]]; then
        extension_part="${basename_filename##*.}"
    else
        extension_part="(none)"
    fi
    extension="${extension_part,,}"
    counts["$extension"]=$((counts["$extension"] + 1))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t ' ' -k2,2nr -k1,1

Yes.

Now, check if the code is correct.

Another thing: when using declare -A counts, it's necessary to have bash version that supports associative arrays. But assuming that the environment supports it.

Yes, this should work.

So the final code is as written.
</think>

```bash
#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f -print0 | while IFS= read -r -d '' filename; do
    basename_filename=$(basename "$filename")
    if [[ "$basename_filename" == *.* ]]; then
        extension_part="${basename_filename##*.}"
    else
        extension_part="(none)"
    fi
    extension="${extension_part,,}"
    counts["$extension"]=$((counts["$extension"] + 1))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t ' ' -k2,2nr -k1,1
```