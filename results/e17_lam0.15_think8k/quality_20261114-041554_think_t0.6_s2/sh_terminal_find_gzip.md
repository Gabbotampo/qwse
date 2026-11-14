<think>
Okay, let's tackle this problem step by step. The user wants a single shell command that does several things. First, find all regular files ending with .log under the $LOGDIR directory recursively. Then, filter those files modified less than two days ago and larger than 1 MiB. Finally, compress each with gzip while keeping the original.

So, breaking it down. To find the files, I'll use find. The options needed are: -type f for regular files, -name "*.log" for the name ending in .log. Since it's recursive, I need to include -depth or just rely on the default recursion. Wait, the -name pattern should match any .log files, including those in subdirectories.

Next, the modification time. Less than 2 days ago means the files should be modified within the last two days. The find command has -mtime option. The -mtime +n means files modified more than n days ago. Wait, but we want files modified less than 2 days ago, so that's -mtime -2. But wait, -mtime -n means modified less than n*24 hours. So for less than two days, it's -mtime -2. But maybe I should check: -mtime -2 would be files modified within the last two days, which is correct.

Then, the size: larger than 1 MiB. The find command uses -size. 1 MiB is 1048576 bytes. But the -size option can take units. So for 1 MiB, it's +1M. Wait, the syntax is -size +1M for files larger than 1M. So that's correct.

So combining these, the find command would be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M

But wait, the user mentioned that file names may contain spaces. The -name "*.log" would handle that because it's a pattern, and spaces in filenames are okay as long as they're not in the pattern itself. Since we're using a shell command, the quotes around "*.log" are important to prevent the shell from expanding it. So that's fine.

Now, the next part is to compress each of them with gzip while keeping the original. So for each file found, we need to run gzip on it. But gzip will compress the file and rename it to .gz, but we want to keep the original. So we need to use the -c option to output to stdout and then pipe it to gzip, but that might not be the best way. Wait, no. The standard way to compress a file with gzip and keep the original is to run gzip on the file. But by default, gzip will replace the original file with the .gz version. So to keep the original, we need to use the -k option with gzip? Wait, no. The -k option is for keeping the original when using -d. Wait, let me think. If you run gzip on a file, it compresses it and replaces the original. To keep the original, you can use the -c option to output to stdout and then redirect to a .gz file. But that would require writing a command for each file.

Alternatively, perhaps using the -n option with gzip? Wait, no. Let me check. The gzip command has options: -c writes to stdout, -k keeps the original file when decompressing. But when compressing, if you want to keep the original, you can use -c to output to stdout and then redirect to a new file. But that would require for each file, doing something like:

gzip -c file > file.gz

But then the original file is still there. So that's the way. So for each file found by find, we need to run gzip -c file > file.gz. But how to do that in a pipeline.

So the find command would generate the list of files, and then for each, run gzip -c on it and redirect to the .gz version.

But how to do that in a single command. So the find command can be piped into a while loop, but in a single command.

So the full command would be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M | while read -r file; do gzip -c "$file" > "$file.gz"; done

But wait, the problem says that the file names may contain spaces, so using read with -r is important to handle that. Also, using quotes around $file to handle spaces.

But is there a way to do this without a while loop? Maybe using xargs, but xargs can have issues with spaces if not handled properly. So using read in a while loop is safer.

So putting it all together, the command would be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M | while read -r file; do gzip -c "$file" > "$file.gz"; done

But let me check the options again. The -mtime -2 means modified less than 2 days ago. The -size +1M is larger than 1MiB. That's correct.

Another thing: the user says "modified less than 2 days ago" which is equivalent to "modified within the last 2 days". The -mtime -2 is correct for that.

Also, the original file is kept, which is the case here because we are using gzip -c to output to a new file and the original remains.

So this should work. Let me test with some examples. Suppose there's a file named "test log.txt" (with space) in the directory. The find command would find it because the -name "*.log" matches the name, and the read command would handle the space properly. Then gzip -c would compress it and create "test log.txt.gz".

Yes, that should work. So the final command is as above.
</think>

```bash
find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M | while read -r file; do gzip -c "$file" > "$file.gz"; done
```