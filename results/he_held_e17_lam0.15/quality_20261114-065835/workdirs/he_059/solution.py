import math

def largest_prime_factor(n: int):
    """Return the largest prime factor of n. Assume n > 1 and is not a prime.
    >>> largest_prime_factor(13195)
    29
    >>> largest_prime_factor(2048)
    2
    """
    # Handle even numbers first
    largest_factor = -1
    while n % 2 == 0:
        largest_factor = 2
        n = n // 2

    # Now n must be odd, so we can skip even divisors
    divisor = 3
    max_divisor = math.isqrt(n) + 1
    while divisor <= max_divisor and n > 1:
        while n % divisor == 0:
            largest_factor = divisor
            n = n // divisor
            max_divisor = math.isqrt(n) + 1
        divisor += 2

    # If n is a prime number greater than 2
    if n > 1:
        largest_factor = n

    return largest_factor
