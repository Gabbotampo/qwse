<think>
Okay, let's tackle this shell command problem. The user wants a single command that does several things. Let me break down the requirements step by step.

First, find all regular files ending with .log under the $LOGDIR directory, recursively. So I need to use something like find with the -type f and -name "*.log" options. But since the directory is in a variable, I should make sure to quote it properly to handle spaces in the path.

Next, the files must be modified less than 2 days ago. The find command has the -mtime option. Since it's less than 2 days, that would be -mtime -2. Wait, the -mtime uses 24-hour periods. So -mtime -2 means modified within the last 2 days.

Then, the files need to be larger than 1 MiB. The size in find is specified with -size. 1 MiB is 1024*1024 bytes. So -size +1M. Wait, the + means greater than. So -size +1M should be correct.

Now, for each of these files, we need to compress them with gzip while keeping the original. So after finding the files, we need to apply gzip. But how to do that in a pipeline? The find command can execute a command on each file using -exec. So the structure would be something like:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;

Wait, but the -exec option needs to take the file name. But if the file names have spaces, the {} will be expanded correctly as long as we use quotes. But in the -exec, the command is executed with the file name as an argument. So using -exec gzip {} \; should work, because the {} is replaced by the file name, and the \; ends the command.

But wait, the problem says to keep the original file. So gzip will compress the file and create a .gz version, leaving the original. That's correct. So that's the main part.

Now, putting all the options together. Let me check the find command syntax.

The find command would be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;

But need to make sure that the variable $LOGDIR is properly quoted. For example, if LOGDIR has spaces, like "dir with spaces", then using quotes around $LOGDIR is necessary. So the command should be:

find "$LOGDIR" -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;

Yes, that should handle directories with spaces. Also, the -exec option will run gzip on each file found. Since gzip compresses the file and leaves the original, that's what the user wants.

So the entire command is a single line with all these options. Let me check if all the conditions are met: recursive, name ends with .log, modified less than 2 days, larger than 1 MiB, compress with gzip, keep original. Yes.

I think that's the correct command. Let me test it mentally. Suppose there's a file named "test log.txt" in the directory. The -name "*.log" would match it. The -mtime -2 checks the modification time. The -size +1M checks the size. Then gzip is applied. The original remains. So this should work.
</think>

```shell
find "$LOGDIR" -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;
```