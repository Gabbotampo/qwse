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
    """
    left = 0.0
    right = 1.0
    # Find an interval [left, right] where poly changes sign
    while poly(xs, left) * poly(xs, right) >= 0:
        left /= 2
        right *= 2
    # Use binary search to narrow down the zero
    for _ in range(100):
        mid = (left + right) / 2
        if poly(xs, mid) * poly(xs, left) < 0:
            right = mid
        else:
            left = mid
    return (left + right) / 2
