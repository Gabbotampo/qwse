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
    find_zero returns only one zero point, even if there are many.
    Moreover, find_zero only takes list xs having even number of coefficients
    and largest non zero coefficient as it guarantees
    a solution.
    """
    # Use Newton-Raphson method to find the root
    def poly(x):
        return poly(xs, x)

    def deriv(x):
        return sum([coeff * i * math.pow(x, i - 1) for i, coeff in enumerate(xs) if i > 0])

    # Initial guess
    x = 0.0
    for _ in range(100):
        fx = poly(x)
        dfx = deriv(x)
        if dfx == 0:
            break
        x = x - fx / dfx
    return x
