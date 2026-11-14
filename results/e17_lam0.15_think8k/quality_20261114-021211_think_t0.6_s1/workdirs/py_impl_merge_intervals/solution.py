def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not intervals:
        return []
    sorted_intervals = sorted(intervals, key=lambda x: x[0])
    result = []
    current = sorted_intervals[0]
    for interval in sorted_intervals[1:]:
        if current[1] >= interval[0]:
            current = (current[0], max(current[1], interval[1]))
        else:
            result.append(current)
            current = interval
    result.append(current)
    return result
