<think>
Okay, let's tackle this shell command problem. The user wants a single shell command that does several things. Let me break down the requirements step by step.

First, find all regular files ending with .log under $LOGDIR recursively. So I need to use something like find with -type f and -name "*.log". But since filenames may have spaces, I should make sure to handle that properly, maybe using -print0 and xargs -0 or similar.

Next, the files must be modified less than 2 days ago. That translates to -mtime -2 in find. Wait, -mtime -2 means modified within the last 2 days, right? Yes, because mtime is measured in 24-hour periods. So that's correct.

Then, they need to be larger than 1 MiB. So -size +1M. But wait, the size options can be a bit tricky. The + means greater than, and 1M is 1 megabyte. So that's right.

Once these files are found, each should be compressed with gzip while keeping the original. So for each file, run gzip on it. But since we want to keep the original, we need to make sure gzip doesn't delete the original. By default, gzip -c would compress and output to stdout, but if we just do gzip filename, it compresses and replaces the original. Wait, but the problem says to keep the original. Oh, wait, maybe the user wants to compress each file, but keep the original. So perhaps we need to use gzip -c to compress and then save it with a .gz extension. But how to do that in a pipeline?

Wait, the command should process each file found, compress it with gzip, and keep the original. So for each file, we need to run gzip on it, which would compress it and replace the original. Wait, but that would delete the original. Hmm. Wait, no. If you run gzip on a file, it compresses it and replaces the original. So if the user wants to keep the original, perhaps they want to keep the original and create a .gz version. Wait, but the problem says "compresses each of them with gzip while keeping the original file." So maybe we need to create a compressed version without deleting the original. So perhaps using gzip -c to output to stdout and then redirect that to a .gz file. But how to do that for each file?

So for each file, we can do something like gzip -c filename > filename.gz. But then we have to make sure that the original is kept. But in that case, the original would be kept, and a .gz file is created. So that's correct. So for each file found, run gzip -c and redirect to filename.gz.

So putting it all together: find the files, then for each, run gzip -c and redirect to .gz.

But how to integrate that into the find command. The find command can execute a command for each file. So using -exec option. But since we need to process each file, perhaps:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip -c {} > {}.gz \;

Wait, but the -exec option runs the command for each file. However, the redirection {} > {}.gz would work if each file is processed one by one. But in the case of multiple files, each -exec would run the command for one file, so the redirection would be per file. That should work.

Wait, but when using -exec with multiple files, each file is processed in sequence. So for each file, the command is executed. So for example, if there are two files, file1.log and file2.log, then the command would be:

gzip -c file1.log > file1.log.gz

gzip -c file2.log > file2.log.gz

Which is exactly what we want. So that should work.

But wait, the problem says "File names may contain spaces." So when using {} in the -exec, it's okay because find handles the filenames properly, including spaces. So that's covered.

Putting it all together:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip -c {} > {}.gz \;

Wait, but the redirection is part of the -exec command. So each -exec runs the command, which is gzip -c {} > {}.gz. But in this case, the redirection is relative to the current directory. But since the files are found under $LOGDIR, and the redirection is {}.gz, which would be relative to the current directory. Wait, but if the current directory is not $LOGDIR, then the .gz files would be created in the current directory. But the problem says to compress each of them, so maybe that's acceptable. However, if the user wants the .gz files to be in the same directory as the original files, then that's correct. Because {} is the path to the original file, so {}.gz would be the same directory with .gz added.

Yes, that makes sense. So the command should work.

Wait, but what if the original file is in a subdirectory? For example, if the original is /path/to/file.log, then {}.gz would be /path/to/file.log.gz, which is correct.

So yes, that should work.

But wait, the command is written as:

find $LOGDIR ... -exec gzip -c {} > {}.gz \;

But in the -exec, the command is gzip -c {} > {}.gz. So for each file, the gzip command is run, and the output is redirected to {}.gz. So that's correct.

So the entire command would be:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip -c {} > {}.gz \;

But wait, the redirection is part of the -exec command. So each -exec runs the gzip command with redirection. But when using -exec, the command is executed once per file, so the redirection should work.

But let me test this. Suppose we have a file named "test log.log" in $LOGDIR. Then find would find it, and run gzip -c "test log.log" > "test log.log.gz". That would work because the redirection is done for each file. So yes.

Therefore, the final command is:

find $LOGDIR -type f -name "*.log" -mtime -2 -size +1M -exec gzip -c {} > {}.gz \;

But wait, the problem says "compresses each of them with gzip while keeping the original file." So using gzip -c and redirecting to .gz would keep the original. Because gzip -c compresses and outputs to stdout, which is redirected to the .gz file. The original file remains untouched. So that's correct.

Yes, this should satisfy all conditions.
</think>

```bash
find "$LOGDIR" -type f -name "*.log" -mtime -2 -size +1M -exec gzip -c {} > {}.gz \;
```