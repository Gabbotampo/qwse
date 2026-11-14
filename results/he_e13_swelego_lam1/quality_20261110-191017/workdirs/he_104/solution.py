def unique_digits(x):
    """Given a list of positive integers x. return a sorted list of all 
    elements that hasn't any even digit.

    Note: Returned list should be sorted in increasing order.
    
    For example:
    >>> unique_digits([15, 33, 1422, 1])
    [1, 15, 33]
    >>> unique_digits([152, 323, 1422, 10])
    []
    """
    result = []
    for num in x:
        # Check if any digit in the number is even
        has_even_digit = False
        temp_num = abs(num)  # Handle negative numbers
        while temp_num > 0:
            digit = temp_num % 10
            if digit % 2 == 0:
                has_even_digit = True
                break
            temp_num //= 10
        
        # If no even digit found, add to result
        if not has_even_digit:
            result.append(num)
    
    return sorted(result)
