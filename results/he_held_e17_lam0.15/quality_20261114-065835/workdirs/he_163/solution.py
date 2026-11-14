def generate_integers(a, b):
    """
    Given two positive integers a and b, return the even digits between a
    and b, in ascending order.

    For example:
    generate_integers(2, 8) => [2, 4, 6, 8]
    generate_integers(8, 2) => [2, 4, 6, 8]
    generate_integers(10, 14) => []
    """
    import math

    # Ensure a is the smaller number
    start = min(a, b)
    end = max(a, b)

    result = []
    for num in range(start, end + 1):
        # Check if all digits in the number are even
        is_all_even = True
        for digit in str(num):
            if int(digit) % 2 != 0:
                is_all_even = False
                break
        if is_all_even:
            result.append(num)
    return result
