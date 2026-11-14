from typing import List, Tuple

def find_closest_elements(numbers: List[float]) -> Tuple[float, float]:
    """ From a supplied list of numbers (of length at least two) select and return two that are the closest to each
    other and return them in order (smaller number, larger number).
    """
    numbers_sorted = sorted(numbers)
    min_diff = float('inf')
    result = (numbers_sorted[0], numbers_sorted[1])
    
    for i in range(len(numbers_sorted) - 1):
        current_diff = numbers_sorted[i+1] - numbers_sorted[i]
        if current_diff < min_diff:
            min_diff = current_diff
            result = (numbers_sorted[i], numbers_sorted[i+1])
    
    return result
