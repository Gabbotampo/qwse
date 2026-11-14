<think>
Okay, let's tackle this problem. The user wants a single shell command that does several things. Let me break down the requirements step by step.

First, find all regular files ending with .log in the $LOGDIR directory recursively. So, the find command is needed here. The options would be -type f for regular files, -name "*.log" for the name ending in .log, and -path to start from $LOGDIR. But since it's recursive, maybe just using -name with the pattern and -type f is enough. Wait, the -name "*.log" would match files with .log at the end, but if the directory is $LOGDIR, then the path is handled by the find command.

Next, the files must be modified less than 2 days ago. The -mtime option in find is for modification time. -mtime -2 means modified less than 2 days ago. But need to check if it's correct. Yes, -mtime -n means modified less than n*24 hours.

Then, the files must be larger than 1 MiB. The -size option can be used. 1 MiB is 1048576 bytes. So -size +1M would be larger than 1 MiB. But need to confirm the syntax. The + sign means greater than, and M is for megabytes.

Once these files are found, each should be compressed with gzip while keeping the original. So, for each file found, run gzip on it. But gzip will compress the file and create a .gz version, leaving the original. So the command would be to run gzip on each of the found files.

Putting it all together: find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M | xargs gzip. Wait, but what about filenames with spaces? Using xargs is okay as long as the filenames are properly quoted. However, if the filenames have newlines, xargs might split them incorrectly. But the problem says that the filenames may contain spaces, not newlines. So assuming that's acceptable, xargs should work.

Alternatively, using -print0 with find and then using null terminators with xargs -0. But the user says to use a single command. Let me check: if the filenames have spaces, using xargs without -0 could split them into multiple arguments. For example, if a file is "file with space.log", xargs would process it as two arguments. But since the find command's -name "*.log" matches the entire name, and the files are regular files, the find command would pass the full path, which includes spaces. So using xargs with the default behavior would split on spaces, which would cause problems. Therefore, better to use null terminators.

So the correct approach is to use find with -print0, then xargs -0 gzip. So the command would be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -print0 | xargs -0 gzip

Yes, that handles filenames with spaces and newlines. So the final command is that.

Let me check each part again:

- find $LOGDIR: starts in the LOGDIR.

-type f: only regular files.

-name "*.log": names ending with .log.

-mtime -2: modified less than 2 days ago.

-size +1M: larger than 1 MiB.

-print0: null-terminated output.

xargs -0 gzip: process each null-terminated file name, apply gzip.

Yes, that should work. So the command is as above.
</think>

```bash
find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -print0 | xargs -0 gzip
```