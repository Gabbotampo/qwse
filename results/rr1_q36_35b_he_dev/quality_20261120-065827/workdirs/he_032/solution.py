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
    # Use Newton's method to find a root
    # Start with an initial guess
    # For a polynomial, we can use the derivative for Newton's method
    
    def poly_derivative(xs):
        """Compute the derivative coefficients."""
        if len(xs) <= 1:
            return [0]
        return [i * xs[i] for i in range(1, len(xs))]
    
    def poly_and_derivative(xs, x):
        """Evaluate polynomial and its derivative at x."""
        p = 0
        dp = 0
        for i, coeff in enumerate(xs):
            p += coeff * math.pow(x, i)
            dp += i * coeff * math.pow(x, i - 1) if i > 0 else 0
        return p, dp
    
    # Initial guess: try x = 0, or use the negative of constant term / linear coefficient
    if len(xs) >= 2 and xs[1] != 0:
        x = -xs[0] / xs[1]
    else:
        x = 1.0
    
    # Newton's method iterations
    for _ in range(1000):
        p, dp = poly_and_derivative(xs, x)
        if abs(dp) < 1e-12:
            # Derivative is too small, perturb x
            x += 0.1
            continue
        x_new = x - p / dp
        if abs(x_new - x) < 1e-10:
            break
        x = x_new
    
    return x
