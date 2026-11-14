from math import pow

def starts_one_ends(n):
    """
    Given a positive integer n, return the count of the numbers of n-digit
    positive integers that start or end with 1.
    """
    if n == 1:
        return 1  # Only the number 1

    # Total numbers that start with 1: 1 * 10^(n-1)
    start_with_one = 10 ** (n - 1)

    # Total numbers that end with 1: 9 * 10^(n-2)
    end_with_one = 9 * 10 ** (n - 2)

    # Subtract the overlap (numbers that both start and end with 1)
    overlap = 1 * 9 ** (n - 2)  # First and last digit fixed as 1, middle n-2 digits can be anything except 1?

    # Wait, the overlap is numbers that start and end with 1. The first digit is 1, last is 1, and the middle (n-2) digits can be anything from 0 to 9.
    # So the count is 1 * 10^(n-2)
    overlap = 10 ** (n - 2)

    # Apply inclusion-exclusion principle
    total = start_with_one + end_with_one - overlap
    return total
