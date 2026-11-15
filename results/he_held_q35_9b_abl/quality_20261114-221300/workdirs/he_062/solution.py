def derivative(xs: list):
    """ xs represent coefficients of a polynomial.
    xs[0] + xs[1] * x + xs[2] * x^2 + ....
     Return derivative of this polynomial in the same form.
    >>> derivative([3, 1, 2, 4, 5])
    [1, 4, 12, 20]
    >>> derivative([1, 2, 3])
    [2, 6]
    """
    if not xs:
        return []
    
    # The derivative of a constant term (index 0) is 0, so we can skip it.
    # For each term xs[i] * x^i, the derivative is i * xs[i] * x^(i-1).
    # We start from index 1 up to the end of the list.
    result = [i * xs[i] for i in range(1, len(xs))]
    
    return result
