from typing import List, Tuple


def find_closest_elements(numbers: List[float]) -> Tuple[float, float]:
    """ From a supplied list of numbers (of length at least two) select and return two that are the closest to each
    other and return them in order (smaller number, larger number).
    >>> find_closest_elements([1.0, 2.0, 3.0, 4.0, 5.0, 2.2])
    (2.0, 2.2)
    >>> find_closest_elements([1.0, 2.0, 3.0, 4.0, 5.0, 2.0])
    (2.0, 2.0)
    """
    # Sort the list to make it easier to find the closest elements
    numbers_sorted = sorted(numbers)
    min_diff = float('inf')
    closest_pair = (numbers_sorted[0], numbers_sorted[1])
    
    # Iterate through the sorted list and find the minimum difference
    for i in range(1, len(numbers_sorted) - 1):
        current_diff = numbers_sorted[i+1] - numbers_sorted[i]
        if current_diff < min_diff:
            min_diff = current_diff
            closest_pair = (numbers_sorted[i], numbers_sorted[i+1])
    
    return closest_pair
