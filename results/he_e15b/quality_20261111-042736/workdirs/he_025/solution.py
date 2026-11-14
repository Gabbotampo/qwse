from typing import List
from math import sqrt


def factorize(n: int) -> List[int]:
    """ Return list of prime factors of given integer in the order from smallest to largest.
    Each of the factors should be listed number of times corresponding to how many times it appeares in factorization.
    Input number should be equal to the product of all factors
    >>> factorize(8)
    [2, 2, 2]
    >>> factorize(25)
    [5, 5]
    >>> factorize(70)
    [2, 5, 7]
    """
    factors = []
    # Handle 2 separately to make the loop for odd numbers faster
    while n % 2 == 0:
        factors.append(2)
        n //= 2
    # Check for odd factors up to sqrt(n)
    i = 3
    while i <= sqrt(n):
        while n % i == 0:
            factors.append(i)
            n //= i
        i += 2
    # If n is a prime number greater than 2
    if n > 1:
        factors.append(n)
    return factors
