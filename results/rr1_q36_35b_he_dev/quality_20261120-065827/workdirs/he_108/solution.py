def count_nums(arr):
    """
    Write a function count_nums which takes an array of integers and returns
    the number of elements which has a sum of digits > 0.
    If a number is negative, then its first signed digit will be negative:
    e.g. -123 has signed digits -1, 2, and 3.
    >>> count_nums([]) == 0
    >>> count_nums([-1, 11, -11]) == 1
    >>> count_nums([1, 1, 2]) == 3
    """
    def signed_digit_sum(n):
        if n == 0:
            return 0
        is_negative = n < 0
        n = abs(n)
        digits = []
        while n > 0:
            digits.append(n % 10)
            n //= 10
        # digits are in reverse order (least significant first)
        # For negative numbers, the first digit (most significant) is negative
        if is_negative:
            # The most significant digit is the last one in the list
            if digits:
                digits[-1] = -digits[-1]
        return sum(digits)
    
    count = 0
    for num in arr:
        if signed_digit_sum(num) > 0:
            count += 1
    return count
