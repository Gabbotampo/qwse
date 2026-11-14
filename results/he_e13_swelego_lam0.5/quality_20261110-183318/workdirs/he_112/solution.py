def reverse_delete(s, c):
    """Task
    We are given two strings s and c, you have to deleted all the characters in s that are equal to any character in c
    then check if the result string is palindrome.
    A string is called palindrome if it reads the same backward as forward.
    You should return a tuple containing the result string and True/False for the check.
    Example
    For s = "abcde", c = "ae", the result should be ('bcd',False)
    For s = "abcdef", c = "b"  the result should be ('acdef',False)
    For s = "abcdedcba", c = "ab", the result should be ('cdedc',True)
    """
    # Create a set of characters to remove
    chars_to_remove = set(c)
    
    # Filter out characters in s that are in chars_to_remove
    result_string = ''.join(char for char in s if char not in chars_to_remove)
    
    # Check if the result string is a palindrome
    is_palindrome = result_string == result_string[::-1]
    
    return (result_string, is_palindrome)
