def unique_messages(records) -> list:
    """Distinct messages in order of first appearance."""
    seen = []
    seen_set = set()
    for r in records:
        if r.msg not in seen_set:
            seen.append(r.msg)
            seen_set.add(r.msg)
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
    counts = {}
    for r in records:
        counts[r.msg] = counts.get(r.msg, 0) + 1
    counted = [(m, counts[m]) for m in unique_messages(records)]
    counted.sort(key=lambda x: (-x[1], x[0]))
    return counted[:n]
