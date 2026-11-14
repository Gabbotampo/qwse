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

    # Find all prime factors of a
    factors = []
    temp = a
    for i in range(2, int(temp**0.5) + 1):
        while temp % i == 0:
            factors.append(i)
            temp //= i
    if temp > 1:
        factors.append(temp)

    # Check if there are exactly 3 prime factors (with multiplicity)
    return len(factors) == 3
