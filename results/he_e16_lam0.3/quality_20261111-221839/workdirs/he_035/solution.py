from typing import List

def max_element(l: List[int]) -> int:
    """Return maximum element in the list."""
    if not l:
        raise ValueError("max_element() arg is an empty sequence")
    max_val = l[0]
    for num in l[1:]:
        if num > max_val:
            max_val = num
    return max_val
