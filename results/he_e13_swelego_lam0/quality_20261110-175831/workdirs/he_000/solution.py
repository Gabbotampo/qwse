from typing import List
import math


def has_close_elements(numbers: List[float], threshold: float) -> bool:
    """ Check if in given list of numbers, are any two numbers closer to each other than
    given threshold.
    >>> has_close_elements([1.0, 2.0, 3.0], 0.5)
    False
    >>> has_close_elements([1.0, 2.8, 3.0, 4.0, 5.0, 2.0], 0.3)
    True
    """
    # Sort the list to make it easier to find close elements
    numbers.sort()
    # Iterate through the list and check the difference between consecutive elements
    for i in range(len(numbers) - 1):
        if math.isclose(numbers[i+1] - numbers[i], 0, abs_tol=threshold):
            return True
    return False
