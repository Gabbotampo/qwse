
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
            # Shift vowel 2 places ahead in the alphabet
            if swapped_char in 'AEIOU':
                # Handle uppercase vowels
                shifted_char = chr((ord(swapped_char) - ord('A') + 2) % 26 + ord('A'))
            else:
                # Handle lowercase vowels
                shifted_char = chr((ord(swapped_char) - ord('a') + 2) % 26 + ord('a'))
            result.append(shifted_char)
        else:
            result.append(swapped_char)
    return ''.join(result)
