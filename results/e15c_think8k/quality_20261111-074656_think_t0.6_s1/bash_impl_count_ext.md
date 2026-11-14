<think>
Okay, I need to write a Bash script that takes a directory as an argument and counts the file extensions in that directory recursively. Let me think about how to approach this.

First, the script should check if the provided DIR is a valid directory. If not, it should print an error to stderr and exit with code 1. So I'll start by checking if the argument is given and if it's a directory.

Next, I need to process all regular files under DIR recursively. For each file, I have to extract the extension. The extension is the part after the last dot. If there's no dot, it goes under (none). Also, the extension should be lowercase.

How to extract the extension? Well, using basename to get the filename, then using parameter expansion. For example, for a filename like "file.tar.gz", the last dot is part of the extension. So using ${filename##*.} would get the part after the last dot. But if there's no dot, then ${filename##*.} would be the entire filename. So that's the way to get the extension.

But wait, what if the filename is "file.name"? Then the extension is "name". If the filename is "file", then the extension is (none). So I need to check if the extension is empty. Wait, no. If the filename has no dot, then ${filename##*.} would be the entire filename. So for example, "file" would have extension "file", but we need to count it under (none). So I need to check if there's at least one dot in the filename. So maybe split on the last dot.

Alternatively, maybe I can split the filename into parts. Let's think: for each file, get the base name (without the directory path). Then, check if there's a dot. If there's a dot, take the part after the last dot. Otherwise, (none).

So for each file, process the base name. Let's use basename to get the file name. But since the file names may have spaces, perhaps using basename with the -a option? Or maybe just using the full path and then extracting the base name.

Wait, in the script, for each file in DIR recursively, we can use find. So maybe using find to list all regular files, then for each file, get the base name.

So the plan is:

- Check DIR is valid.

- Use find to get all regular files under DIR.

- For each file, get the base name (using basename), then process the extension.

- Count the occurrences of each extension.

Once we have the counts, we need to sort them first by count descending, then by extension ascending. Also, (none) should be considered as an extension.

So, how to count them. Maybe use a associative array in bash. For each file, determine the extension, then increment the count in the array.

Then, after processing all files, loop through the array's keys, sort them according to the criteria.

But how to handle the (none) case. For example, if a file has no dot, then the extension is (none). So during processing, if the extension variable is empty, then we can set it to (none).

Wait, let's think. For the base name, say "file", then ${base##*.} would be "file". So the extension is "file". But we need to count it as (none). So perhaps we need to check if there's a dot in the base name. If there is, then take the part after the last dot. Otherwise, (none).

So, for each base name:

if [[ "$base" == *"."* ]]; then
    extension=${base##*.}
else
    extension="(none)"
fi

Wait, but what if the base name is like "file.tar"? Then the extension is "tar". So that's correct. But for "file", the extension is (none).

So that's the way to process.

Once we have the extensions, we can count them.

Then, we need to output each extension and count, sorted by count descending, then extension ascending.

So, in bash, associative arrays can be used. Let's create a declare -A counts.

Then, for each file, compute the extension, and increment counts[$extension] by 1.

Once all files are processed, we need to extract the keys, sort them.

But how to sort. The sort command can be used. For example, we can generate a list of lines with extension and count, then sort.

But in bash, perhaps we can generate the list, then sort with a custom sort.

So, first, collect all the extensions and counts. Then, for each extension, output the line with extension and count.

Then, sort by count descending, then extension ascending.

So, how to do that in bash.

First, for the extensions, we can loop through the keys of the associative array. For each key, we can print the key and the count.

Then, sort with:

sort -t$'\t' -k2,2nr -k1,1

But to generate the lines, we can use:

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t$'\t' -k2,2nr -k1,1

Wait, but the keys could be (none), which should be considered as an extension. So the loop will include it.

But in the case of (none), the key is "(none)", and the count is the number of files without any dot.

So, the script steps:

Check DIR is valid.

Use find to get all regular files in DIR recursively.

For each file:

- Get the base name (basename $file)

- process the extension.

Then, increment the count in the associative array.

Once all files are processed, loop through the array, output each extension and count, then sort.

Now, the code.

First, check the argument. So:

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

Then, DIR is valid. Now, process all regular files.

Using find:

find "$DIR" -type f | while read -r file; do
    base=$(basename "$file")
    # process base
    if [[ "$base" == *"."* ]]; then
        ext=${base##*.}
    else
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

Wait, but in bash, the associative array is initialized. So need to declare it.

So, declare -A counts.

So the code would be:

DIR="$1"

declare -A counts

find "$DIR" -type f | while read -r file; do
    base=$(basename "$file")
    if [[ "$base" == *"."* ]]; then
        ext=${base##*.}
    else
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

Then, after processing, output the counts.

But how to output them sorted.

So, for each ext in counts, output the ext and count.

Then, sort by count descending, then ext ascending.

So:

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -t$'\t' -k2,2nr -k1,1

Wait, but the echo is "extension count", so the first field is the extension, the second is the count.

So, using sort with -k2,2nr (sort by second field numerically, descending), then -k1,1 (sort by first field ascending).

But the default for sort is to sort lex order. So the -k1,1 would sort the first field (extension) in ascending order, which is correct.

But the -t$'\t' is needed to split on tabs. But the echo is using space as separator. So, perhaps we can use a tab instead. So in the echo, we can do:

echo -e "${ext}\t${counts[$ext]}"

But in the code above, it's using space. So, for example, if the extension is "a" and count is 5, the line is "a 5".

So, the sort command would split on whitespace. But if the extension has spaces, like "my file.txt", then it would be a problem. Wait, but the extension is the part after the last dot. So the base name is the file name, which may contain spaces. But when we do basename, it would get the entire file name, including spaces. So for example, a file named "file with space.txt" would have base name "file with space.txt", and the extension is "txt".

So, when we process the base name, the ext is "txt", and the count is incremented. So in the output, the line would be "txt 1".

But when we print "ext count", the space between them is a problem if the extension has spaces. Wait, no. Because the extension is the part after the last dot. So the extension can't have a space, unless the file name has a space in the extension part. For example, "file.tar.gz" is okay. But if a file is named "file.tar.gz", the extension is "gz".

Wait, but if a file is named "file.tar.gz", the last dot is before "gz", so the extension is "gz". But if a file is named "file.tar.gz.txt", the extension is "txt".

But if a file is named "file.tar. txt", then the extension is "txt", because the last dot is before "txt".

But in any case, the extension is the part after the last dot. So the extension can have spaces if the file name has a dot followed by space and then more. For example, "file.tar. txt" would have extension "txt".

But the code as written, in the for loop, the line is "ext count" with space. So, if the extension is "txt", then it's okay. But if the extension is "a b", then the line would be "a b count".

But how can the extension have space? Let's think: the base name is "a b.c", then the last dot is before "c", so the extension is "c". So the extension can't have spaces. Because the last dot is the last occurrence, so the part after the last dot is the extension. So the extension can't have any dots, but it can have spaces. For example, if the file is named "file.tar. txt", then the extension is "txt". But if the file is named "file.tar. txt. zip", then the extension is "zip".

So the extension can't have any spaces unless the file name has a dot and space in the extension part. For example, "file.tar. txt" would have extension "txt".

So the code is okay. So the line "extension count" can be printed as space-separated. Then, when we sort, the sort command will split on the space. So the first field is the extension, the second is the count.

But in the case of (none), the extension is "(none)", which is a single field. So the line would be "(none) count".

So, the code for the output is:

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1

Wait, but the sort command would split on whitespace. So the first field is the extension, the second is the count. So the -k2,2nr would sort by the count in reverse numeric, then -k1,1 would sort the extensions in ascending order.

But what about if the extension is (none)? For example, if there are two extensions: "a" and "(none)", then (none) comes before "a" in lex order. Which is correct, since (none) comes before a in lex order. But in the problem statement, the extensions are sorted by count descending, then by extension ascending. So if (none) has a count of 5, and "a" has 3, then (none) comes first. But if (none) has a count of 3 and "a" has 5, then "a" comes first.

So the sort is correct.

So the code would be:

Putting it all together:

#!/bin/bash

DIR="$1"

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f | while read -r file; do
    base=$(basename "$file")
    if [[ "$base" == *"."* ]]; then
        ext=${base##*.}
    else
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1

Wait, but in the 'find' command, the output is the full path of the files. But when using 'read -r file', the file variable will be the full path. Then, basename is used to get the file name.

Yes, that's correct.

Testing this code. Let's imagine a directory with some files.

For example, in the test case:

DIR has:

file1.txt
file2.txt
file3.tar.gz
file4
file5.tar
file6.tar.gz
file7.tar.gz.txt

So the extensions would be:

txt (count 2)
tar.gz (count 1)
tar (count 1)
tar.gz.txt (count 1)
file4: (none) count 1
file5.tar: tar count 1
file6.tar.gz: tar.gz count 1
file7.tar.gz.txt: txt count 1?

Wait, let me re-examine:

Wait, for file7.tar.gz.txt, the last dot is before "txt", so the extension is "txt". So the count for txt would be 3 (file1, file2, file7).

But in the example, the counts would be:

txt: 3 (file1, file2, file7)
tar.gz: 2 (file3, file6)
tar: 2 (file5, file4? No, file4 is (none). Wait, file5.tar has extension tar, count 1. file3.tar.gz is tar.gz, count 1. file6.tar.gz is tar.gz, count 1. file7.tar.gz.txt is txt. So the counts would be:

txt: 2 (file1, file2, file7) ? Wait, file1.txt, file2.txt, file7.tar.gz.txt: that's three files with extension txt. So txt count is 3.

tar.gz: 2 (file3, file6)

tar: 1 (file5)

file4: (none) count 1

file5.tar is tar, count 1.

So the output should be:

txt 3
tar.gz 2
tar 1
none 1

But the sort would arrange them as:

txt 3 (highest count)
tar.gz 2
tar 1
none 1

Wait, but none is (none), which comes after tar in lex order. So the order would be:

txt, tar.gz, tar, (none).

But the code would sort by count descending, then extension ascending. So the (none) would be after tar, since (none) is lex order after 'tar'.

But in the example, the counts are:

txt (3), tar.gz (2), tar (1), (none) (1).

So the output would be:

txt 3
tar.gz 2
none 1
tar 1

Wait, no. Because the (none) has count 1, same as tar. So the order would be tar.gz (2), then tar (1), then (none) (1), but since tar comes before (none) in lex order. So the output would be:

txt 3
tar.gz 2
tar 1
none 1

Wait, no. Because the 'sort' command is -k2,2nr -k1,1. So first sort by count descending (so the first key is the count, in reverse numeric), then by the extension ascending. So for the same count, the extensions are sorted lex order.

So for the (none) and tar, which have same count (1), the (none) comes after tar in lex order. So the order would be tar, then (none).

So the output would be:

txt 3
tar.gz 2
tar 1
none 1

But in the code, the for loop is over the keys in the counts array, and the order of the keys is not guaranteed. So the code uses the sort command to order them.

So the code should be correct.

Now, what about files with no dots? For example, a file named "file" would be counted under (none).

Another edge case: a file named "file.tar.gz" would have extension "gz".

Another case: a file named "file.tar. txt" would have extension "txt".

So the code handles that.

Now, what about the case where the extension is empty? For example, if the base is ".", then the code would check if it has a dot. Yes, so the extension would be the part after the last dot. So for base ".", the extension is empty. So the code would process it as an extension of empty string. But in that case, the code would count it as an extension of empty string. But according to the problem statement, the extension is the text after the last dot. So if the base is "a.b.c", the extension is "c". If the base is "a.b", the extension is "b". If the base is "a.", then the extension is empty. So in that case, the code would treat it as an extension of empty string. But according to the problem statement, the files whose name has no dot are counted under (none). So the code is correct.

Wait, no. Because the code checks if the base has a dot. If it does, then the extension is the part after last dot. So for a base name like "a.", the code would process it as extension "" (empty string). But according to the problem statement, only files with no dots are counted under (none). So in this case, the base has a dot, so the extension is empty string, which is a valid extension. So the code would count it as empty string. So the code is correct.

But the problem says, "files whose name has no dot are counted under (none)". So if the base has a dot, but the extension is empty, like "a.", then the extension is empty string. So that's a different case.

So for example, the file name "a." would have extension empty string. So the code would count it as empty string. But according to the problem statement, only files with no dots are counted under (none). So this case is different.

But the problem says that the extension is the text after the last dot. So for the file name "a.b", the extension is "b". For "a.", the extension is empty. So the code is correct.

So the code is correct.

Now, the code is written. Let me check for possible errors.

What about the case where the file name is "file.tar.gz.txt"? The code would take the part after the last dot, which is "txt".

Yes.

What about the file name "file.tar. txt"? The last dot is before "txt", so the extension is "txt".

Yes.

Another possible error: when using read -r file in the while loop. The find command outputs the full path, which may contain spaces. For example, if the file is "file with space.txt", the read would capture the full path, including spaces. So the basename is correctly extracted.

Yes.

Now, the code.

Now, the code must be written as a single fenced code block. Let me check the code again.

The code:

#!/bin/bash

DIR="$1"

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f | while read -r file; do
    base=$(basename "$file")
    if [[ "$base" == *"."* ]]; then
        ext=${base##*.}
    else
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1

Yes.

Testing the code:

If DIR is not provided, or not a directory, it prints error and exits.

Now, the code uses find to list all regular files. The -type f option ensures that only files are considered.

The code uses a while loop to process each file. The read -r file captures the full path, then basename is used to get the file name.

The counts are stored in the associative array.

Then, the loop outputs each extension and count, sorted.

Yes.

So this should be the correct code.
</think>

```bash
#!/bin/bash

DIR="$1"

if [ -z "$1" ] || [ ! -d "$1" ]; then
    echo "Error: DIR is missing or not a directory" >&2
    exit 1
fi

declare -A counts

find "$DIR" -type f | while read -r file; do
    base=$(basename "$file")
    if [[ "$base" == *"."* ]]; then
        ext=${base##*.}
    else
        ext="(none)"
    fi
    counts["$ext"]=$(( ${counts["$ext"]} + 1 ))
done

for ext in "${!counts[@]}"; do
    echo "$ext ${counts[$ext]}"
done | sort -k2,2nr -k1,1
```