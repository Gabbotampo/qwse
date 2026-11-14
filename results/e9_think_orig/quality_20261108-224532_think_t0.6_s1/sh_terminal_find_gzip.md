<think>
Okay, let's tackle this problem step by step. The user wants a single shell command that does several things: find regular files ending with .log under $LOGDIR recursively, modified less than 2 days ago, larger than 1 MiB, then compress each with gzip while keeping the original.

First, I need to use the find command. The basic structure would be find $LOGDIR -type f -name "*.log". But I need to add the modification time and size conditions.

For the modification time, the -mtime option. Since it's less than 2 days, that's -mtime +1? Wait, wait. Wait, -mtime +n means files modified more than n*24 hours ago. So if we want files modified less than 2 days ago, that's -mtime -2. Wait, no. Let me think. The -mtime option takes a number of 24-hour periods. So -mtime -2 means modified less than 2 days ago. Wait, no. Wait, the options are:

- -mtime +n: modified more than n*24 hours ago
- -mtime -n: modified less than n*24 hours ago
- -mtime n: modified exactly n*24 hours ago

So to get files modified less than 2 days ago, we use -mtime -2. But wait, the user says "modified less than 2 days ago", which is the same as "modified within the last 2 days". So yes, -mtime -2.

Then, the size condition. Larger than 1 MiB. The size in find is specified with -size. 1 MiB is 1*1024*1024 bytes. But find's -size can take 'M' for megabytes. So -size +1M would be larger than 1 MiB. Wait, but the exact value depends on how find interprets it. For example, -size +1M is larger than 1 MiB. So that's correct.

So combining these, the find command would be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M

Now, for each of these files, we need to compress them with gzip, keeping the original. So for each file found, run gzip on it. But since the filenames may contain spaces, we need to make sure that the command handles that. Using the -print0 option with find and then processing with xargs -0 would handle filenames with spaces.

So the command would be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -print0 | xargs -0 gzip

But wait, the -print0 is to separate the filenames with NUL, and xargs -0 reads them correctly. That way, even if filenames have spaces or newlines, it's handled.

But wait, the original files need to be kept. Gzip will compress the file and add a .gz extension. So the original is kept, which is what the user wants.

So putting it all together, the command would be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -print0 | xargs -0 gzip

But let me check if all the conditions are met. Let me recheck:

- Regular files: -type f
- Name ends with .log: -name "*.log"
- Modified less than 2 days ago: -mtime -2
- Larger than 1 MiB: -size +1M
- Compress with gzip, keeping original: using gzip on each file.

Yes. So that should work.

But wait, what about the case where a file is exactly 1 MiB? The user wants larger than 1 MiB, so -size +1M is correct.

Also, the -print0 and xargs -0 handle filenames with spaces. So that's correct.

So the final command is as above. Now, I need to make sure that the command is a single line, using pipes and options properly. The code block should contain exactly that command.
</think>

```bash
find $LOGDIR -type f -name '*.log' -mtime -2 -size +1M -print0 | xargs -0 gzip
```