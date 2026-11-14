<think>
Okay, let's tackle this shell command problem. The user wants to find all regular files ending with .log in the $LOGDIR directory recursively. They need to be modified less than two days ago and larger than 1 MiB. Then, each of these files should be compressed with gzip, keeping the original.

First, I need to find the files. The find command is the way to go. Let's break down the criteria:

- Regular files: -type f
- Name ends with .log: -name "*.log"
- Modified less than 2 days ago: -mtime -2 (since -mtime uses 24-hour periods)
- Larger than 1 MiB: -size +1M (note that the size is in 512-byte blocks, but +1M is 1 million bytes, which is correct)

So the find command would be something like:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M

But wait, the user mentioned that filenames may contain spaces. The find command with -name "*.log" should handle that, as it's using pattern matching, and spaces in filenames are okay as long as they're quoted properly. Since the variable $LOGDIR is used, we should make sure it's properly quoted to handle spaces in the directory path.

Next, for each of these files, we need to compress them with gzip while keeping the original. The gzip command will overwrite the original file by default, so we need to make sure we keep the original. The -k option with gzip keeps the original files. But wait, the problem says "keeping the original file", so we need to use -k to prevent gzip from deleting the original.

So the command would be to pipe the find results to gzip -k. However, find can execute commands on each file. So using -exec with find.

Putting it all together: find $LOGDIR ... -exec gzip -k {} \;

But wait, the find command needs to have the correct options. Let me check the order of options. Also, the -size and -mtime options: -mtime -2 means modified less than 2 days ago. And -size +1M is larger than 1 MiB.

So the full find command would be:

find "$LOGDIR" -type f -name "*.log" -mtime -2 -size +1M -exec gzip -k {} \;

But wait, the user says "compresses each of them with gzip while keeping the original file". The -k option in gzip keeps the original, so that's correct. But does gzip -k work with multiple files? Yes, because -exec runs gzip on each file individually.

Another thing to consider: the -name "*.log" might not match filenames with spaces. But since we're using -name, and the pattern is "*.log", it should match any file ending with .log, regardless of spaces in the name. For example, "file with spaces.log" would be matched.

Wait, but if the filename has spaces, then when find lists them, they are passed as arguments to gzip. The -exec command will receive each filename as an argument, and since the filenames are quoted properly, the spaces are handled. So using -exec with {} \; should work.

So the entire command is:

find "$LOGDIR" -type f -name "*.log" -mtime -2 -size +1M -exec gzip -k {} \;

But let me check if the order of options in find matters. The order of -type f, -name, -mtime, -size doesn't matter as long as all are included. So that's okay.

Another thing: the -size +1M is in bytes, right? The find manual says that -size +1M is 1 million bytes. So that's correct for 1 MiB.

So the final command is as above. Let me make sure there are no typos. The variable is $LOGDIR, so it's quoted to handle spaces in the directory path. The -exec option uses {} and \; to execute gzip on each file. The -k option keeps the original.

Yes, that should do it.
</think>

```bash
find "$LOGDIR" -type f -name "*.log" -mtime -2 -size +1M -exec gzip -k {} \;
```