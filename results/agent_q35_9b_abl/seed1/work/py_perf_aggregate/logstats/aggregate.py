def unique_messages(records) -> list:
    """Distinct messages in order of first appearance."""
    seen = []
    for r in records:
        if r.msg not in seen:
            seen.append(r.msg)
    return seen


def count_by_level(records) -> dict:
    counts = {}
    for r in records:
        counts[r.level] = counts.get(r.level, 0) + 1
    return counts


def top_messages(records, n: int) -> list:
    """The n most frequent messages as (msg, count), most frequent first, ties by message text."""
    counted = [(m, sum(1 for r in records if r.msg == m)) for m in unique_messages(records)]
    counted.sort(key=lambda x: (-x[1], x[0]))
    return counted[:n]
