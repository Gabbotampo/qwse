<think>
Okay, let's see. The user wants a single shell command that does several things. Let me break down the requirements.

First, find all regular files ending in .log under $LOGDIR recursively. So using find with -type f and name ending with .log. The name pattern would be -name "*.log".

Then, these files need to be modified less than 2 days ago. So the -mtime option. Since -mtime is based on 24-hour periods, -mtime +1 would mean modified more than 1 day ago, but we want less than 2 days, so maybe -mtime -2? Wait, the exact syntax is -mtime +N for more than N days, -mtime -N for less than N days. So for less than 2 days ago, it's -mtime -2. Wait, no. Let me think. If a file was modified 1 day ago, that's within 2 days. So -mtime -2 would include files modified less than 2 days ago. Yes.

Next, the files must be larger than 1 MiB. The size option is -size. 1 MiB is 1048576 bytes. But in find, the size can be specified with suffixes. So -size +1M. Because + means larger than. So that's correct.

Once these files are found, each should be compressed with gzip while keeping the original. So for each file found, run gzip on it. But since the filenames may contain spaces, we need to make sure that the command handles that. Using the find command's -exec option with + to pass multiple files at once, but in the command, we need to use the proper quoting.

Wait, the command should be something like:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;

But wait, the -exec action is to run gzip on each file. However, the original file is kept, and gzip creates a .gz file. So that's correct.

But wait, the user says "compresses each of them with gzip while keeping the original file." So yes, that's what gzip does by default. So that's correct.

But need to make sure that the command is properly quoted. Also, the variable $LOGDIR may have spaces in it? Well, the find command will handle that if the variable is properly quoted. So the command should be:

find "$LOGDIR" -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;

But wait, the -exec option uses {} as the argument, and \; terminates the command. So that should work.

Wait, but what if the directory name has spaces? For example, if LOGDIR is "/path with spaces/logs", then putting it in quotes is important. So the command should have the $LOGDIR in quotes.

So the entire command would be:

find "$LOGDIR" -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;

But let me check the options again. The -name "*.log" will match files ending with .log, but it's case-sensitive. The user didn't specify case, so assuming that's okay.

So putting it all together, that's the command. Let me check if all the conditions are met.

Yes, the command uses find with the correct options, and then executes gzip on each matching file. The original files are kept, and the compressed versions are created. The filenames with spaces are handled because the find command uses quotes around $LOGDIR and the {} is properly quoted in the -exec.

So the final command should be that.
</think>

```bash
find "$LOGDIR" -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;
```