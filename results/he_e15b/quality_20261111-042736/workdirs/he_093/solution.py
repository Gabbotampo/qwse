from string import ascii_lowercase, ascii_uppercase

def encode(message):
    """
    Write a function that takes a message, and encodes in such a 
    way that it swaps case of all letters, replaces all vowels in 
    the message with the letter that appears 2 places ahead of that 
    vowel in the english alphabet. 
    Assume only letters. 
    
    Examples:
    >>> encode('test')
    'TGST'
    >>> encode('This is a message')
    'tHKS KS C MGSSCGG'
    """
    vowels = set('aeiouAEIOU')
    result = []
    for char in message:
        if char in vowels:
            # Find the index of the vowel in the alphabet
            if char.islower():
                index = ascii_lowercase.index(char)
            else:
                index = ascii_uppercase.index(char)
            # Replace with the letter 2 places ahead
            new_char = ascii_lowercase[(index + 2) % 26] if char.islower() else ascii_uppercase[(index + 2) % 26]
            result.append(new_char)
        else:
            # Swap case
            result.append(char.swapcase())
    return ''.join(result)
