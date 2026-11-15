def starts_one_ends(n):
    """
    Given a positive integer n, return the count of the numbers of n-digit
    positive integers that start or end with 1.
    """
    if n == 1:
        return 1
    
    # Numbers that start with 1: 1xx...x (n-1 digits after the leading 1)
    # Count = 10^(n-1)
    starts_with_1 = 10 ** (n - 1)
    
    # Numbers that end with 1: xx...x1 (n-1 digits before the trailing 1)
    # The first digit can be 1-9 (9 choices), middle n-2 digits can be 0-9 (10^(n-2) choices)
    # Count = 9 * 10^(n-2)
    ends_with_1 = 9 * (10 ** (n - 2))
    
    # Numbers that both start and end with 1: 1xx...x1
    # First digit is 1, last digit is 1, middle n-2 digits can be 0-9
    # Count = 10^(n-2)
    both = 10 ** (n - 2)
    
    # Inclusion-exclusion: starts_with_1 + ends_with_1 - both
    return starts_with_1 + ends_with_1 - both
