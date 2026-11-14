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
    # Find the root using Newton-Raphson method
    # Start with an initial guess
    x = 1.0
    tolerance = 1e-6
    max_iterations = 100
    
    for _ in range(max_iterations):
        fx = poly(xs, x)
        f_prime_x = poly(xs, x)  # derivative: multiply each term by its power
        # For polynomial a0 + a1*x + a2*x^2 + ..., derivative is a1 + 2*a2*x + 3*a3*x^2 + ...
        # So we need to compute the derivative manually
        if abs(fx) < tolerance:
            return round(x, 2)
        
        # Newton-Raphson update: x_new = x - f(x)/f'(x)
        # We approximate f'(x) numerically as (f(x+h) - f(x-h))/(2*h) for small h
        h = 1e-5
        f_prime_x = (poly(xs, x + h) - poly(xs, x - h)) / (2 * h)
        
        if f_prime_x != 0:
            x = x - fx / f_prime_x
        else:
            # If derivative is zero, move a small step
            x += 1e-6
    
    # Return the closest value to zero
    return round(x, 2)
