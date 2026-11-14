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
        s = str(num)
        if s == '0':
            continue
        if s[0] == '-':
            abs_str = s[1:]
            digits = [int(c) for c in abs_str]
            first_digit = digits[0]
            sum_digits = sum(digits)
            sum_with_sign = sum_digits - 2 * first_digit
        else:
            digits = [int(c) for c in s]
            sum_with_sign = sum(digits)
        if sum_with_sign > 0:
            count += 1
    return count
