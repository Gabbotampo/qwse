<think>
Okay, let's tackle this problem. The user wants a single shell command that does several things. Let me break down the requirements step by step.

First, find all regular files ending with .log under $LOGDIR recursively. So I need to use something like find with the -type f option and name pattern *.log. But since the directory is in $LOGDIR, I should start the find command there.

Next, the files must be modified less than 2 days ago. The find command has a -mtime option. Since -mtime +n means files modified more than n days ago, to get less than 2 days, it should be -mtime -2. Wait, yes. Because -mtime -2 means modified less than 2 days ago.

Then, the files need to be larger than 1 MiB. The size in find is specified with -size. 1 MiB is 1024*1024 bytes. So -size +1M would work. Wait, the units: M is megabytes. So -size +1M should be correct. But need to check if the find command uses M for megabytes. Yes, I think that's right.

So combining these, the find command would be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M

But then, we need to compress each of them with gzip while keeping the original. So for each file found, we run gzip on it. But gzip will replace the original file by default. To keep the original, we need to use the -k option with gzip. Wait, no. Wait, the -k option is for keeping the original when compressing. Wait, no, the -k option is for keeping the original when using -d (decompress). Wait, maybe I'm mixing options.

Wait, when you run gzip on a file, it compresses it and replaces the original. To keep the original, you can use the -c option to output to stdout and then pipe it to gzip, but that would overwrite. Alternatively, maybe use -k with gzip. Wait, let me check. The gzip man page says that -k keeps the original file when compressing. So if you use gzip -k file, it compresses and keeps the original. So that's what we need.

So for each file found by find, we run gzip -k on it. But how to do that in a pipeline. The find command can execute a command for each file. So using -exec with find.

Putting it all together: find $LOGDIR ... -exec gzip -k {} \;

But wait, the command needs to be a single shell command. So combining all parts:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip -k {} \;

Wait, but what about filenames with spaces? The find command with -exec uses {} which is properly quoted. So using -exec with {} should handle filenames with spaces correctly. Because when you use -exec, the {} is replaced with the filename, and the command is executed with the filename as an argument. So as long as we don't have any issues with the command itself.

But wait, the gzip command is called with each file as an argument. So if the filename has spaces, the shell would split it into multiple arguments unless we quote it. But in the find -exec, the {} is automatically quoted. So that's handled.

So the full command would be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip -k {} \;

Wait, but let me check the order of the options. The find command's options are processed in order. The -name "*.log" is correct. The -mtime -2 means modified less than 2 days ago. The -size +1M is larger than 1 MiB. Then -exec runs gzip -k on each file.

Yes, that seems right. Let me test with an example. Suppose there's a file named "test log.log" in $LOGDIR, modified less than 2 days ago, larger than 1MiB. Then find would find it, and run gzip -k on it. The original file remains, and a .gz version is created.

So the command should be correct. So the final answer is that single command.
</think>

```bash
find "$LOGDIR" -type f -name "*.log" -mtime -2 -size +1M -exec gzip -k {} \;
```