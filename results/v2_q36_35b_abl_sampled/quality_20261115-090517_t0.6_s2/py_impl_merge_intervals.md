```python
def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not intervals:
        return []
    
    # Create a copy of the input list sorted by start time
    sorted_intervals = sorted(intervals, key=lambda x: x[0])
    
    merged = []
    for interval in sorted_intervals:
        if not merged:
            merged.append(interval)
        else:
            last = merged[-1]
            # Check if current interval overlaps or touches the last merged interval
            if interval[0] <= last[1]:
                # Merge them by extending the end if necessary
                merged[-1] = (last[0], max(last[1], interval[1]))
            else:
                merged.append(interval)
    
    return merged
```