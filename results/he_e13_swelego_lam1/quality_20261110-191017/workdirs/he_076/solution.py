import math

def is_simple_power(x, n):
    """Check if x is a simple power of n.
    
    Args:
        x: The number to check
        n: The base number
        
    Returns:
        bool: True if x is a power of n, False otherwise
    """
    # Handle edge cases
    if n == 1:
        return x == 1
    if n < 1:
        return False
    
    # Use logarithms to check if x is a power of n
    # If log_n(x) is an integer, then x is a power of n
    try:
        log_result = math.log(x, n)
        # Check if the result is close to an integer
        return abs(log_result - round(log_result)) < 1e-10
    except (ValueError, OverflowError):
        # Handle cases where log calculation fails
        return False
