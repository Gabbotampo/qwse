from typing import List

def solution(lst: List[int]) -> int:
    """Given a non-empty list of integers, return the sum of all of the odd elements that are in even positions."""
    total = 0
    for index, value in enumerate(lst):
        if index % 2 == 0 and value % 2 == 1:
            total += value
    return total
