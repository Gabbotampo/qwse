import string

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
    alphabet = string.ascii_lowercase
    shift = 2 * 2  # 4
    encrypted_chars = []
    for char in s:
        if char.isalpha():
            index = alphabet.find(char.lower())
            new_index = (index + shift) % 26
            encrypted_char = alphabet[new_index]
            encrypted_chars.append(encrypted_char if char.islower() else encrypted_char.upper())
        else:
            encrypted_chars.append(char)
    return ''.join(encrypted_chars)
