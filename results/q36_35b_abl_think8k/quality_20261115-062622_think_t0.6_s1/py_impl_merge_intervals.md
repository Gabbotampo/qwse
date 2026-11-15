

```python
def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not intervals:
        return []
    
    # Create a copy to avoid modifying the input
    sorted_intervals = sorted(intervals, key=lambda x: x[0])
    
    merged = []
    for interval in sorted_intervals:
        if not merged:
            merged.append(list(interval))
        else:
            last = merged[-1]
            # Check if the current interval overlaps or touches the last merged interval
            if interval[0] <= last[1]:
                # Merge them
                last[1] = max(last[1], interval[1])
            else:
                merged.append(list(interval))
    
    # Convert to tuples
    return [tuple(interval) for interval in merged]
```