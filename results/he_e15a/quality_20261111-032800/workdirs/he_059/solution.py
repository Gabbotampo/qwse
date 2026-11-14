import math

def largest_prime_factor(n: int):
    """Return the largest prime factor of n. Assume n > 1 and is not a prime.
    >>> largest_prime_factor(13195)
    29
    >>> largest_prime_factor(2048)
    2
    """
    largest_factor = -1
    while n % 2 == 0:
        largest_factor = 2
        n = n // 2
    factor = 3
    max_factor = math.isqrt(n) + 1
    while factor <= max_factor and n > 1:
        while n % factor == 0:
            largest_factor = factor
            n = n // factor
            max_factor = math.isqrt(n) + 1
        factor += 2
    if n > 1:
        largest_factor = n
    return largest_factor
