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
    result = []
    
    for char in message:
        if char.isalpha():
            # Swap case
            new_char = char.swapcase()
            # Replace vowel with shifted vowel if present
            if new_char in shifted_vowels:
                new_char = shifted_vowels[new_char]
            result.append(new_char)
        else:
            result.append(char)
    
    return ''.join(result)
