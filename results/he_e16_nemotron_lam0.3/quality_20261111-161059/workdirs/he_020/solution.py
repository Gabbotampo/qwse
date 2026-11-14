from typing import List, Tuple


def find_closest_elements(numbers: List[float]) -> Tuple[float, float]:
    """ From a supplied list of numbers (of length at least two) select and return two that are the closest to each
    other and return them in order (smaller number, larger number).
    """
    numbers.sort()
    min_diff = float('inf')
    closest_pair = (numbers[0], numbers[1])
    
    for i in range(len(numbers) - 1):
        current_diff = numbers[i+1] - numbers[i]
        if current_diff < min_diff:
            min_diff = current_diff
            closest_pair = (numbers[i], numbers[i+1])
    
    return closest_pair
