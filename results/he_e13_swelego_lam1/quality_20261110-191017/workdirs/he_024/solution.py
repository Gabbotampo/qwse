from math import sqrt

def largest_divisor(n: int) -> int:
    """ For a given number n, find the largest number that divides n evenly, smaller than n
    >>> largest_divisor(15)
    5
    """
    # Handle edge cases
    if n <= 1:
        return 1
    
    # Start from the square root of n and go downwards to find the largest divisor
    for i in range(int(sqrt(n)), 0, -1):
        if n % i == 0:
            # If i is a divisor, check if it's the largest one
            # The largest divisor will be n//i (since i * (n//i) = n)
            return n // i
    
    return 1  # Fallback, should not happen for n > 1
