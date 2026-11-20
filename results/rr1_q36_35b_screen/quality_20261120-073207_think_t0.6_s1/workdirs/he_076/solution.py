def is_simple_power(x, n):
    """Your task is to write a function that returns true if a number x is a simple
    power of n and false in other cases.
    x is a simple power of n if n**int=x
    For example:
    is_simple_power(1, 4) => true
    is_simple_power(2, 2) => true
    is_simple_power(8, 2) => true
    is_simple_power(3, 2) => false
    is_simple_power(3, 1) => false
    is_simple_power(5, 3) => false
    """
    # Handle edge cases
    if n == 1:
        return x == 1
    if x == 1:
        return n != 0  # n**0 = 1, but we need n**int = x where int >= 0
    # Actually, n**0 = 1 for any n != 0, so if x == 1, it's a simple power
    # But let's think: 1 = n^0, so yes, 1 is a simple power of any n (n != 0)
    # However, the problem says n**int = x. Let's check: is_simple_power(1, 4) => true
    # So 1 is a simple power of 4 because 4^0 = 1.
    
    # For x == 1, return True (since n^0 = 1)
    if x == 1:
        return True
    
    # For x != 1, we need to check if x = n^k for some positive integer k
    # We can repeatedly divide x by n and check if we eventually get 1
    
    # If n is 0, then n^k = 0 for k >= 1, and n^0 = 1
    if n == 0:
        return x == 0 or x == 1
    
    # If n is negative, we need to handle that too
    # n^k = x. We can work with absolute values and check the sign.
    
    # Let's work with the absolute value approach
    # Actually, let's just do repeated division
    
    # First, handle the case where x and n have different signs
    # We need n^k = x for some integer k >= 0
    
    # Let's just do repeated division by n
    current = x
    while current % n == 0:
        current = current // n
        if current == 1:
            return True
    return current == 1
