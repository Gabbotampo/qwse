<think>
Okay, I need to write a Bash script that takes a directory as an argument and counts the file extensions in that directory recursively. Let me think about how to approach this.

First, the script should check if the provided argument is a valid directory. If not, it should print an error to stderr and exit with code 1. So I'll start by checking if DIR is given and is a directory.

Then, I need to process all regular files under DIR recursively. For each file, I have to extract the extension. The extension is the part after the last dot. If there's no dot, it's considered (none). Also, the extension should be in lowercase.

How to extract the extension? Maybe using basename and then manipulating the string. For example, using rev to reverse the string, find the last dot, then take the part after that. Or maybe using parameter expansion in Bash.

Let me think: for a filename, I can do something like:

filename="somefile.tar.gz"
extension="${filename##*.}"  # This gives 'gz'

But if there's no dot, then ${filename##*.} would be the whole filename. So for files without dots, we need to categorize them under (none).

So, for each file, I can check if there's a dot. If there is, take the extension part. Else, (none).

Once I have the extension, I need to count how many times each occurs.

I can use a associative array in Bash to keep track of counts. But since Bash versions may vary, maybe using a regular array with keys.

Wait, associative arrays are available in Bash 4.0 and above. Assuming the system supports that.

So, steps:

1. Check if DIR is provided and is a directory. If not, error and exit.

2. Use find to get all regular files in DIR recursively. The find command can be used with -type f.

3. For each file, process its name to get the extension.

4. Increment the count for that extension in the associative array.

5. After processing all files, iterate through the associative array to print each extension and count.

6. Sort the lines by count descending, then by extension ascending.

How to handle the sorting? The counts can be stored as numbers, and then we can sort with sort command. For example, after collecting all the counts, we can output them as lines, then sort with -k1, -nr for numeric reverse sort on the first column, and then -k2 for ascending order of the extension.

Wait, the extensions are in lowercase, and we need to sort by count descending first, then by extension ascending.

So, for each extension, we have a count. We can generate a list of lines like "extension count", then sort with:

sort -k2,2nr -k1,1

Wait, the first key is the count (second field), sorted numerically in reverse (descending), then the first field (extension) sorted in ascending order.

Yes. So the sort command would be:

sort -k2,2nr -k1,1

But the lines need to be in the format "extension count".

So, after processing all files, we can output each extension and its count, then sort.

Now, how to process the files.

Using find, for each file, get the base name (without path), then process.

But the file names may contain spaces, so using find with -print0 and then processing with while read -d $'\0' would be better to handle spaces.

Alternatively, using find with -exec and processing each file.

But maybe using a loop with find.

Let me outline the script:

Check if DIR is given and is a directory.

Then:

find "$DIR" -type f -print0 | while IFS= read -r -d $'\0' file; do
    # process each file
done

Inside the loop, get the base name (without directory path). Using basename.

filename=$(basename "$file")

Then, extract extension.

if [[ "$filename" == *.* ]]; then
    extension="${filename##*.}"
else
    extension="(none)"
fi

But wait, what if the filename has multiple dots? Like "file.tar.gz", the extension is 'gz', which is correct.

But for filenames like "file.tar.gz.123", the extension would be '123'.

Yes, that's correct.

Then, convert the extension to lowercase. Wait, the problem says "converted to lowercase". So if the extension is uppercase, it should be lowercase.

But the example given: the extension is the text after the last dot, converted to lowercase.

So, for example, if the filename is "Test.TXT", the extension would be "txt".

So, we need to make sure that the extension is lowercase.

So, after extracting the extension, we can do:

extension="${extension,,}"

Wait, in Bash, the parameter expansion ${var,,} converts to lowercase. But that's available in Bash 4.0+. So assuming that's okay.

So:

extension="${filename##*.}"
extension="${extension,,}"

But if there's no dot, then the extension is the entire filename, which we then convert to lowercase.

Wait, no. For example, if the filename is "file", then the extension is "file", which is converted to lowercase. But according to the problem, files with no dot are under (none). So the code above is correct.

Wait, the code:

if [[ "$filename" == *.* ]]; then
    extension="${filename##*.}"
    extension="${extension,,}"
else
    extension="(none)"
fi

Yes. But wait, the filename may have multiple dots. For example, "a.b.c" would have extension "c".

So that's correct.

Once we have the extension, we increment the count in the associative array.

So, declare an associative array:

declare -A ext_counts

Then, for each extension, do:

ext_counts["$extension"]=$(( ext_counts["$extension"] + 1 ))

After processing all files, we need to output each key and value.

Then, sort them.

But how to handle the (none) case? It's just another extension.

So, the output is all extensions, including (none), and then sorted.

So, the next step is to generate a list of lines with extension and count, then sort.

So, after the loop, we can do:

for ext in "${!ext_counts[@]}"; do
    echo "$ext ${ext_counts[$ext]}"
done | sort -k2,2nr -k1,1

Wait, the sort command will sort by the second field (count) in reverse numerical order, then by the first field (extension) in ascending order.

Yes.

But we need to make sure that the (none) is considered as a normal extension.

Now, let's put all together.

First, check the argument:

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

Then, set DIR to $1.

Then, use find to process all regular files.

But wait, the find command may have to handle filenames with spaces. Using -print0 and read -d $'\0' is better.

So:

DIR="$1"

find "$DIR" -type f -print0 | while IFS= read -r -d $'\0' file; do
    # process file
done

Inside the loop:

filename=$(basename "$file")

Then, check for dot.

But what if the filename is like "file.tar.gz", then basename is "file.tar.gz".

So, the code for extension:

if [[ "$filename" == *.* ]]; then
    extension="${filename##*.}"
    extension="${extension,,}"
else
    extension="(none)"
fi

Then, increment the count.

Now, the associative array.

But in Bash, associative arrays need to be declared before use.

So, in the script:

declare -A ext_counts

Then, in the loop:

ext_counts["$extension"]=$(( ext_counts["$extension"] + 1 ))

But what if the extension is not present? The default is 0, so adding 1.

Yes.

Once done, output the counts.

Now, the problem says to sort by count descending, then by extension ascending.

So, the output lines are in the format <extension> <count>.

So, after the loop, we can loop through the keys and print.

But the order of keys in an associative array is not guaranteed. So we need to sort them.

So, the code after the loop:

for ext in "${!ext_counts[@]}"; do
    echo "$ext ${ext_counts[$ext]}"
done | sort -k2,2nr -k1,1

But wait, the sort command will sort numerically the second field (count) in reverse order, then the first field (extension) in ascending order.

Yes.

Now, putting all together.

But also, need to handle the case where the directory is not a directory.

So the script:

#!/bin/bash

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

DIR="$1"
declare -A ext_counts

find "$DIR" -type f -print0 | while IFS= read -r -d $'\0' file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; then
        extension="${filename##*.}"
        extension="${extension,,}"
    else
        extension="(none)"
    fi
    ext_counts["$extension"]=$(( ext_counts["$extension"] + 1 ))
done

for ext in "${!ext_counts[@]}"; do
    echo "$ext ${ext_counts[$ext]}"
done | sort -k2,2nr -k1,1

Wait, but what about the case where the filename is something like "a.b.c"? The extension is "c", correct.

Testing with some examples.

Let me think of a test case.

Suppose DIR has:

file1.txt
file2.txt
file3.doc
file4
file5.tar.gz
file6.tar.gz.1

Then, the counts would be:

txt: 2
doc: 1
none: 1
gz: 1
1: 1

Wait, for file6.tar.gz.1, the extension is "1".

But in the output, the lines would be:

txt 2
doc 1
gz 1
1 1
none 1

Then sorted by count descending, then extension ascending.

So the order would be:

txt 2
doc 1
gz 1
1 1
none 1

Wait, but in the sort command, the first key is count (second field), so the first key is sorted descending. Then, for same counts, the extension is sorted ascending.

In this case, all counts except txt are 1. So the extensions are sorted in ascending order.

The extensions are: doc, 1, none, gz.

Wait, no. The extensions are: doc, gz, 1, none.

Wait, the extensions are:

txt: 2

doc:1

gz:1

1:1

none:1

So when sorted, the count is 2 first, then the rest with count 1. For count 1, the extensions are sorted in ascending order.

The extensions for count 1 are: doc, 1, none, gz.

Wait, in alphabetical order:

1 comes before doc? No, '1' is a string. So the order would be:

1, doc, gz, none.

Wait, '1' is ASCII 49, 'd' is 100, 'g' is 103, 'n' is 110. So 1 comes first, then doc, then gz, then none.

So the sorted lines would be:

txt 2

1 1

doc 1

gz 1

none 1

Yes.

So the script would output that.

But in the code, the loop for the extensions is in the order of the keys in the associative array, which is not guaranteed. So the sort command is needed.

Another thing: the (none) is treated as a normal extension, which is correct.

Now, what about files with multiple dots, like "file.tar.gz.123"?

The extension is "123".

Another case: a file named "file.tar.gz.123" would have extension "123".

Yes.

What about a file named "file.tar.gz" with uppercase extension? Like "File.TXT" becomes "txt".

Yes, because of the lowercase conversion.

Now, what about a file named "file.tar.gz" with no dot in the name? Like "file.tar.gz" has a dot, so it's processed correctly.

Another edge case: a file named "file.tar.gz.123" with multiple dots, but the extension is "123".

Now, what if the filename is "file.tar.gz.123" and the extension is "123".

Yes.

So the code should handle that.

Now, what about the case where the directory is not a directory? The script checks with [ ! -d "$1" ].

But what if the argument is a file, but not a directory? For example, if the user passes a file as DIR, then it's not a directory, and the script errors.

Yes.

What if the directory is empty? Then no files, so the output is nothing.

Another case: a file with no extension, like "file", which is counted under (none).

Yes.

Now, the script seems correct.

But I need to make sure that the find command is properly handling the directory.

Also, the script uses the basename command, which removes the directory part, so even if the file is in a subdirectory, the basename is the file name.

Yes.

So, the code should work.

Now, write the script.

Make sure to use the correct syntax.

Also, the script should be written as a Bash script, with shebang line.

So:

#!/bin/bash

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

DIR="$1"
declare -A ext_counts

find "$DIR" -type f -print0 | while IFS= read -r -d $'\0' file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; then
        extension="${filename##*.}"
        extension="${extension,,}"
    else
        extension="(none)"
    fi
    ext_counts["$extension"]=$(( ext_counts["$extension"] + 1 ))
done

for ext in "${!ext_counts[@]}"; do
    echo "$ext ${ext_counts[$ext]}"
done | sort -k2,2nr -k1,1

But wait, the sort command uses -k2,2nr which sorts the second field numerically in reverse order.

Yes.

But the keys in the associative array may have (none) as one of them.

Testing this script should work.

Now, what about the case where the extension is empty? For example, a filename like "file."? Then, the extension would be "" (empty string). But according to the problem statement, the extension is the text after the last dot. So for "file.", the extension is empty. But the problem says that files with no dot are counted under (none). So "file." has a dot, so it's extension is empty. So in that case, the extension is empty string, and it would be counted as such. But according to the problem, the extension is the text after the last dot. So for "file.", it's empty. So that's correct.

But the code would process it as:

filename is "file.".

Then, [[ "$filename" == *.* ]] is true, since it has a dot.

extension is "${filename##*.}" which is empty. Then converted to lowercase (still empty). So the extension is empty string. So that would be counted under empty string.

But according to the problem statement, files with no dot are under (none). So this is different. So in this case, "file." has a dot, but the extension is empty. So it's counted as empty string, which is different from (none).

But the problem says: "the text after the last dot of the file name, converted to lowercase; files whose name has no dot are counted under (none)".

So, for a file named "file.", the extension is the text after the last dot, which is empty. So it's counted under empty string, not (none).

So the code is correct.

Another example: "file.tar." would have extension empty.

So the code is correct.

Thus, the script should handle all cases.

Now, the script should be written as a single fenced code block.

So the final code is:

```bash
#!/bin/bash

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

DIR="$1"
declare -A ext_counts

find "$DIR" -type f -print0 | while IFS= read -r -d $'\0' file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; then
        extension="${filename##*.}"
        extension="${extension,,}"
    else
        extension="(none)"
    fi
    ext_counts["$extension"]=$(( ext_counts["$extension"] + 1 ))
done

for ext in "${!ext_counts[@]}"; do
    echo "$ext ${ext_counts[$ext]}"
done | sort -k2,2nr -k1,1
```

That's the complete script.
</think>

```bash
#!/bin/bash

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

DIR="$1"
declare -A ext_counts

find "$DIR" -type f -print0 | while IFS= read -r -d $'\0' file; do
    filename=$(basename "$file")
    if [[ "$filename" == *.* ]]; then
        extension="${filename##*.}"
        extension="${extension,,}"
    else
        extension="(none)"
    fi
    ext_counts["$extension"]=$(( ext_counts["$extension"] + 1 ))
done

for ext in "${!ext_counts[@]}"; do
    echo "$ext ${ext_counts[$ext]}"
done | sort -k2,2nr -k1,1
```