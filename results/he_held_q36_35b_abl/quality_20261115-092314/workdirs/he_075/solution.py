def is_multiply_prime(a):
    """Write a function that returns true if the given number is the multiplication of 3 prime numbers
    and false otherwise.
    Knowing that (a) is less then 100. 
    Example:
    is_multiply_prime(30) == True
    30 = 2 * 3 * 5
    """
    def is_prime(n):
        if n < 2:
            return False
        if n == 2:
            return True
        if n % 2 == 0:
            return False
        for i in range(3, int(n**0.5) + 1, 2):
            if n % i == 0:
                return False
        return True
    
    # Find all prime factors of a
    # We need to check if a can be expressed as p1 * p2 * p3 where p1, p2, p3 are primes
    # They don't have to be distinct
    
    # Get prime factorization
    factors = []
    n = a
    d = 2
    while d * d <= n:
        while n % d == 0:
            factors.append(d)
            n //= d
        d += 1
    if n > 1:
        factors.append(n)
    
    # Check if the product of exactly 3 primes equals a
    # The number of prime factors (with multiplicity) should be 3
    # And their product should equal a
    
    if len(factors) == 3:
        product = 1
        for f in factors:
            product *= f
        return product == a
    
    return False
