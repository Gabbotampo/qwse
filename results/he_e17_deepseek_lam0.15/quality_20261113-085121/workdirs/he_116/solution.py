def sort_array(arr):
    """
    In this Kata, you have to sort an array of non-negative integers according to
    number of ones in their binary representation in ascending order.
    For similar number of ones, sort based on decimal value.

    It must be implemented like this:
    >>> sort_array([1, 5, 2, 3, 4]) == [1, 2, 3, 4, 5]
    >>> sort_array([-2, -3, -4, -5, -6]) == [-6, -5, -4, -3, -2]
    >>> sort_array([1, 0, 2, 3, 4]) [0, 1, 2, 3, 4]
    """
    import math

    def count_ones(n):
        # Count the number of ones in the binary representation of n
        return bin(n).count('1')

    # For negative numbers, we sort in ascending order (since -6 < -5)
    # For non-negative numbers, sort by count of ones, then by value
    def sort_key(x):
        if x >= 0:
            return (count_ones(x), x)
        else:
            return (math.inf, x)  # Ensure negatives come after positives

    return sorted(arr, key=sort_key)
