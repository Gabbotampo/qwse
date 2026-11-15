def is_palindrome(string: str) -> bool:
    """ Test if given string is a palindrome """
    return string == string[::-1]


def make_palindrome(string: str) -> str:
    """ Find the shortest palindrome that begins with a supplied string.
    Algorithm idea is simple:
    - Find the longest postfix of supplied string that is a palindrome.
    - Append to the end of the string reverse of a string prefix that comes before the palindromic suffix.
    >>> make_palindrome('')
    ''
    >>> make_palindrome('cat')
    'catac'
    >>> make_palindrome('cata')
    'catac'
    """
    if not string:
        return ''
    
    # Find the longest postfix that is a palindrome
    # We check from the longest possible suffix to the shortest
    for i in range(len(string)):
        suffix = string[i:]
        if is_palindrome(suffix):
            # The prefix before this suffix is string[:i]
            prefix = string[:i]
            # Append the reverse of the prefix to the end
            return string + prefix[::-1]
    
    # Fallback (shouldn't reach here for non-empty string)
    return string + string[:-1][::-1]
