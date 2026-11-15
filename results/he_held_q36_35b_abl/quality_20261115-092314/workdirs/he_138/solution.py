def is_equal_to_sum_even(n):
    """Evaluate whether the given number n can be written as the sum of exactly 4 positive even numbers
    Example
    is_equal_to_sum_even(4) == False
    is_equal_to_sum_even(6) == False
    is_equal_to_sum_even(8) == True
    """
    # The smallest sum of 4 positive even numbers is 2+2+2+2 = 8
    # All even numbers >= 8 can be written as the sum of 4 positive even numbers.
    # Proof: Any even number n >= 8 can be written as 2+2+2+(n-6), where n-6 is even and >= 2.
    # So n-6 is a positive even number.
    return n >= 8 and n % 2 == 0
