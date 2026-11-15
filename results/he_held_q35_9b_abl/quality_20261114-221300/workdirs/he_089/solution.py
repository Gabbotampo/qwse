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
    shift = 2 * 2  # 4 places
    
    def rotate_char(char):
        if char.isalpha():
            base = ord('a') if char.islower() else ord('A')
            return chr((ord(char) - base + shift) % 26 + base)
        return char
    
    return ''.join(rotate_char(char) for char in s)
