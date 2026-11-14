<think>
Okay, let's tackle this problem step by step. The user wants a single shell command that finds specific .log files and compresses them with gzip, keeping the originals. Let me break down the requirements.

First, the directory is stored in $LOGDIR. So the command should start with something that uses that variable. The files need to be regular files (so -type f), ending with .log, and recursively searched. So find with -name "*.log" and -type f.

Next, the files should be modified less than 2 days ago. The -mtime option in find uses the number of days since modification. So -mtime -2 for less than 2 days.

They also need to be larger than 1 MiB. The size in find is specified with -size. 1 MiB is 1048576 bytes. So -size +1M (since + means larger than).

Now, for each of these files, we need to compress them with gzip while keeping the original. So for each file found, run gzip on it. But since the filenames may have spaces, we need to make sure that the command handles that properly.

Using find with -exec should work. The command would be something like:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;

But wait, the problem says to compress each of them with gzip while keeping the original. Gzip will compress the file and create a .gz file, leaving the original. That's correct.

But need to make sure that the find command correctly handles filenames with spaces. Since we're using -exec with {}, which is properly quoted, it should handle spaces as part of the filename.

So putting it all together, the command should be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;

Let me check the options again. -mtime -2 means modified less than 2 days ago. -size +1M is greater than 1MiB. Yes.

So that's the command. It uses pipes? Well, find with -exec doesn't need pipes. So the command is as above.
</think>

```sh
find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;
```