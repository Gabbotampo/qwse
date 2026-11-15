from typing import List


def string_xor(a: str, b: str) -> str:
    """ Input are two strings a and b consisting only of 1s and 0s.
    Perform binary XOR on these inputs and return result also as a string.
    >>> string_xor('010', '110')
    '100'
    """
    # Ensure both strings are of the same length by padding with '0' if necessary
    max_len = max(len(a), len(b))
    a_padded = a.zfill(max_len)
    b_padded = b.zfill(max_len)

    # Perform XOR character by character
    result = []
    for char_a, char_b in zip(a_padded, b_padded):
        # Convert characters to integers, XOR, then convert back to character
        xor_bit = str(int(char_a) ^ int(char_b))
        result.append(xor_bit)

    return ''.join(result)
