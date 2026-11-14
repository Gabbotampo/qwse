from typing import List, Tuple
import math


def find_closest_elements(numbers: List[float]) -> Tuple[float, float]:
    """ From a supplied list of numbers (of length at least two) select and return two that are the closest to each
    other and return them in order (smaller number, larger number).
    """
    # Sort the list to make it easier to find the closest pair
    numbers_sorted = sorted(numbers)
    min_diff = math.inf
    closest_pair = (numbers_sorted[0], numbers_sorted[1])
    
    # Iterate through the sorted list to find the minimum difference
    for i in range(len(numbers_sorted) - 1):
        current_diff = numbers_sorted[i+1] - numbers_sorted[i]
        if current_diff < min_diff:
            min_diff = current_diff
            closest_pair = (numbers_sorted[i], numbers_sorted[i+1])
    
    return closest_pair
