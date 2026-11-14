from math import pow

def starts_one_ends(n):
    """
    Given a positive integer n, return the count of the numbers of n-digit
    positive integers that start or end with 1.
    """
    if n == 1:
        return 1  # Only '1' satisfies the condition
    
    # Total numbers that start with 1: 1 * 10^(n-1)
    # Total numbers that end with 1: 9 * 10^(n-2)
    # Subtract the overlap (numbers that both start and end with 1): 1 * 10^(n-2)
    start_with_one = 10 ** (n - 1)
    end_with_one = 9 * 10 ** (n - 2)
    overlap = 10 ** (n - 2)
    
    return start_with_one + end_with_one - overlap
