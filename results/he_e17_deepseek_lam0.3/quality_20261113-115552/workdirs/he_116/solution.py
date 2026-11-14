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
        return bin(n).count('1')
    
    # For negative numbers, we sort in ascending order, so we can use the same key
    # but for negative numbers, we can use the absolute value for ones count
    # but since the problem says non-negative integers, we can assume the input is non-negative
    # but the example includes negative numbers, so we handle them as well
    arr.sort(key=lambda x: (count_ones(x), x))
    return arr
