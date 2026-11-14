def encrypt(s):
    """Create a function encrypt that takes a string as an argument and
    returns a string encrypted with the alphabet being rotated. 
    The alphabet should be rotated in a manner such that the letters 
    shift down by two multiplied to two places.
    For example:
    encrypt('hi') returns 'lm'
    encrypt('asdfghjkl') returns 'ewhjklnop'
    encrypt('gf') returns 'kj'
    encrypt('et') returns 'ix'
    """
    import string
    alphabet = string.ascii_lowercase
    shift = 4  # 2 * 2
    result = ''
    for char in s:
        if char.isalpha():
            index = alphabet.find(char.lower())
            new_index = (index + shift) % 26
            new_char = alphabet[new_index]
            result += new_char if char.islower() else new_char.upper()
        else:
            result += char
    return result
