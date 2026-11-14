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
    # Define the alphabet
    alphabet = string.ascii_lowercase
    # Calculate the shift: two multiplied by two is 4
    shift = 4
    # Create a translation table for the alphabet
    translation_table = str.maketrans(alphabet, alphabet[shift:] + alphabet[:shift])
    # Translate the input string using the translation table
    return s.translate(translation_table)
