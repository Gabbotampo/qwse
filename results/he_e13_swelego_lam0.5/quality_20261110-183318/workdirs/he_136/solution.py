def largest_smallest_integers(lst):
    '''
    Create a function that returns a tuple (a, b), where 'a' is
    the largest of negative integers, and 'b' is the smallest
    of positive integers in a list.
    If there is no negative or positive integers, return them as None.

    Examples:
    largest_smallest_integers([2, 4, 1, 3, 5, 7]) == (None, 1)
    largest_smallest_integers([]) == (None, None)
    largest_smallest_integers([0]) == (None, None)
    '''
    # Initialize variables to track the largest negative and smallest positive integers
    largest_negative = None
    smallest_positive = None
    
    # Iterate through each number in the list
    for num in lst:
        # Check if the number is negative
        if num < 0:
            # Update largest_negative if this number is larger than current largest_negative
            if largest_negative is None or num > largest_negative:
                largest_negative = num
        # Check if the number is positive
        elif num > 0:
            # Update smallest_positive if this number is smaller than current smallest_positive
            if smallest_positive is None or num < smallest_positive:
                smallest_positive = num
    
    return (largest_negative, smallest_positive)
