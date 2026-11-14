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
    def count_ones(n):
        # Handle negative numbers by using two's complement logic via bin()
        # bin() of a negative number includes a '-' sign, so we slice it off.
        # For positive and zero, bin() works directly.
        binary = bin(n)
        # Count ones in the binary string (excluding the '0b' prefix)
        return binary.count('1')

    return sorted(arr, key=count_ones)
