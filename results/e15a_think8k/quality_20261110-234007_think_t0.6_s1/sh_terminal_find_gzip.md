<think>
Okay, let's tackle this shell command problem. The user wants a single command that finds all .log files in the LOGDIR directory (recursively), modified less than 2 days ago, larger than 1 MiB, compresses each with gzip while keeping the original. And filenames may have spaces.

First, I need to use the find command. The basic structure for find is find [path] [expression]. The path is $LOGDIR. The expression should include the name ending with .log, so -name "*.log". But since filenames can have spaces, using quotes around the pattern is important.

Next, the modification time: modified less than 2 days ago. The -mtime option in find uses 24-hour periods. So -mtime -2 means modified less than 2 days ago. But wait, -mtime -2 is for files modified within the last 2 days. Correct.

Then, the size: larger than 1 MiB. The size in find is specified with -size. 1 MiB is 1024*1024 bytes. So -size +1M. The + means larger than.

So combining these, the find command would be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M

Now, for each of these files, we need to compress them with gzip while keeping the original. So for each file found, run gzip on it. But gzip will compress the file and create a .gz version, leaving the original. So the command would be to run gzip on each file found.

So the full command would be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;

But wait, the -exec action is to execute gzip on each file. The {} is replaced by the file name, and \; ends the -exec.

But need to make sure that the filenames with spaces are handled correctly. Since find with -exec uses the full path, which includes spaces, and gzip can handle that as long as the filename is properly quoted. However, in the -exec action, the {} is expanded to the full path, which should be correctly handled by gzip. So the command should work.

Putting it all together, the command is:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;

Let me check for any possible issues. The -name "*.log" may not handle filenames with spaces, but since the -name is part of the find expression, and the pattern is "*.log", it should match the names correctly. For example, a file named "file with space.log" would match because the name ends with .log. The find command's -name uses shell-style patterns, so spaces in the filename are okay as long as the pattern is correctly quoted. Since we're using quotes around the pattern in the -name, it should be okay.

Another thing: the -size +1M is correct for larger than 1 MiB. The -mtime -2 is correct for less than 2 days ago. And -type f ensures it's a regular file, not a directory.

Yes, that should work. So the final command is as above.
</think>

```bash
find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;
```