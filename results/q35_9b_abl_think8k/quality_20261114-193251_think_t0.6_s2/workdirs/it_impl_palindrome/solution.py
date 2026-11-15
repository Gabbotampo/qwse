def is_palindrome(s: str) -> bool:
    # Filter alphanumeric characters and convert to lowercase
    filtered_chars = [char.lower() for char in s if char.isalnum()]
    
    # Compare the list with its reverse
    return filtered_chars == filtered_chars[::-1]
