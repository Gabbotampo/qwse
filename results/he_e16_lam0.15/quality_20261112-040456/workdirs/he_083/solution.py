from math import pow

def starts_one_ends(n):
    """
    Given a positive integer n, return the count of the numbers of n-digit
    positive integers that start or end with 1.
    """
    if n == 1:
        return 1  # Only '1' satisfies the condition
    
    # Count numbers that start with 1: 1 followed by (n-1) digits (1-9)
    start_with_one = 1 * 9 ** (n - 1)
    
    # Count numbers that end with 1: (1-9) followed by (n-1) digits ending with 1
    end_with_one = 9 * 10 ** (n - 2)
    
    # Subtract overlap (numbers that both start and end with 1)
    overlap = 1 * 9 ** (n - 2)
    
    return start_with_one + end_with_one - overlap
