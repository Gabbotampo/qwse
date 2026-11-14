def unique_messages(records) -> list:
    """Distinct messages in order of first appearance."""
    seen = []
    for r in records:
        if r.msg not in seen:
            seen.append(r.msg)
    return seen


def count_by_level(records) -> dict:
    levels, counts = [], []
    for r in records:
        if r.level in levels:
            counts[levels.index(r.level)] += 1
        else:
            levels.append(r.level)
            counts.append(1)
    return dict(zip(levels, counts))


def top_messages(records, n: int) -> list:
    """The n most frequent messages as (msg, count), most frequent first, ties by message text."""
    from collections import defaultdict
    counts = defaultdict(int)
    for r in records:
        counts[r.msg] += 1
    counted = list(counts.items())
    counted.sort(key=lambda x: (-x[1], x[0]))
    return counted[:n]
