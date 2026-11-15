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
    vowels = "aeiouAEIOU"
    encoded_chars = []
    
    for char in message:
        if char in vowels:
            # Find the original vowel (case-sensitive)
            if char.islower():
                original_vowel = char
                # Calculate the vowel 2 places ahead
                shifted = chr(ord(original_vowel) + 2)
                # Swap case: since original was lower, shifted might be upper or lower
                # Actually, we swap case of the shifted letter
                encoded_char = shifted.swapcase()
            else:
                original_vowel = char
                shifted = chr(ord(original_vowel) + 2)
                encoded_char = shifted.swapcase()
            encoded_chars.append(encoded_char)
        else:
            # Just swap the case for non-vowels
            encoded_chars.append(char.swapcase())
    
    return "".join(encoded_chars)
