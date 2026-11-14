<think>
Okay, let's tackle this problem. The user wants a single shell command that does several things. Let me break down the requirements step by step.

First, find all regular files ending in .log under $LOGDIR recursively. So, using find with -type f and name ending with .log. The -name option can use pattern matching, so maybe -name "*.log".

Next, these files should be modified less than 2 days ago. The -mtime option is for modification time. -mtime -2 means modified within the last 2 days. Wait, the syntax is -mtime +N for more than N days ago, and -mtime -N for less than N days ago. So correct here.

Then, the files must be larger than 1 MiB. The -size option can be used. 1 MiB is 1048576 bytes. But in find, sizes are specified with suffixes like M for megabytes. So -size +1M would be correct. Wait, but the user says larger than 1 MiB, so yes, -size +1M.

Once these files are found, each should be compressed with gzip while keeping the original. So for each file found, run gzip on it. But since the filenames may contain spaces, we need to make sure that the command handles that correctly. Using find's -exec option with {} and \; to separate each file.

Putting it all together: find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;.

Wait, but the original files should be kept. Gzip will rename the original to .gz, but the user wants to keep the original. So maybe we need to use -exec gzip --force {} \; to ensure that even if the original file is already a .gz, it's compressed again. But the question says to compress each of them with gzip while keeping the original. So maybe the command is correct as is. Because when you run gzip on a file, it creates a .gz version and keeps the original, unless the -f option is used. Wait, the default behavior is to replace the original if it's not a directory. So, the command as written will compress each file, keeping the original. So that's correct.

Now, check if the command handles filenames with spaces. Since find uses {} to represent each file, and the -exec action is passed with \; as the separator, the command should handle spaces correctly. For example, if a file is "my file.log", the {} would expand to that, and the command would run gzip on it.

So the full command is:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;

But wait, the user says "modified less than 2 days ago". So -mtime -2 is correct. Let me confirm: -mtime -n means files modified less than n*24 hours ago. So yes, that's correct.

So putting all together, the command should be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;

But need to make sure that the command is a single line. Also, the user may have spaces in filenames, but the find command with -exec and {} handles that as long as the command is properly quoted.

Yes, that should work. So the final answer is this command.
</think>

```shell
find "$LOGDIR" -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;
```