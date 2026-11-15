def specialFilter(nums):
    """Write a function that takes an array of numbers as input and returns 
    the number of elements in the array that are greater than 10 and both 
    first and last digits of a number are odd (1, 3, 5, 7, 9).
    For example:
    specialFilter([15, -73, 14, -15]) => 1 
    specialFilter([33, -2, -3, 45, 21, 109]) => 2
    """
    def get_first_and_last_digits(n):
        # Get absolute value to handle negative numbers
        n = abs(n)
        # Get last digit
        last_digit = n % 10
        # Get first digit
        while n >= 10:
            n //= 10
        first_digit = n
        return first_digit, last_digit
    
    def is_odd(digit):
        return digit % 2 == 1
    
    count = 0
    for num in nums:
        if num > 10:
            first, last = get_first_and_last_digits(num)
            if is_odd(first) and is_odd(last):
                count += 1
    return count
