from typing import List
from collections import defaultdict


def remove_duplicates(numbers: List[int]) -> List[int]:
    """ From a list of integers, remove all elements that occur more than once.
    Keep order of elements left the same as in the input.
    >>> remove_duplicates([1, 2, 3, 2, 4])
    [1, 3, 4]
    """
    count = defaultdict(int)
    for num in numbers:
        count[num] += 1
    
    result = []
    seen = set()
    for num in numbers:
        if count[num] == 1 and num not in seen:
            result.append(num)
            seen.add(num)
    return result
