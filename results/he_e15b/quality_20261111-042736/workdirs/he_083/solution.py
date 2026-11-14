from math import pow

def starts_one_ends(n):
    """
    Given a positive integer n, return the count of the numbers of n-digit
    positive integers that start or end with 1.
    """
    if n == 1:
        return 1
    total = 0
    # Count numbers starting with 1
    total += 10**(n-1)
    # Count numbers ending with 1
    total += 10**(n-1)
    # Subtract the overlap (numbers that both start and end with 1)
    total -= 10**(n-2)
    return total
