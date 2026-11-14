import math

def pluck(arr):
    if not arr:
        return []
    min_even_val = math.inf
    min_index = -1
    for idx, val in enumerate(arr):
        if val % 2 == 0 and val < min_even_val:
            min_even_val = val
            min_index = idx
    if min_even_val == math.inf:
        return []
    return [min_even_val, min_index]
