def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not intervals:
        return []
    sorted_intervals = sorted(intervals, key=lambda x: x[0])
    result = []
    current_start, current_end = sorted_intervals[0]
    for interval in sorted_intervals[1:]:
        if interval[0] <= current_end:
            current_end = max(current_end, interval[1])
        else:
            result.append((current_start, current_end))
            current_start, current_end = interval
    result.append((current_start, current_end))
    return result
