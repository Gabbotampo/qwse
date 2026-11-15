def check_if_last_char_is_a_letter(txt):
    '''
    Create a function that returns True if the last character
    of a given string is an alphabetical character and is not
    a part of a word, and False otherwise.
    Note: "word" is a group of characters separated by space.

    Examples:
    check_if_last_char_is_a_letter("apple pie") ➞ False
    check_if_last_char_is_a_letter("apple pi e") ➞ True
    check_if_last_char_is_a_letter("apple pi e ") ➞ False
    check_if_last_char_is_a_letter("") ➞ False 
    '''
    if not txt:
        return False
    
    # Strip trailing spaces to find the last actual character
    stripped = txt.rstrip()
    if not stripped:
        return False
    
    last_char = stripped[-1]
    
    # Check if the last character is an alphabetical letter
    if not last_char.isalpha():
        return False
    
    # Check if the last character is not part of a word
    # It should be a standalone letter, meaning the character before it (if exists) is a space
    # or it's the only character in the string
    
    if len(stripped) == 1:
        return True
    
    # Check the character before the last one
    prev_char = stripped[-2]
    
    # If the previous character is a space, then the last char is a standalone word
    if prev_char == ' ':
        return True
    
    # If the previous character is not a space, then the last char is part of a word
    return False
