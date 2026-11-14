def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not intervals:
        return []
    intervals.sort(key=lambda x: x[0])
    result = [intervals[0]]
    for i in range(1, len(intervals)):
        last_start, last_end = result[-1]
        current_start, current_end = intervals[i]
        if current_start <= last_end:
            new_end = max(last_end, current_end)
            result[-1] = (last_start, new_end)
        else:
            result.append(intervals[i])
    return result
