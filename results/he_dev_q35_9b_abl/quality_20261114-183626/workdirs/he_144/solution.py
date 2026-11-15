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
    def parse_fraction(s):
        numerator, denominator = s.split('/')
        return int(numerator), int(denominator)

    num_x, den_x = parse_fraction(x)
    num_n, den_n = parse_fraction(n)

    # x * n = (num_x * num_n) / (den_x * den_n)
    product_numerator = num_x * num_n
    product_denominator = den_x * den_n

    # Simplify the fraction by dividing both by their GCD
    def gcd(a, b):
        while b:
            a, b = b, a % b
        return a

    common = gcd(product_numerator, product_denominator)
    simplified_numerator = product_numerator // common
    simplified_denominator = product_denominator // common

    # It's a whole number if the denominator is 1
    return simplified_denominator == 1
