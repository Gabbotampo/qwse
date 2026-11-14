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
    import string

    vowels = 'aeiou'
    shifted_vowels = {v: chr(ord(v) + 2) for v in vowels}
    shifted_vowels_upper = {v.upper(): chr(ord(v) + 2).upper() for v in vowels}

    result = []
    for char in message:
        if char.isalpha():
            if char in shifted_vowels:
                result.append(shifted_vowels[char])
            elif char in shifted_vowels_upper:
                result.append(shifted_vowels_upper[char])
            else:
                result.append(char.swapcase())
        else:
            result.append(char)
    return ''.join(result)
