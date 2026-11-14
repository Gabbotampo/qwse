def largest_divisor(n: int) -> int:
    """ For a given number n, find the largest number that divides n evenly, smaller than n
    >>> largest_divisor(15)
    5
    """
    if n <= 1:
        return 1
    
    # Start checking from n//2 downwards to 1
    for i in range(n // 2, 0, -1):
        if n % i == 0:
            return i
    
    return 1
