```python
def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not intervals:
        return []

    # Create a sorted copy to avoid modifying the original list
    sorted_intervals = sorted(intervals, key=lambda x: x[0])
    merged = []

    current_start, current_end = sorted_intervals[0]

    for start, end in sorted_intervals[1:]:
        if start <= current_end:
            # Overlapping or touching intervals, extend the current end
            current_end = max(current_end, end)
        else:
            # No overlap, push the current interval and reset
            merged.append((current_start, current_end))
            current_start, current_end = start, end

    # Append the last interval
    merged.append((current_start, current_end))

    return merged
```