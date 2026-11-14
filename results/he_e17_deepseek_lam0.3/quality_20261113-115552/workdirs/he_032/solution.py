import math


def poly(xs: list, x: float):
    """
    Evaluates polynomial with coefficients xs at point x.
    return xs[0] + xs[1] * x + xs[1] * x^2 + .... xs[n] * x^n
    """
    return sum([coeff * math.pow(x, i) for i, coeff in enumerate(xs)])


def find_zero(xs: list):
    """ xs are coefficients of a polynomial.
    find_zero find x such that poly(x) = 0.
    find_zero returns only only zero point, even if there are many.
    Moreover, find_zero only takes list xs having even number of coefficients
    and largest non zero coefficient as it guarantees
    a solution.
    >>> round(find_zero([1, 2]), 2) # f(x) = 1 + 2x
    -0.5
    >>> round(find_zero([-6, 11, -6, 1]), 2) # (x - 1) * (x - 2) * (x - 3) = -6 + 11x - 6x^2 + x^3
    1.0
    """
    # Find the root of the polynomial using the bisection method
    # We assume the polynomial has an even number of coefficients and a guaranteed root
    # We find the interval [a, b] where the function changes sign
    a = -1000.0
    b = 1000.0
    while poly(xs, a) * poly(xs, b) > 0:
        a /= 2
        b /= 2
    # Now apply bisection
    while b - a > 1e-10:
        mid = (a + b) / 2
        if poly(xs, a) * poly(xs, mid) < 0:
            b = mid
        else:
            a = mid
    return (a + b) / 2
