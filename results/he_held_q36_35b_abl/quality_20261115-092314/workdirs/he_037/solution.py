def sort_even(l: list):
    """This function takes a list l and returns a list l' such that
    l' is identical to l in the odd indicies, while its values at the even indicies are equal
    to the values of the even indicies of l, but sorted.
    >>> sort_even([1, 2, 3])
    [1, 2, 3]
    >>> sort_even([5, 6, 3, 4])
    [3, 6, 5, 4]
    """
    # Extract elements at even indices
    even_indices = [l[i] for i in range(0, len(l), 2)]
    # Sort the even-indexed elements
    even_indices_sorted = sorted(even_indices)
    
    # Build the result list
    result = list(l)  # copy of original list
    for i in range(0, len(l), 2):
        result[i] = even_indices_sorted.pop(0)
    
    return result
