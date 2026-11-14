from fractions import Fraction

def simplify(x, n):
    frac_x = Fraction(x)
    frac_n = Fraction(n)
    product = frac_x * frac_n
    return product.denominator == 1
