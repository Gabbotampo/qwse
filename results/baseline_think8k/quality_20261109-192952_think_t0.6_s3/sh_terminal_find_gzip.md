<think>
Okay, let's tackle this problem. The user wants a single shell command that does several things. Let me break down the requirements.

First, find all regular files ending with .log under $LOGDIR recursively. So, I need to use something like find with -type f and name ending in .log. The -name option can use a pattern like *.log, but since filenames may have spaces, I should use -print0 and read with null terminators to handle spaces properly.

Next, the files must be modified less than 2 days ago. The -mtime option in find uses 24-hour periods. So -mtime -2 would mean modified within the last 2 days. Wait, but -mtime -n means files modified n*24 hours ago or later. So for less than 2 days, it's -mtime -2.

Then, the files need to be larger than 1 MiB. The size in find is specified with -size. 1 MiB is 1048576 bytes. So -size +1M would work. But maybe using -size +1M is better because it's in megabytes. Wait, the units: M is 1024*1024 bytes. So yes, -size +1M is correct.

Once these files are found, each needs to be compressed with gzip while keeping the original. So for each file found, we need to run gzip on it. But since find can execute commands, maybe using -exec with gzip. However, since filenames can have spaces, we need to use -print0 and then process with a loop that handles null terminators.

Putting it all together: find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -print0 | while IFS= read -r -d $'\0' file; do gzip "$file"; done

Wait, but the -print0 is for null-terminated output, and the while loop uses read with -d $'\0' to read null-terminated lines. That should handle filenames with spaces.

But wait, the command needs to be a single shell command. So using a pipeline with find and a while loop. Also, the -print0 is important to avoid issues with spaces or newlines in filenames.

Let me check the order of the options. The find command should have all the criteria: type f, name, mtime, size. Then, the -print0 to handle filenames with spaces. Then pipe to a while loop that reads each file and applies gzip.

Yes, that should work. So the command would be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -print0 | while IFS= read -r -d $'\0' file; do gzip "$file"; done

But wait, the -name "*.log" might not match filenames with spaces. But since we're using -print0 and reading with null terminators, that's okay. The -name is applied before the -print0, so it's okay.

Another thing: the -size +1M is correct for larger than 1 MiB. The -mtime -2 is correct for modified less than 2 days ago.

So this command should do all the required steps. Let me test this in my mind. For each file matching the criteria, gzip is run, which compresses the file and keeps the original. Yes.

So the final command is as written.
</think>

```bash
find "$LOGDIR" -type f -name "*.log" -mtime -2 -size +1M -print0 | while IFS= read -r -d $'\0' file; do gzip "$file"; done
```