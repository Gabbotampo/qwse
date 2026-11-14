<think>
Okay, let's tackle this problem. The user wants a single shell command that does several things. Let me break down the requirements step by step.

First, find all regular files ending with .log in the $LOGDIR directory recursively. So, the find command will be used here. The options needed are -type f for regular files, -name "*.log" for the name ending in .log, and -mindepth 1 to avoid the directory itself if needed. Also, since it's recursive, -recurse or just using -name with * should handle that.

Next, the files must be modified less than 2 days ago. The -mtime option in find is for modification time. Since it's less than 2 days, -mtime -2 would work. But wait, -mtime -n means files modified n*24 hours ago. So -mtime -2 would be files modified less than 2 days ago. Correct.

Then, the files must be larger than 1 MiB. The size in find is handled by -size. 1 MiB is 1*1024*1024 bytes. So -size +1M. The + sign indicates greater than.

So combining these, the find command would be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M

Now, for each of these files, we need to compress them with gzip while keeping the original. So for each file found, run gzip on it. But since filenames may contain spaces, we need to ensure that the filenames are properly quoted.

The find command can execute a command on each file using -exec. So, the -exec option would be followed by gzip {} \;. The {} is replaced by the filename, and \; terminates the command.

Putting it all together, the command would be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;

Wait, but what about the original file? gzip will compress the file and create a .gz version. The original file is kept, which is what the user wants. So that's correct.

Now, check if all the conditions are met. The command uses find with the correct options, and executes gzip on each matching file. The pipes aren't needed here because find is directly executing the command. So the entire command is a single shell command.

Testing for possible issues: if filenames have spaces, the -exec with {} should handle them correctly as long as the command is properly quoted. Since gzip is called with {}, which is the filename, and the shell handles the expansion, it should work.

So the final command should be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;

Yes, that should do it.
</think>

```bash
find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;
```