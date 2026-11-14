from math import pow

def starts_one_ends(n):
    """
    Given a positive integer n, return the count of the numbers of n-digit
    positive integers that start or end with 1.
    """
    if n == 1:
        return 1  # Only number is 1

    # Total numbers that start with 1: 1 * 10^(n-1)
    start_with_one = 1 * 10 ** (n - 1)

    # Total numbers that end with 1: 9 * 10^(n-2)
    end_with_one = 9 * 10 ** (n - 2)

    # Subtract overlap (numbers that both start and end with 1)
    overlap = 1 * 10 ** (n - 2)

    return start_with_one + end_with_one - overlap
