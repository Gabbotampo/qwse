from string import ascii_lowercase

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
    alphabet = ascii_lowercase
    shift = 4  # 2 multiplied by 2
    result = []
    
    for char in s:
        if char.isalpha():
            original_index = alphabet.index(char.lower())
            new_index = (original_index + shift) % 26
            new_char = alphabet[new_index]
            # Preserve the original case
            if char.isupper():
                new_char = new_char.upper()
            result.append(new_char)
        else:
            result.append(char)
    
    return ''.join(result)
