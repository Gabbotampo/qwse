def closest_integer(value):
    '''
    Create a function that takes a value (string) representing a number
    and returns the closest integer to it. If the number is equidistant
    from two integers, round it away from zero.

    Examples
    >>> closest_integer("10")
    10
    >>> closest_integer("15.3")
    15

    Note:
    Rounding away from zero means that if the given number is equidistant
    from two integers, the one you should return is the one that is the
    farthest from zero. For example closest_integer("14.5") should
    return 15 and closest_integer("-14.5") should return -15.
    '''
    num = float(value)
    # Get the floor and ceiling
    floor_val = int(num)
    ceil_val = floor_val + 1 if num >= 0 else floor_val - 1
    
    # Check if num is exactly halfway
    if num == floor_val + 0.5 or num == floor_val - 0.5:
        # Equidistant: round away from zero
        if num >= 0:
            return ceil_val
        else:
            return floor_val
    else:
        # Normal rounding
        if num - floor_val < ceil_val - num:
            return floor_val
        else:
            return ceil_val
