<think>
Okay, let's tackle this problem step by step. The user wants a single shell command that does several things. Let me break down the requirements first.

First, find all regular files ending with .log under the directory in $LOGDIR, recursively. So, the find command is a good start. The options for find would be -type f for regular files, -name "*.log" for the name ending in .log, and -path to start from $LOGDIR. But since it's recursive, maybe just -name with the pattern.

Next, the files must be modified less than 2 days ago. The -mtime option in find is for modification time. -mtime -2 means modified less than 2 days ago. But wait, mtime is in days, so -mtime -2 is correct.

Then, the files must be larger than 1 MiB. The size in find is specified with -size. 1 MiB is 1024*1024 bytes, so -size +1M. The + sign means greater than.

Once these files are found, each needs to be compressed with gzip while keeping the original. So for each file found, we need to run gzip on it. But since the filenames may contain spaces, we need to ensure that the command handles spaces properly. Using find's -print0 option to separate filenames with null characters, then using xargs -0 to handle them safely.

Putting it all together: find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -print0 | xargs -0 gzip

Wait, but the original files should be kept. When you run gzip on a file, it compresses it and appends .gz. So the original is kept, and the compressed version is created. That's correct.

Check for spaces in filenames: using -print0 and xargs -0 ensures that filenames with spaces are handled correctly.

So the command would be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -print0 | xargs -0 gzip

Yes, that should do it. Let me check each part again.

- find $LOGDIR: starts from the LOGDIR variable.
- -type f: only regular files.
- -name "*.log": names ending with .log.
- -mtime -2: modified less than 2 days ago.
- -size +1M: larger than 1 MiB.
- -print0: null-separated output.
- xargs -0 gzip: process each file with gzip, keeping the original.

Yes, that seems to meet all the requirements. The command is a single line with pipes and uses xargs to handle filenames with spaces.
</think>

```bash
find "$LOGDIR" -type f -name "*.log" -mtime -2 -size +1M -print0 | xargs -0 gzip
```