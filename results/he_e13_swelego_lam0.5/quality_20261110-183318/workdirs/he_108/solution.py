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
    def sum_of_digits(n):
        # Handle negative numbers by making the first digit negative
        if n < 0:
            # Convert to positive and add negative sign to the first digit
            digits = []
            num = -n
            while num > 0:
                digits.append(num % 10)
                num //= 10
            # Make the first digit negative
            digits[0] = -digits[0]
            return sum(digits)
        else:
            # Positive number: sum all digits
            return sum(int(d) for d in str(n))
    
    count = 0
    for num in arr:
        if sum_of_digits(num) > 0:
            count += 1
    return count
