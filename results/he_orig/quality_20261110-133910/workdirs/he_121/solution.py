from typing import List

def solution(lst: List[int]) -> int:
    """Given a non-empty list of integers, return the sum of all of the odd elements that are in even positions."""
    total = 0
    for i in range(len(lst)):
        if i % 2 == 0 and lst[i] % 2 == 1:
            total += lst[i]
    return total
