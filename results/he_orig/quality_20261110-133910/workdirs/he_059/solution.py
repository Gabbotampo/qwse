from math import sqrt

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

    i = 3
    max_factor = sqrt(n)
    while i <= max_factor:
        while n % i == 0:
            largest_factor = i
            n = n // i
            max_factor = sqrt(n)
        i += 2

    if n > 2:
        largest_factor = n

    return largest_factor
