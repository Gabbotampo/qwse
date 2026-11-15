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
    vowels = 'aeiouAEIOU'
    result = []
    for char in message:
        if char in vowels:
            # Swap case first, then shift vowel by 2
            # Determine if original is upper or lower
            if char.isupper():
                # Original is uppercase vowel
                # Shift uppercase vowel by 2
                shifted = chr((ord(char) - ord('A') + 2) % 26 + ord('A'))
            else:
                # Original is lowercase vowel
                shifted = chr((ord(char) - ord('a') + 2) % 26 + ord('a'))
            result.append(shifted)
        else:
            # Swap case for non-vowels
            if char.isupper():
                result.append(char.lower())
            else:
                result.append(char.upper())
    return ''.join(result)
