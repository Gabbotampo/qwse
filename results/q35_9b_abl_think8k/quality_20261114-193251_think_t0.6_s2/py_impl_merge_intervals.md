<think>

</think>

```python
from typing import List, Tuple

def merge_intervals(intervals: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
    if len(intervals) <= 1:
        return intervals
    
    # Create a copy of intervals to avoid modifying the original list
    sorted_intervals = sorted(intervals, key=lambda x: x[0])
    
    merged = [sorted_intervals[0]]
    
    for current_start, current_end in sorted_intervals[1:]:
        last_start, last_end = merged[-1]
        
        # Check if the current interval overlaps or touches the last one
        if current_start <= last_end:
            # Merge by updating the end of the last interval
            merged[-1] = (last_start, max(last_end, current_end))
        else:
            # No overlap, add the current interval to the list
            merged.append((current_start, current_end))
    
    return merged
```