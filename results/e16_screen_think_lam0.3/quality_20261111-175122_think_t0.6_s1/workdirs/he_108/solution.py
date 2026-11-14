def count_nums(arr):
    """
    Write a function count_nums which takes an array of integers and returns
    the number of elements which has a sum of digits > 0.
    If a number is negative, then its first signed digit will be negative:
    e.g. -123 has signed digits -1, 2, and 3.
    """
    def get_sum(n):
        if n == 0:
            return 0
        s = str(n)
        if s[0] == '-':
            digits = s[1:]
            first_digit = -int(digits[0])
            rest_sum = sum(int(d) for d in digits[1:])
            return first_digit + rest_sum
        else:
            return sum(int(d) for d in s)
    return sum(1 for num in arr if get_sum(num) > 0)
