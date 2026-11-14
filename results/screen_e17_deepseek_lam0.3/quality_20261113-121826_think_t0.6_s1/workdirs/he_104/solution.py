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
        s = str(num)
        even_digits = {'0', '2', '4', '6', '8'}
        if any(d in even_digits for d in s):
            continue
        result.append(num)
    result.sort()
    return result
