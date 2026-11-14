def generate_integers(a, b):
    """
    Given two positive integers a and b, return the even digits between a
    and b, in ascending order.

    For example:
    generate_integers(2, 8) => [2, 4, 6, 8]
    generate_integers(8, 2) => [2, 4, 6, 8]
    generate_integers(10, 14) => []
    """
    import itertools

    # Ensure a is the smaller number
    start = min(a, b)
    end = max(a, b)

    # Generate range of numbers from start to end inclusive
    numbers = range(start, end + 1)

    # Filter numbers that have only even digits
    result = []
    for num in numbers:
        str_num = str(num)
        if all(int(digit) % 2 == 0 for digit in str_num):
            result.append(num)

    return result
