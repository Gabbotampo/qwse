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
    count = 0
    for num in arr:
        # Handle negative numbers by converting to positive and tracking the sign
        sign = -1 if num < 0 else 1
        num_abs = abs(num)
        digit_sum = 0
        while num_abs > 0:
            digit_sum += num_abs % 10
            num_abs //= 10
        # Adjust the digit sum for negative numbers
        if sign == -1:
            digit_sum -= 2 * (digit_sum % 10)  # Subtract twice the last digit to account for the negative sign
        if digit_sum > 0:
            count += 1
    return count
