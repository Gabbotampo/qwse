from math import gcd

def simplify(x, n):
    """Your task is to implement a function that will simplify the expression
    x * n. The function returns True if x * n evaluates to a whole number and False
    otherwise. Both x and n, are string representation of a fraction, and have the following format,
    <numerator>/<denominator> where both numerator and denominator are positive whole numbers.

    You can assume that x, and n are valid fractions, and do not have zero as denominator.

    simplify("1/5", "5/1") = True
    simplify("1/6", "2/1") = False
    simplify("7/10", "10/2") = False
    """
    # Split the fractions into numerators and denominators
    x_num, x_den = map(int, x.split('/'))
    n_num, n_den = map(int, n.split('/'))
    
    # Multiply the numerators and denominators
    product_num = x_num * n_num
    product_den = x_den * n_den
    
    # Simplify the product by dividing numerator and denominator by their GCD
    common_divisor = gcd(product_num, product_den)
    simplified_num = product_num // common_divisor
    simplified_den = product_den // common_divisor
    
    # Check if the simplified fraction is a whole number (denominator is 1)
    return simplified_den == 1
