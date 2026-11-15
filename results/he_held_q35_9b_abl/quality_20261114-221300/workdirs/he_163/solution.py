def generate_integers(a, b):
    """
    Given two positive integers a and b, return the even digits between a
    and b, in ascending order.

    For example:
    generate_integers(2, 8) => [2, 4, 6, 8]
    generate_integers(8, 2) => [2, 4, 6, 8]
    generate_integers(10, 14) => []
    """
    # Ensure a is less than or equal to b for iteration
    start = min(a, b)
    end = max(a, b)
    
    result = []
    
    # Iterate through each number from start to end (inclusive)
    for num in range(start, end + 1):
        # Convert number to string to iterate over digits
        for digit in str(num):
            # Check if the digit is even
            if int(digit) % 2 == 0:
                result.append(int(digit))
    
    return result
