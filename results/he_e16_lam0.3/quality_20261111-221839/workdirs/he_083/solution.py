
def starts_one_ends(n):
    """
    Given a positive integer n, return the count of the numbers of n-digit
    positive integers that start or end with 1.
    """
    if n == 1:
        return 1
    total_starting_with_one = 1 * (10 ** (n - 1))
    total_ending_with_one = 9 * (10 ** (n - 2))
    total = total_starting_with_one + total_ending_with_one
    return total

