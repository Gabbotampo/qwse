# sched

`occurrences(start, day, count)` returns the first `count` run dates **on or after** `start` of a
monthly job that runs on day `day` (1-31) of every month. In a month shorter than `day`, the job runs
on the last day of that month. A `day` outside 1-31 raises `ValueError`.
