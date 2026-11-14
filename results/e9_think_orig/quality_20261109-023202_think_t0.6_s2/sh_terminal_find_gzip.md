<think>
Okay, let's see. The user wants a single shell command that does several things. Let me break down the requirements.

First, find all regular files ending with .log under $LOGDIR recursively. So, the find command is probably needed here. The options would be -type f for regular files, -name "*.log" for the name ending in .log. Since it's recursive, we need to use -exec or maybe -print with pipes.

Next, the files must be modified less than 2 days ago. That's -mtime -2 in find. Wait, -mtime -n means files modified n days ago or less. So -mtime -2 would be files modified within the last 2 days.

Also, the files need to be larger than 1 MiB. The size in find is -size, and 1 MiB is 1M. So -size +1M. Wait, the syntax for size is like +1M for greater than 1M. So that's correct.

Then, for each of these files, we need to compress them with gzip while keeping the original. So, for each file found, run gzip on it. But since the filenames may have spaces, we need to make sure that the command handles that correctly.

So, the find command would collect all the files matching the criteria, and then apply gzip to each. The way to do that is to use -exec with find. But since the command needs to be a single line, using -exec with + would be better than multiple -exec.

Putting it all together: find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;.

Wait, but the user says to keep the original file. So gzip will compress the file and create a .gz version. That's correct. The original is kept, and the compressed version is created. So that's right.

But wait, what about filenames with spaces? The -exec option will handle that as long as the filenames are passed correctly. Using {} as the argument and \; as the separator. So that should work.

So the full command would be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip {} \;

But need to make sure that the order of the options is correct. Let me check the find syntax. The options are all passed to find, and the -exec is the action. So yes.

So the final command is that. Let me test in my mind. For example, if there's a file named "test log.log" (with space), find would handle it because the -name "*.log" would match it (assuming the name is exactly that). Wait, but the -name uses shell pattern matching. So if the file is "test log.log", then the -name "*.log" would match it. Wait, no. Because the pattern is "*.log", which matches any file ending with .log. So "test log.log" ends with .log, so it would match. So that's correct.

So the command should work. So the answer is that find command with all the options and -exec gzip.
</think>

```bash
find $LOGDIR -type f -name '*.log' -mtime -2 -size +1M -exec gzip {} \;
```