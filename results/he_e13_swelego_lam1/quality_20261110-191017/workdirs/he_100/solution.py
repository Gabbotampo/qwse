def make_a_pile(n):
    """
    Given a positive integer n, you have to make a pile of n levels of stones.
    The first level has n stones.
    The number of stones in the next level is:
        - the next odd number if n is odd.
        - the next even number if n is even.
    Return the number of stones in each level in a list, where element at index
    i represents the number of stones in the level (i+1).

    Examples:
    >>> make_a_pile(3)
    [3, 5, 7]
    """
    result = []
    current_value = n
    result.append(current_value)
    
    # Determine the step based on parity of n
    step = 2 if n % 2 == 0 else 2  # Always increment by 2 to maintain odd/even pattern
    
    # Generate the remaining levels
    for i in range(1, n):
        current_value += step
        result.append(current_value)
    
    return result
