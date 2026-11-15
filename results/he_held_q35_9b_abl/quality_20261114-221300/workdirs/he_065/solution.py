def circular_shift(x, shift):
    """Circular shift the digits of the integer x, shift the digits right by shift
    and return the result as a string.
    If shift > number of digits, return digits reversed.
    >>> circular_shift(12, 1)
    "21"
    >>> circular_shift(12, 2)
    "12"
    """
    s = str(x)
    n = len(s)
    
    if n == 0:
        return s
    
    # Normalize shift to be within the range [0, n)
    effective_shift = shift % n
    
    if effective_shift == 0:
        return s
    
    # Perform right circular shift
    shifted = s[-effective_shift:] + s[:-effective_shift]
    
    # Check condition: if original shift > number of digits, return reversed
    if shift > n:
        return shifted[::-1]
    
    return shifted
