<think>
Okay, I need to write a Bash script that takes a directory as an argument and counts the file extensions in that directory recursively. Let me think about how to approach this.

First, the script should check if the provided DIR is a valid directory. If not, it should print an error to stderr and exit with code 1. So I'll start by checking if the argument is given and if it's a directory. Using the -d test in Bash for that.

Next, I need to find all regular files under DIR recursively. Using find command with -type f to get files. Then, for each file, extract the extension. The extension is the part after the last dot. If there's no dot, it's (none).

How to extract the extension? For each file name, I can use basename to get the filename, then use parameter expansion. Like, for a filename, take everything after the last dot. So for a name like "file.tar.gz", the extension is "gz". For "file", it's (none).

So, maybe using basename with the original path, then using ${var##*.} to get the extension. Wait, but if the file has multiple dots, like "data.tar.gz", the last part is the extension. So that's correct.

But if the file has no dots, then ${var##*.} would be the entire name, so we need to check if that's the case. Wait, no. Let me think. For example, if the filename is "file", then basename is "file". Then ${file##*.} would be "file" because there's no dot. So in that case, we need to mark it as (none).

So, for each file, we can do:

filename=$(basename "$file")

extension="${filename##*.}"

if [ "${filename#*.}" = "$filename" ]; then
    ext="none"
else
    ext="$extension"
fi

Wait, but maybe a better way is to check if the extension is empty. Wait, no. For example, if the filename is "file", then the extension after last dot is "file", but since there's no dot, we need to count it as (none).

So maybe the correct approach is to check if the filename contains a dot. So, for the filename, if it has at least one dot, then the extension is the part after the last dot. Otherwise, it's (none).

So, for each file name, we can do:

ext="${filename##*.}"
if [ "${filename#*.}" = "$filename" ]; then
    ext="none"
fi

Wait, let me test. For "file.tar.gz", filename is "file.tar.gz". Then ${filename##*.} is "gz". Then, filename#*. is "file.tar" (since it's the part before the first dot). So comparing "file.tar" to the original filename "file.tar.gz" — they are different, so the condition is false. So the ext is "gz" which is correct.

For a filename like "file", filename#*. is "file" (since there's no dot), and comparing to the original filename "file" — they are same. So the condition is true, so ext is "none". That's correct.

So that logic works. So in the script, for each file, we can process the extension like that.

Once we have the extension, we need to count how many times each extension occurs. Then, output lines as <extension> <count>, sorted by count descending, then extension ascending.

So, how to collect the counts. Maybe using a associative array in Bash. Or using sort and uniq.

Alternatively, process all files, collect the extensions, then count them.

So, for example:

We can use find to get all files, then for each, process the extension, and then count.

Let me think about the steps.

First, check if DIR is provided and is a directory.

Then, use find to get all regular files under DIR recursively.

For each file:

- get the filename (basename)
- process the extension as discussed.

Once we have all the extensions, count them.

So, perhaps using a temporary file to store the extensions, then sort and count.

Alternatively, using a while loop with find and process each line.

So, the steps:

1. Check DIR exists and is a directory.

2. Use find to list all files, then process each.

3. For each file, extract extension.

4. Collect all extensions, then count them.

So, maybe:

We can use a command like:

find "$DIR" -type f -exec basename {} \; | while read -r filename; do
    ext="${filename##*.}"
    if [ "${filename#*.}" = "$filename" ]; then
        ext="none"
    fi
    echo "$ext"
done | sort | uniq -c | sort -nr

Wait, but that would count the extensions. Then, sort by count descending, then by extension ascending.

Wait, the first sort is by the count, but the 'uniq -c' gives the count, then the next sort -nr would sort by count descending, and then the extension (since the first field is the count, the second is the extension).

Wait, the 'uniq -c' outputs the count, then the extension. So when we sort with -n, the count is compared first, then the extension. But we need to sort by count descending, then extension ascending.

So, the 'sort -nr' would sort numerically, reverse order for count, and then the extension in ascending order. Wait, but the 'sort' command will compare the entire line. For example, for two lines:

100 none
50 txt

The first line has a count of 100, second 50. So -nr will sort them in reverse numerical order, so 100 comes first. Then, for same counts, it will compare the extensions lex order. So that's correct.

So, putting it all together.

But how to handle the filename? Because the find command with -exec basename {} \; would output the base name of each file.

But wait, what if the file has spaces in the name? For example, "file with space.txt". The basename would be "file with space.txt", which is correct. So when we process it, the filename variable would have that.

So, the code would be:

#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

# Process all files in DIR recursively
find "$DIR" -type f -exec basename {} \; | while read -r filename; do
    ext="${filename##*.}"
    if [ "${filename#*.}" = "$filename" ]; to check if there's any dot
    then
        ext="none"
    fi
    echo "$ext"
done | sort | uniq -c | sort -nr

But wait, the 'sort' command here is sorting the extensions, then 'uniq -c' counts them. Then the next 'sort -nr' will sort by count descending and then extension ascending.

Wait, no. The 'sort' before the 'uniq -c' is needed? Let me think.

The 'uniq -c' command counts the number of occurrences of each line. So, for example, if we have multiple lines with the same extension, they will be grouped. So, the first 'sort' is to sort the extensions so that 'uniq -c' can count them. Because 'uniq' groups consecutive lines. So if the lines are not sorted, the same extension may be in different groups.

So, the first sort is necessary. For example, if the extensions are in random order, the 'uniq -c' would count them as separate.

So, the steps are:

- For all files, collect their extensions.

- Sort them (so that same extensions are consecutive).

- Use 'uniq -c' to count each.

- Then sort the result by count descending, then extension ascending.

Yes.

But the 'sort' after 'uniq -c' is needed.

So, the code would be:

After collecting all extensions, we sort them, then do 'uniq -c' which gives count and extension. Then, sort that output with -nr to get the desired order.

But how to handle the output of 'uniq -c'? The output is:

count extension

So, when we sort with -n, it will compare the count first, then the extension. So, the -nr will sort by count descending, then extension ascending.

Yes.

So, the code would be:

find "$DIR" -type f -exec basename {} \; | while read -r filename; do
    ext="${filename##*.}"
    if [ "${filename#*.}" = "$filename" ]; then
        ext="none"
    fi
    echo "$ext"
done | sort | uniq -c | sort -nr

But wait, the 'sort' after 'uniq -c' is needed. But how to handle that?

Let me test with an example.

Suppose we have:

file1.txt
file2.txt
file3.txt
file4.txt
file5.txt
file6.txt
file7.txt
file8.txt
file9.txt
file10.txt
file11.txt
file12.txt
file13.txt
file14.txt
file15.txt
file16.txt
file17.txt
file18.txt
file19.txt
file20.txt
file21.txt
file22.txt
file23.txt
file24.txt
file25.txt
file26.txt
file27.txt
file28.txt
file29.txt
file30.txt
file31.txt
file32.txt
file33.txt
file34.txt
file35.txt
file36.txt
file37.txt
file38.txt
file39.txt
file40.txt
file41.txt
file42.txt
file43.txt
file44.txt
file45.txt
file46.txt
file47.txt
file48.txt
file49.txt
file50.txt
file51.txt
file52.txt
file53.txt
file54.txt
file55.txt
file56.txt
file57.txt
file58.txt
file59.txt
file60.txt
file61.txt
file62.txt
file63.txt
file64.txt
file65.txt
file66.txt
file67.txt
file68.txt
file69.txt
file70.txt
file71.txt
file72.txt
file73.txt
file74.txt
file75.txt
file76.txt
file77.txt
file78.txt
file79.txt
file80.txt
file81.txt
file82.txt
file83.txt
file84.txt
file85.txt
file86.txt
file87.txt
file88.txt
file89.txt
file90.txt
file91.txt
file92.txt
file93.txt
file94.txt
file95.txt
file96.txt
file97.txt
file98.txt
file99.txt
file100.txt

Then, the code would collect all extensions as 'txt', then sort them, then 'uniq -c' would output 100 txt. Then the sort -nr would output that line as the first line.

But if there are multiple extensions, like some 'txt' and some 'gz', the code would count them.

But what about the 'none' case?

For example, if there's a file named 'file', then the extension is 'none'.

So, the code should handle that.

Now, the problem is that the 'find' command with -exec basename {} \; will output the base name of each file. But what if the file is in a subdirectory? For example, if the file is in DIR/subdir/file.txt, then basename would be 'file.txt'.

Yes, that's correct.

Now, the code seems okay. But let's check for possible errors.

What if the DIR is not provided? Like, the script is called without arguments. Then $1 is empty. So the script will check if it's a directory. If not, print error.

But what if the user runs the script with a non-directory argument?

Yes, the check is [ ! -d "$DIR" ].

Now, what about the case where the file name has multiple dots, like 'data.tar.gz'? The code will take the last part as extension, which is correct.

Another case: 'file.tar.gz' → extension is 'gz'.

Now, the code is:

But in the while loop, the 'read -r filename' may have issues if the filename has newlines? Well, the problem says that the file names may contain spaces, but not newlines. So assuming that filenames do not contain newlines. If they do, the code may not work. But the problem says that filenames may contain spaces. So the code is correct under that assumption.

Now, the code.

Putting it all together.

The script:

Check if DIR is given and is a directory.

Then process.

So, the code:

#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

find "$DIR" -type f -exec basename {} \; | while read -r filename; do
    ext="${filename##*.}"
    if [ "${filename#*.}" = "$filename" ]; then
        ext="none"
    fi
    echo "$ext"
done | sort | uniq -c | sort -nr

But wait, the output is the count and the extension. But the problem says to output lines as <extension> <count>, but the code is outputting count and extension. So the sort -nr will sort by count descending, then the extension ascending. But the output is count followed by extension. So the lines would be like '  5 txt' etc. But the problem wants the extension first, then the count. So the code is wrong here.

Oh right! Oh, I see. The 'uniq -c' outputs the count first, then the extension. So the code's output would be count followed by extension, but the problem wants the extension followed by the count.

So the code is incorrect here. So how to fix that?

Ah, right. So the code needs to output the extension first, then the count. So the 'sort -nr' would sort by the count, but the line is extension count.

So, we need to reverse the order of the fields. So perhaps, after the 'uniq -c', we need to swap the fields.

For example, the line from 'uniq -c' is:

count extension

We need to output:

extension count

So, how to do that? Using 'awk' or 'cut' or something.

So, the code after the 'uniq -c' is:

sort -nr

But the 'sort' command sorts the lines based on the entire line. So if we have lines like:

100 txt
50 none
20 gz

Then 'sort -nr' would sort them in reverse numerical order (so 100 first, then 50, then 20), and for same counts, it would compare the extension. But the line is count followed by extension. So the output would be:

100 txt
50 none
20 gz

But the desired output is:

txt 100
none 50
gz 20

So, the code needs to output extension followed by count, not the other way around.

So, how to do that?

We can use 'awk' to swap the fields. For example, after the 'uniq -c', we can process each line with 'awk '{print $2 " " $1}'.

So, the code would be:

...

done | sort | uniq -c | awk '{print $2 " " $1}' | sort -nr

Wait, but the 'sort -nr' would sort the lines based on the first field (the extension), but the count is the second field. Wait, no. Let me think.

Wait, the 'sort -nr' command sorts numerically, reverse order. So, if the line is 'txt 100', then the first field is 'txt', the second is '100'. The 'sort -nr' would sort by the first field, then the second? Or how does it work?

Actually, the 'sort' command compares the entire line. So, when you have lines like:

txt 100
none 50
gz 20

The 'sort -nr' will sort them numerically, but the first field is a string. So, the default sort is lexicographical. But we want to sort by count descending, then by extension ascending.

So, the 'sort -nr' would sort by the count (the second field) descending, then the extension (the first field) ascending.

Wait, no. The 'sort -n' option sorts by numeric value of the first field. But if we have lines like:

txt 100
none 50
gz 20

Then, the first field is 'txt', which is a string. So, the 'sort -n' would compare the first field as numbers, but 'txt' is not a number. So, the default is to compare the first field lexicographically.

So, the 'sort -nr' would sort the lines in reverse order of the first field numerically, but if the first field is not a number, it would compare them as strings.

So, this approach would not work. Therefore, we need to sort by the count first, then by extension.

So, the correct way is to have the line as extension count, then sort by count descending, then extension ascending.

So, how to do that?

The 'sort' command can take a key. So, for example, we can use:

sort -k2,2nr -k1,1

Which sorts by the second field numerically, then by the first field lexicographically.

So, after the 'uniq -c' step, the lines are count extension. So, to sort by count descending, then by extension ascending, we can use:

sort -k1,1nr -k2,2

Wait, let me think. The first key is the first field (count), sorted numerically, reverse order. Then the second key is the second field (extension), sorted lexicographically. So the command would be:

sort -k1,1nr -k2,2

But how to do that.

So, the code after the 'uniq -c' would be:

sort -k1,1nr -k2,2

But how to get the lines into the right format.

So, the code would be:

...

done | sort | uniq -c | awk '{print $2 " " $1}' | sort -k1,1nr -k2,2

Wait, let's see:

After the 'uniq -c', we have lines like:

100 txt
50 none
20 gz

Then, the 'awk' command swaps the fields to:

txt 100
none 50
gz 20

Then, the 'sort -k1,1nr -k2,2' will sort by the first field (extension) numerically (but since they are strings, it's lexicographical) in reverse order? Or how?

Wait, the first key is -k1,1nr: this means sort by the first field, numerically, in reverse order. But the first field is the extension, which is a string. So, the sort is done lexicographically, but in reverse order. Wait, no. The -k option can take a format. For example, -k1,1nr means: sort by the first field, numerically, reverse order. But if the first field is not numeric, then it's treated as a string. So, the default is to compare as strings. So, the first key is the extension, sorted in reverse order (so, 'txt' comes after 'none' in reverse order?), but that's not correct.

Wait, the 'sort -k1,1nr' would sort the first field as a numeric value. If the first field is not numeric, it's treated as a string. So, for example, 'txt' is treated as 0 (since it's a string), but that's not correct.

So, perhaps the correct way is to sort by the second field (count) in reverse numeric order, then by the first field (extension) in ascending order.

So, the 'sort' command would be:

sort -k2,2nr -k1,1

Which sorts by the second field (count) numerically in reverse order, and then by the first field (extension) lexicographically in ascending order.

So, after the 'awk' command, the lines are 'extension count'. So, the 'sort' command would be:

sort -k2,2nr -k1,1

So, putting it all together:

...

done | sort | uniq -c | awk '{print $2 " " $1}' | sort -k2,2nr -k1,1

Yes. That would sort by count descending, then extension ascending.

So, the code would be:

...

done | sort | uniq -c | awk '{print $2 " " $1}' | sort -k2,2nr -k1,1

But how to handle that in the script.

So, the full code becomes:

#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

find "$DIR" -type f -exec basename {} \; | while read -r filename; do
    ext="${filename##*.}"
    if [ "${filename#*.}" = "$filename" ]; then
        ext="none"
    fi
    echo "$ext"
done | sort | uniq -c | awk '{print $2 " " $1}' | sort -k2,2nr -k1,1

But wait, the 'sort -k2,2nr -k1,1' is the same as 'sort -k2,2nr -k1,1'.

Testing this.

For example, if the lines are:

none 50
txt 100
gz 20

The 'sort -k2,2nr -k1,1' would sort by count descending (100, 50, 20), then by extension ascending (gz, none, txt). So the output would be:

txt 100
none 50
gz 20

Wait, no. Let's think.

The 'sort' command with keys:

First key is -k2,2nr: sort by the second field (count) numerically, in reverse order (so highest first). Then, if counts are equal, the second key is -k1,1, which is sort by the first field (extension) lexicographically in ascending order.

So, for the lines:

none 50
txt 100
gz 20

The first key is count (50, 100, 20). So, sorted by count descending, the order is 100, 50, 20. So the lines would be:

txt 100
none 50
gz 20

Which is correct.

Yes. So the code should output the correct order.

So, this should handle the sorting correctly.

Now, let's test the code.

Another thing to consider: when the 'find' command is used with -exec basename {} \;, it will output the base name of each file. But if a file has a space in its name, like 'file with space.txt', then basename will output that, and the 'read -r filename' will capture it correctly.

Yes.

Now, the code seems correct.

Another thing: the 'find' command may have some issues if the file names have newlines, but the problem says that file names may contain spaces, so we assume that they don't have newlines.

So, the code should work.

Now, let's write the code.

But what about the initial check for the directory? For example, if the user runs the script with no arguments, then DIR is empty. So the check [ ! -d "$DIR" ] would trigger an error.

Yes.

Now, putting it all together.

The final code:

#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

find "$DIR" -type f -exec basename {} \; | while read -r filename; do
    ext="${filename##*.}"
    if [ "${filename#*.}" = "$filename" ]; then
        ext="none"
    fi
    echo "$ext"
done | sort | uniq -c | awk '{print $2 " " $1}' | sort -k2,2nr -k1,1

But wait, the 'sort -k2,2nr -k1,1' may be written as 'sort -k2,2nr -k1,1'.

Yes.

Now, testing the code.

Another thing: the 'uniq -c' may have leading spaces. For example, the output of 'uniq -c' is like '  5 txt', so the 'awk' command will process $2 as 'txt' and $1 as '5'.

Yes.

So, the code is correct.

So, this should be the correct script.
</think>

```bash
#!/bin/bash

DIR="$1"

if [ ! -d "$DIR" ]; then
    echo "Error: $DIR is not a directory" >&2
    exit 1
fi

find "$DIR" -type f -exec basename {} \; | while read -r filename; do
    ext="${filename##*.}"
    if [ "${filename#*.}" = "$filename" ]; then
        ext="none"
    fi
    echo "$ext"
done | sort | uniq -c | awk '{print $2 " " $1}' | sort -k2,2nr -k1,1
```