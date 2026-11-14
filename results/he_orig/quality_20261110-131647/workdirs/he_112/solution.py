from typing import Tuple

def reverse_delete(s: str, c: str) -> Tuple[str, bool]:
    # Create a set of characters to remove
    chars_to_remove = set(c)
    
    # Filter out characters in s that are in chars_to_remove
    result_str = ''.join(char for char in s if char not in chars_to_remove)
    
    # Check if the result string is a palindrome
    is_palindrome = result_str == result_str[::-1]
    
    return (result_str, is_palindrome)
