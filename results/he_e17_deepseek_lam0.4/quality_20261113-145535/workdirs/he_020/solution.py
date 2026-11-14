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
    numbers.sort()
    # Initialize the minimum difference to a large number
    min_diff = float('inf')
    # Initialize the closest pair
    closest_pair = (numbers[0], numbers[1])
    
    # Iterate through the list to find the closest pair
    for i in range(len(numbers) - 1):
        current_diff = numbers[i+1] - numbers[i]
        if current_diff < min_diff:
            min_diff = current_diff
            closest_pair = (numbers[i], numbers[i+1])
    
    return closest_pair
