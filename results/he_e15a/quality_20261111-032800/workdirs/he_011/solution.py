from typing import List
from itertools import zip_longest


def string_xor(a: str, b: str) -> str:
    """ Input are two strings a and b consisting only of 1s and 0s.
    Perform binary XOR on these inputs and return result also as a string.
    >>> string_xor('010', '110')
    '100'
    """
    result = []
    # Use zip_longest to handle strings of different lengths
    for x, y in zip_longest(a, b, fillvalue='0'):
        # XOR each pair of bits
        if x == y:
            result.append('0')
        else:
            result.append('1')
    return ''.join(result)
