from typing import List, Tuple
import math


def find_closest_elements(numbers: List[float]) -> Tuple[float, float]:
    """ From a supplied list of numbers (of length at least two) select and return two that are the closest to each
    other and return them in order (smaller number, larger number).
    >>> find_closest_elements([1.0, 2.0, 3.0, 4.0, 5.0, 2.2])
    (2.0, 2.2)
    >>> find_closest_elements([1.0, 2.0, 3.0, 4.0, 5.0, 2.0])
    (2.0, 2.0)
    """
    # Sort the list to make finding the closest elements easier
    numbers.sort()
    closest_diff = math.inf
    closest_pair = (numbers[0], numbers[1])
    
    # Iterate through the list and compare adjacent elements
    for i in range(1, len(numbers)):
        current_diff = numbers[i] - numbers[i - 1]
        if current_diff < closest_diff:
            closest_diff = current_diff
            closest_pair = (numbers[i - 1], numbers[i])
    
    return closest_pair
