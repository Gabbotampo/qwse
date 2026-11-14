import copy

def sort_array(array):
    """
    Given an array of non-negative integers, return a copy of the given array after sorting,
    you will sort the given array in ascending order if the sum( first index value, last index value) is odd,
    or sort it in descending order if the sum( first index value, last index value) is even.

    Note:
    * don't change the given array.
    """
    if not array:
        return copy.copy(array)
    
    first = array[0]
    last = array[-1]
    sum_first_last = first + last
    
    sorted_array = copy.copy(array)
    if sum_first_last % 2 == 1:
        sorted_array.sort()
    else:
        sorted_array.sort(reverse=True)
    
    return sorted_array
