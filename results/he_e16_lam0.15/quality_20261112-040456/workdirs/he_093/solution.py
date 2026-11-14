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
    vowels = 'aeiouAEIOU'
    result = []
    for char in message:
        # Swap case
        swapped_char = char.swapcase()
        # Check if the character is a vowel
        if swapped_char in vowels:
            # Find the index in the alphabet
            index = string.ascii_lowercase.index(swapped_char.lower()) + 2
            # Wrap around if necessary
            if index >= 26:
                index -= 26
            # Get the new character
            new_char = string.ascii_lowercase[index].upper() if swapped_char.isupper() else string.ascii_lowercase[index]
            result.append(new_char)
        else:
            result.append(swapped_char)
    return ''.join(result)
