from sympy import isprime

def is_multiply_prime(a):
    """Write a function that returns true if the given number is the multiplication of 3 prime numbers
    and false otherwise.
    Knowing that (a) is less then 100. 
    Example:
    is_multiply_prime(30) == True
    30 = 2 * 3 * 5
    """
    if a < 2:
        return False

    primes = [i for i in range(2, a) if isprime(i)]
    
    for i in primes:
        if a % i != 0:
            continue
        b = a // i
        for j in primes:
            if b % j != 0:
                continue
            c = b // j
            if c in primes:
                return True
    return False
