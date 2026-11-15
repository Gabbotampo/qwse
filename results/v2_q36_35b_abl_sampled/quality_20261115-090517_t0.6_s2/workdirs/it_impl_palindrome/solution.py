def is_palindrome(s: str) -> bool:
    """
    Check if a string is a palindrome, considering only letters and digits,
    and ignoring case.
    
    Args:
        s (str): The input string to check.
        
    Returns:
        bool: True if the string is a palindrome, False otherwise.
    """
    # Filter out non-alphanumeric characters and convert to lowercase
    filtered_chars = [char.lower() for char in s if char.isalnum()]
    # Check if the filtered list is equal to its reverse
    return filtered_chars == filtered_chars[::-1]
