import string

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
    vowels = 'aeiou'
    result = []
    for char in message:
        if char.isalpha():
            # Swap case
            swapped_char = char.swapcase()
            # Check if it's a vowel
            if swapped_char in vowels:
                # Find the new vowel by moving 2 places ahead
                # Wrap around using modulo
                new_vowel = vowels[(vowels.index(swapped_char) + 2) % 5]
                result.append(new_vowel)
            else:
                result.append(swapped_char)
        else:
            result.append(char)
    return ''.join(result)
