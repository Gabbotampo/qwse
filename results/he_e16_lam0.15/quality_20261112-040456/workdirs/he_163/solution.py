def generate_integers(a, b):
    """
    Given two positive integers a and b, return the even digits between a
    and b, in ascending order.

    For example:
    generate_integers(2, 8) => [2, 4, 6, 8]
    generate_integers(8, 2) => [2, 4, 6, 8]
    generate_integers(10, 14) => []
    """
    # Ensure the range is from the smaller to the larger number
    start = min(a, b)
    end = max(a, b)
    
    # Generate list of numbers in the range
    numbers = list(range(start, end + 1))
    
    # Filter numbers that have all even digits
    result = []
    for num in numbers:
        # Convert number to string to check each digit
        str_num = str(num)
        all_even = True
        for digit in str_num:
            if int(digit) % 2 != 0:
                all_even = False
                break
        if all_even:
            result.append(num)
    
    return result
