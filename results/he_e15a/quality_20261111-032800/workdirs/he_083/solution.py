from math import pow

def starts_one_ends(n):
    """
    Given a positive integer n, return the count of the numbers of n-digit
    positive integers that start or end with 1.
    """
    if n == 1:
        return 1  # Only '1' satisfies the condition
    
    # Count numbers starting with 1
    start_with_one = 1 * 10**(n-1)
    
    # Count numbers ending with 1
    end_with_one = 10**(n-1)
    
    # Count numbers that both start and end with 1 (to avoid double counting)
    both_start_and_end_with_one = 1  # Only '1' followed by n-2 zeros and ending with 1
    
    # Total count using inclusion-exclusion principle
    total = start_with_one + end_with_one - both_start_and_end_with_one
    return total
