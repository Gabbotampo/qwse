<think>
Okay, let's tackle this shell command problem. The user wants a single command that finds specific .log files and compresses them with gzip, keeping the originals. Let me break down the requirements step by step.

First, the directory is stored in $LOGDIR. So I need to start with that variable. The files must be regular files, named ending with .log, recursively. So using find with -type f and -name "*.log" makes sense.

Next, modified less than 2 days ago. The -mtime option in find is for modification time. -mtime -2 means modified within the last 2 days. But wait, the user says "less than 2 days ago", which would be the same as -mtime -2, right? Because -mtime -n is for files modified less than n*24 hours ago. So that's correct.

Then, larger than 1 MiB. The size in find is -size. 1 MiB is 1024*1024 bytes. So -size +1M. But I need to check if the units are correct. Yes, +1M is over 1MiB.

Now, compress each with gzip while keeping the original. So for each file found, run gzip on it. But gzip will overwrite the original by default. So we need to keep the original. How to do that? Use the -k option with gzip? Wait, no. The -k option is for keeping the original when compressing. Wait, no, the -k option is for keeping the original when using -d (decompress). Wait, maybe I should use gzip with the -c option to output to stdout, then redirect to a new file. But that's more steps. Alternatively, maybe use the -k option with gzip. Let me check.

When you run gzip on a file, it compresses it and replaces the original. To keep the original, you can use the -k option. Wait, no. The -k option is for keeping the original when decompressing. Let me think again. If you run gzip with -k, it keeps the original file. So, for example, gzip -k file will compress and keep the original. So that's the way to go. So for each file found, run gzip -k on it.

So putting it all together: find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip -k {} \;

Wait, but the -exec action is to run gzip on each file. And since we want to keep the original, using -k is correct.

But wait, the problem says "compresses each of them with gzip while keeping the original file." So yes, using -k would keep the original. So that's the command.

Now, check for spaces in filenames. The find command with -name "*.log" should handle filenames with spaces, as long as they are properly quoted. But when using -exec, the {} is replaced with the filename, and if the filename has spaces, the -exec needs to handle it. Using -print0 and xargs with -0 would be safer, but with -exec, the default is to split on whitespace. However, if the filenames have spaces, the -exec would treat them as separate arguments. So maybe using -print0 and xargs -0 would be better. But the user wants a single command.

So, the original command as written would work if filenames don't have newlines, which is usually the case. But for safety, maybe use -print0 and xargs -0. Let me adjust.

So the command would be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -print0 | xargs -0 gzip -k

This way, filenames with spaces or newlines are handled properly. Because -print0 outputs null characters, and xargs -0 reads them, so each filename is correctly passed to gzip.

So the final command uses find with the options, pipes to xargs with -0, and then gzip -k. That should handle all cases, including filenames with spaces.

Yes, that should do it. Let me check all the conditions again:

- Regular files: -type f

- Ends with .log: -name "*.log"

- Modified less than 2 days: -mtime -2

- Larger than 1MiB: -size +1M

- Compress with gzip, keep original: gzip -k

Yes. And the use of -print0 and xargs -0 handles filenames with spaces. So this command should work.
</think>

```bash
find $LOGDIR -type f -name '*.log' -mtime -2 -size +1M -print0 | xargs -0 gzip -k
```