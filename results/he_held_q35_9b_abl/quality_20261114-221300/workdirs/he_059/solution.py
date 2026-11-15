def largest_prime_factor(n: int) -> int:
    """Return the largest prime factor of n. Assume n > 1 and is not a prime.
    >>> largest_prime_factor(13195)
    29
    >>> largest_prime_factor(2048)
    2
    """
    factor = 2
    while n % factor == 0:
        n //= factor
        factor += 1
    
    # If n is now 1, the largest factor found is the answer
    # If n is still greater than 1, it means we skipped some factors or n itself is prime
    # But since we start from 2 and go up, we need to handle odd numbers efficiently
    
    # Reset to 2 and optimize by checking 2 separately, then odd numbers
    if n == 1:
        return factor - 1  # This case is tricky, let's refactor
    
    # Better approach:
    result = 2
    d = 2
    
    # Handle factor 2 separately
    while n % 2 == 0:
        result = 2
        n //= 2
    
    # Now n is odd, check odd factors starting from 3
    d = 3
    while d * d <= n:
        while n % d == 0:
            result = d
            n //= d
        d += 2
    
    # If n is still greater than 1, then n itself is the largest prime factor
    if n > 1:
        return n
    else:
        return result
