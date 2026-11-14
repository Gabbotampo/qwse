<think>
Okay, I need to write a Bash script that takes a directory as an argument. The script should process all regular files under that directory recursively. For each file, I need to determine its extension based on the last dot in the filename. If there's no dot, it's (none). Then, count how many files there are for each extension. Finally, output each extension and count, sorted by count descending, then extension ascending. Also, handle errors if DIR is missing or not a directory.

First, check if the argument is provided. So, if the number of arguments isn't 1, exit with error. Then check if the given DIR is a directory. If not, print error and exit 1.

Next, process all files in DIR recursively. Use find command to list all regular files. For each file, extract the extension.

How to extract the extension? For a filename like "file.tar.gz", the extension is "gz". For "file", it's (none). So, using basename to get the filename, then using parameter expansion to get the part after the last dot.

In Bash, for a variable $file, we can do ${file##*.} to get the part after the last dot. But if there's no dot, that would be the whole name. So, for each file, we can do:

ext=${file##*.}

Then, if the ext is empty, then it's (none). Wait, no. Wait, if the filename is "file.tar.gz", then ${file##*.} would be "gz". If the filename is "file", then ${file##*.} is "file", so we need to check if the original filename contains a dot. Wait, maybe we can check if the ext is the same as the original filename. For example, if the filename is "file", then ${file##*.} is "file", which is the same as the original. So, in that case, we can check if the ext is equal to the original filename. Wait, but how?

Alternatively, maybe we can check if the original filename has a dot. For example:

original=$(basename "$file")
ext=${original##*.}
if [[ "$original" == "$ext" ]]; then
    extension="(none)"
else
    extension="$ext"
fi

Wait, but that's not quite right. Let's think. For example, if the original is "file.tar.gz", then ext is "gz", and original is not equal to ext. So that's correct. If original is "file", then ext is "file", so original == ext, so we set extension to (none). That's correct. But what if the filename is "file.tar"? Then ext is "tar", original is "file.tar", which is not equal to ext. So that's correct. So that logic works.

So, for each file, process its basename, get the ext, then check if the original name equals the ext. If yes, then (none), else the ext.

Once we have the extension, we can count the occurrences.

So, using find to process all regular files. The find command can be:

find "$DIR" -type f -exec basename {} \; | ... ?

Wait, but basename is relative to the current directory. Wait, if we use find with -exec basename {} \; then it would give the basename of each file, but if the file is in a subdirectory, the basename is just the filename. So that's correct. Because we need to process the filename as it is, regardless of the path.

Wait, but the full path is needed to get the filename. Wait, no. Because for example, if the file is /path/to/file.txt, then basename would be file.txt. So, using find with -exec basename {} \; would give the filename. So that's correct.

So, the plan is:

- Use find to get all regular files in DIR recursively. For each file, get its basename.

Then, process each basename to get the extension.

Once we have the extensions, count them.

Then, sort by count descending, then extension ascending.

So, how to count? We can use a associative array (in Bash, using declare -A) to count the occurrences.

So:

declare -A ext_counts

Then, for each file's extension, increment the count.

Once all files are processed, loop through the keys of the associative array, and for each, output the extension and count.

But how to process the files.

Putting it all together:

First, check the arguments.

if [ "$#" -ne 1 ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

Then, process all regular files under DIR.

find "$DIR" -type f | while read -r file; do
    # get the basename
    name=$(basename "$file")
    # process name to get extension
    ext=${name##*.}
    if [ "$name" == "$ext" ]; then
        extension="(none)"
    else
        extension="$ext"
    fi
    # increment count for extension
    ext_counts["$extension"]=$((ext_counts["$extension"] + 1))
done

Wait, but the 'find' command with -type f will output the full path of each file. So when we do basename, we get the filename.

But what about spaces in the filename? Because basename handles spaces in the filename, right? Because it's just the last component. So that's okay.

Now, after processing all files, we need to output each extension and count.

But how to loop through the keys of the associative array.

In Bash, you can do:

for ext in "${!ext_counts[@]}"; do
    count=${ext_counts["$ext"]}
    echo "$ext $count"
done

But then we need to sort them by count descending, then extension ascending.

So, we can use sort with the appropriate options.

But how to pass the data to sort.

So, perhaps collect all the lines into a temporary file, then sort.

But in the script, perhaps:

After collecting all counts into the associative array, we can generate a list of lines, then sort.

But how to do that in the script.

So, after processing all files, we can loop through the extensions and print them, then sort.

But the problem is that the order is not sorted yet. So, perhaps:

Generate a list of lines, then sort them.

So:

for ext in "${!ext_counts[@]}"; do
    echo "${ext_counts[$ext]} $ext"
done | sort -nr | cut -d' ' -f2-

Wait, no. Wait, the first field is the count, the second is the extension. So, to sort by count descending, then extension ascending.

So, the command would be:

sort -nr -k1,1 -k2,2

But in the output, the line is "count extension".

So, the command would be:

sort -n -k1,1 -k2,2

Wait, the -n option is for numeric sort. But the first key is the count, which is numeric, and the second key is the extension, which is a string. So, the command would be:

sort -n -k1,1 -k2,2

But the -n option applies to all keys. Wait, maybe:

The command would be:

sort -nr -k1,1 -k2,2

Wait, the -r is for reverse order. So, the first key is count, sorted in reverse (so descending), then the second key is the extension, sorted in ascending order.

But how to do that.

Let me think. The command:

sort -k1,1 -k2,2 -n

But with -n, it will sort numerically for the first key, and lexicographically for the second key.

But since we want the count to be sorted descending, and the extension ascending, the command would be:

sort -k1,1 -k2,2 -nr

Wait, perhaps:

sort -nr -k1,1 -k2,2

But maybe it's easier to generate the lines as "count extension", then sort with -n, and then reverse the order for the count.

Wait, for example:

If we have lines like:

5 abc
4 def
5 xyz

Then, sort -n -k1,1 -k2,2 would sort by count ascending, then extension. But we need count descending, so we can use sort -nr -k1,,1 -k2,2 ?

Wait, the -r option reverses the sort. So, if we do sort -n -k1,1 -k2,2, then the default is ascending. To make it descending, we add -r.

But how to specify the keys. So, the command would be:

sort -n -k1,1 -k2,2 -r

But that would sort by count descending, then extension ascending.

Yes. Because the first key is count, sorted in reverse order (descending), and the second key is the extension, sorted in normal order (ascending).

So, for the lines:

5 abc
4 def
5 xyz

After sorting with -n -k1,1 -k2,2 -r, the order would be:

5 xyz
5 abc
4 def

Which is correct.

So, the code would be:

After generating the list of lines (count and extension), we can sort them with that command.

So, putting it all together:

After the loop:

for ext in "${!ext_counts[@]}"; do
    echo "${ext_counts[$ext]} $ext"
done | sort -n -k1,1 -k2,2 -r

But wait, the first field is the count, so the key is 1,1 (the first field). The second key is 2,2 (the second field). So, the command is:

sort -n -k1,1 -k2,2 -r

But in the code, the lines are generated as "count extension".

So, putting it all together.

Now, in the script, the code would be:

After collecting the counts, we can generate the lines and sort.

So, the code would be:

...

Then, after processing all files:

for ext in "${!ext_counts[@]}"; do
    echo "${ext_counts[$ext]} $ext"
done | sort -n -k1,1 -k2,2 -r | cut -d' ' -f2-

Wait, no. Because the output is "count extension", and we need to output "extension count", but the sorting is done on the count and extension. Wait, no. The code is generating lines of "count extension", then sorting them by count descending, then extension ascending. Then, we need to output "extension count".

So, after sorting, we can take the lines and print the extension and count.

So, the code would be:

...

for ext in "${!ext_counts[@]}"; do
    echo "${ext_counts[$ext]} $ext"
done | sort -n -k1,1 -k2,2 -r | cut -d' ' -f2-

Wait, no. Because the first field is count, the second is extension. So, after sorting, the lines are ordered as per the criteria. Then, we need to print the extension and count. So, the code would be:

sort ... | cut -d' ' -f2- ?

Wait, the cut command would take all fields from the second field onwards. So, if the line is "5 abc", then cut -d' ' -f2- would be "abc".

But we need to output "extension count", so the line should be "extension count".

Wait, the code is generating "count extension", then after sorting, we need to print "extension count".

So, perhaps:

for ext in "${!ext_counts[@]}"; do
    echo "$ext ${ext_counts[$ext]}"
done | sort -n -k1,1 -k2,2 -r

Wait, no. Because if we generate "extension count", then the first key is the extension, and the second key is the count. But we want to sort by count descending, then extension ascending. So, the first key should be count, then extension. So, the lines should be "count extension".

So, the code for generating the lines is:

echo "${ext_counts[$ext]} $ext"

Then, sort with -k1,1 (count) and -k2,2 (extension), and reverse the sort for count.

So, the code is:

...

for ext in "${!ext_counts[@]}"; do
    echo "${ext_counts[$ext]} $ext"
done | sort -n -k1,1 -k2,2 -r | cut -d' ' -f2-

Wait, no. The cut would take the second field and onwards. But the line is "count extension", so the first field is count, the second is extension. So, after sorting, we need to print "extension count".

So, the code would be:

...

for ext in "${!ext_counts[@]}"; do
    echo "${ext_counts[$ext]} $ext"
done | sort -n -k1,1 -k2,2 -r | awk '{print $2 " " $1}'

Yes. So, using awk to swap the fields.

Alternatively, use cut with -d' ' -f1,2 and then rearrange.

But perhaps using awk is easier.

So, the code would be:

...

for ext in "${!ext_counts[@]}"; do
    echo "${ext_counts[$ext]} $ext"
done | sort -n -k1,1 -k2,2 -r | awk '{print $2 " " $1}'

But what about when the extension has spaces? Well, the original filename may have spaces, but the code uses basename, which would return the filename as is. For example, if the filename is "file with space.txt", the basename is "file with space.txt", and the extension is "txt".

So, when we process, the line would be "count txt".

But when we do the echo, the line is "count txt".

So, the sort is done on the first field (count) and second (extension). Then, after sorting, we print the extension and count.

So, the code would be correct.

Putting all together:

Now, the script:

Check for arguments, check if DIR is a directory.

Then, process all regular files in DIR recursively.

Now, the code:

#!/bin/bash

if [ "$#" -ne 1 ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

declare -A ext_counts

find "$DIR" -type f | while read -r file; do
    name=$(basename "$file")
    ext=${name##*.}
    if [ "$name" = "$ext" ]; then
        extension="(none)"
    else
        extension="$ext"
    fi
    ext_counts["$extension"]=$((ext_counts["$extension"] + 1))
done

for ext in "${!ext_counts[@]}"; do
    echo "${ext_counts[$ext]} $ext"
done | sort -n -k1,1 -k2,2 -r | awk '{print $2 " " $1}'

Wait, but what about if there are multiple entries with the same count? The sort will handle that, and the extension will be ordered ascending.

But let me test this code.

For example, if there are two extensions with same count, like:

count=5, extension1=abc

count=5, extension2=def

Then, the sort will order them as abc then def, since the second key is the extension, which is sorted in ascending order.

Yes.

Now, testing the code.

But wait, in the for loop, the code uses "read -r file" in the while loop. The find command outputs the full path of each file. But when we use read -r file, the file variable will contain the full path. Then, basename is applied.

Yes.

But what about filenames with spaces? For example, "file with space.txt" would be handled correctly by basename.

Yes.

Now, what about the case where the extension is uppercase? For example, "File.TXT" would have ext as "TXT". But the problem says the extension is converted to lowercase. Wait, the problem says: "the text after the last dot of the file name, converted to lowercase".

Ah, right! So, the code currently does not convert the extension to lowercase. Oh, that's a mistake.

So, in the code, after getting ext=${name##*.}, we need to convert it to lowercase.

So, the code should be:

ext=${name##*.}
ext=${ext,,}  # convert to lowercase

Wait, but in Bash, the ${var,,} is available in Bash 4.0 and above. So, assuming that the shell is Bash 4.0 or higher.

So, the code:

name=$(basename "$file")
ext=${name##*.}
ext=${ext,,}  # lowercase
if [ "$name" = "$ext" ]; then
    extension="(none)"
else
    extension="$ext"
fi

Wait, but the original name may have been "file.tar.gz", which becomes "gz" (lowercase). So that's correct.

But what if the name is "FILE.TXT"? Then, the ext is "TXT", converted to "txt".

So, the code should do that.

But the code as written earlier didn't do that. So, that's a mistake.

So, need to add that.

So, the code:

name=$(basename "$file")
ext=${name##*.}
ext=${ext,,}
if [ "$name" = "$ext" ]; then
    extension="(none)"
else
    extension="$ext"
fi

But wait, the original name is "file.tar.gz", so name is "file.tar.gz", ext is "gz", converted to lowercase. So that's correct.

But what if the name is "file.tar.gz" and the ext is "gz", which is already lowercase. So, no problem.

So, the code should convert the extension to lowercase.

So, that's a correction.

Another thing: the code uses 'read -r file' in the while loop. But when using find with -exec or -print, the output is the full path. However, the find command outputs each file on a line. So, the read -r file would read each line as the file path.

But what about if the file names have newlines? Well, the problem says that file names may contain spaces, but not newlines. Assuming that the filenames don't have newlines.

So, the code should be okay.

Now, the code:

Putting all together:

#!/bin/bash

if [ "$#" -ne 1 ]; then
    echo "Error: Missing directory argument" >&2
    exit 1
fi

DIR="$1"

if [ ! -d "$DIR" ];