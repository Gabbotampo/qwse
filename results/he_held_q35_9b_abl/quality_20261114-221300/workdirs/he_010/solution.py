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
        return string

    # Find the longest palindromic suffix
    start = 0
    end = len(string) - 1

    while start < end:
        if string[start] == string[end]:
            start += 1
            end -= 1
        else:
            # The longest palindromic suffix starts at 'start'
            break

    # The prefix to reverse is from index 0 to 'start'
    prefix_to_reverse = string[:start]
    reversed_prefix = prefix_to_reverse[::-1]

    return string + reversed_prefix
