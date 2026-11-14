<think>
Okay, let's tackle this problem step by step. The user wants a single shell command that finds all regular files ending with .log in the $LOGDIR directory recursively. The files must be modified less than 2 days ago and larger than 1 MiB. Then, each of these files should be compressed with gzip while keeping the original.

First, I need to use the find command. The options for find are important here. The -type f ensures we're only dealing with regular files. The name pattern would be *.log, but since filenames can have spaces, using -name with quotes might be necessary. Wait, but in find, the -name option uses shell-style patterns, so we can use -name "*.log" to match files ending with .log.

Next, the modification time. The -mtime option in find is based on 24-hour periods. To get files modified less than 2 days ago, we use -mtime -2. That means modified within the last 2 days.

For the size, the -size option. Since the requirement is larger than 1 MiB, we use -size +1M. Note that the unit is M for megabytes.

Now, combining these, the find command would be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M

But we need to process each of these files with gzip. The gzip command compresses the file and appends .gz. However, the original file should be kept. So for each file found, we run gzip on it. But since find can execute commands on the files, we can use the -exec option.

So, the command would be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;

But wait, the -exec action requires the command to be executed on each file. The {} is replaced by the filename, and \; terminates the -exec argument.

However, we need to make sure that the original file is kept. The gzip command will compress the file and rename it to filename.gz, leaving the original. So that's correct.

But what about filenames with spaces? The find command handles spaces in filenames when using -exec, as long as the pattern is correctly quoted. Since we're using -name "*.log", which is a shell pattern, but in the find command, the -name argument is passed as a single argument. So if the filename has spaces, the -name will still match it correctly. For example, a file named "file with space.log" would be matched by -name "*.log".

Therefore, the entire command should be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;

But let me check the order of the options. All the criteria (type, name, mtime, size) are combined with -a (AND) by default. So all conditions must be met.

Yes, that's correct.

Now, making sure that the command is a single shell command. The user allows pipes, but in this case, we don't need pipes. The find command with -exec is sufficient.

So the final command is as above. Let me write it in a code block.
</think>

```bash
find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;
```