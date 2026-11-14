from math import gcd

def simplify(x, n):
    """Your task is to implement a function that will simplify the expression
    x * n. The function returns True if x * n evaluates to a whole number and False
    otherwise. Both x and n, are string representation of a fraction, and have the following format,
    <numerator>/<denominator> where both numerator and denominator are positive whole numbers.

    You can assume that x, and n are valid fractions, and do not have zero as denominator.
    """
    # Parse the fractions
    x_num, x_den = map(int, x.split('/'))
    n_num, n_den = map(int, n.split('/'))
    
    # Multiply the fractions: (x_num/x_den) * (n_num/n_den) = (x_num * n_num) / (x_den * n_den)
    result_num = x_num * n_num
    result_den = x_den * n_den
    
    # Simplify the resulting fraction by dividing numerator and denominator by their GCD
    common_divisor = gcd(result_num, result_den)
    simplified_num = result_num // common_divisor
    simplified_den = result_den // common_divisor
    
    # Check if the result is a whole number (denominator is 1)
    return simplified_den == 1
