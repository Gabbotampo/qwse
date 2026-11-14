def sort_array(array):
    """
    Given an array of non-negative integers, return a copy of the given array after sorting,
    you will sort the given array in ascending order if the sum( first index value, last index value) is odd,
    or sort it in descending order if the sum( first index value, last index value) is even.

    Note:
    * don't change the given array.
    """
    if not array:
        return []
    first = array[0]
    last = array[-1]
    total = first + last
    arr_copy = array.copy()
    if total % 2 == 1:
        arr_copy.sort()
    else:
        arr_copy.sort(reverse=True)
    return arr_copy
