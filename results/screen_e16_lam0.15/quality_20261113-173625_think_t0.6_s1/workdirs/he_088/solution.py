def sort_array(array):
    """
    Given an array of non-negative integers, return a copy of the given array after sorting,
    you will sort the given array in ascending order if the sum( first index value, last index value) is odd,
    or sort it in descending order if the sum( first index value, last index value) is even.

    Note:
    * don't change the given array.
    """
    arr = array.copy()
    if len(arr) <= 1:
        return arr
    total = arr[0] + arr[-1]
    return sorted(arr) if total % 2 == 1 else sorted(arr, reverse=True)
