def sort_array(array):
    """
    Given an array of non-negative integers, return a copy of the given array after sorting,
    you will sort the given array in ascending order if the sum( first index value, last index value) is odd,
    or sort it in descending order if the sum( first index value, last index value) is even.

    Note:
    * don't change the given array.

    Examples:
    * sort_array([]) => []
    * sort_array([5]) => [5]
    * sort_array([2, 4, 3, 0, 1, 5]) => [0, 1, 2, 3, 4, 5]
    * sort_array([2, 4, 3, 0, 1, 5, 6]) => [6, 5, 4, 3, 2, 1, 0]
    """
    if not array:
        return []
    
    # Get the first and last index values
    first_val = array[0]
    last_val = array[-1]
    sum_val = first_val + last_val
    
    # Create a copy of the array
    result = array[:]
    
    # Sort based on the sum being odd or even
    if sum_val % 2 == 1:  # odd
        result.sort()
    else:  # even
        result.sort(reverse=True)
    
    return result
