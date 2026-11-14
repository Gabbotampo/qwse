import math

def specialFilter(nums):
    """Write a function that takes an array of numbers as input and returns 
    the number of elements in the array that are greater than 10 and both 
    first and last digits of a number are odd (1, 3, 5, 7, 9).
    For example:
    specialFilter([15, -73, 14, -15]) => 1 
    specialFilter([33, -2, -3, 45, 21, 109]) => 2
    """
    count = 0
    for num in nums:
        if num > 10:
            # Get absolute value to handle negative numbers
            abs_num = abs(num)
            # Get last digit
            last_digit = abs_num % 10
            # Get first digit
            first_digit = math.floor(abs_num / (10 ** (len(str(abs_num)) - 1)))
            # Check if both digits are odd
            if last_digit in {1, 3, 5, 7, 9} and first_digit in {1, 3, 5, 7, 9}:
                count += 1
    return count
