from typing import List, Tuple

def find_closest_elements(numbers: List[float]) -> Tuple[float, float]:
    numbers.sort()
    min_diff = float('inf')
    result = (numbers[0], numbers[1])
    for i in range(len(numbers) - 1):
        a, b = numbers[i], numbers[i+1]
        diff = b - a
        if diff < min_diff:
            min_diff = diff
            result = (a, b)
    return result
